"""V2 whole-home project store: append-only revisions in NEW tables only.

* Reuses V1 ``store.db_connection`` and the anonymous-capability helpers
  read-only; V1 ``store.py`` is not modified and V1 ``drafts`` is never read or
  written, so V1 ``list_for_owner`` / undo / delete can never see a project.
* Handles are ``imp_`` + 32 hex (V1 drafts are ``imd_``). Unknown, expired,
  malformed and foreign handles all return the same PROJECT_ACCESS_DENIED.
* Every write requires ``expected_revision``; an edit is evaluated with the
  M0.5 validator BEFORE taking the row lock, then committed only if the head
  is still ``expected_revision`` and every undeclared space is unchanged.
* Undo appends a new revision restoring the parent of the head (V1 semantics:
  undo never rewrites history).
* Idempotency contract: the first successful create/edit/undo with a key stores
  its EXACT response as an immutable receipt (``wholehome_project_receipts``), kept for
  RECEIPT_TTL independently of revision pruning. A retry with the same key and
  request returns that stored response unchanged, even after later edits, and
  never writes again; a different request is IDEMPOTENT_CONFLICT. A late
  create retry for a deleted/expired project returns PROJECT_DELETED instead of
  creating a duplicate. After RECEIPT_TTL the key is forgotten: edits/undo then
  fail VERSION_CONFLICT (stale expected_revision), never duplicate.
"""
from __future__ import annotations

import copy
import hashlib
import hmac
import json
import logging
from datetime import datetime, timezone
import re
import secrets

from psycopg.types.json import Jsonb

from . import ops
from . import validator
from .furnish import engine  # noqa: F401  (ensures cloud/ on sys.path)

import anonymous_access  # V1, read-only use
import store as v1_store  # V1, read-only use: connection + anonymous owner digest

CloudError = engine.CloudError
_log = logging.getLogger("interior.wholehome")
PROJECT_CAPACITY = 1000
CAPACITY_WARN_RATIO = 0.8
SOURCE_PROJECT_LIMIT = 20  # per trusted source (ChatGPT subject or IP / IPv6 /64), incl. edited
# Hard, transactionally serialized limits. A forged ChatGPT subject never
# creates a fresh egress network bucket. Creation events survive deletion.
SOURCE_DAY_LIMIT = 10
NETWORK_DAY_LIMIT = 80
NETWORK_30D_LIMIT = 160
GLOBAL_DAY_LIMIT = 180
GLOBAL_30D_LIMIT = 700

REVISION_LIMIT = 30
RECEIPT_TTL_DAYS = 30
TTL = "30 days"
_HANDLE = re.compile(r"^imp_[0-9a-f]{32}$")
_RETRY = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{7,127}$")
DENIED = ("PROJECT_ACCESS_DENIED", "Project not found or access denied")


# --------------------------------------------------------------------------- helpers
def _canon(obj) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _sha(obj) -> str:
    return hashlib.sha256(_canon(obj).encode("utf-8")).hexdigest()


def _owner(owner_id, anonymous_key):
    if anonymous_key is not None:
        return v1_store._anonymous_owner(anonymous_key)  # raises DESIGN_ACCESS_DENIED on malformed key
    if not isinstance(owner_id, str) or not 1 <= len(owner_id) <= 180 or owner_id.startswith("anonymous:"):
        raise CloudError("AUTH_IDENTITY_MISSING", "Verified owner identity is required")
    return owner_id


def _resolve_owner(owner_id, anonymous_key):
    try:
        return _owner(owner_id, anonymous_key)
    except CloudError as exc:
        if anonymous_key is not None:
            raise CloudError(*DENIED) from None
        raise exc


def _check_retry(key):
    if key is not None and (not isinstance(key, str) or not _RETRY.fullmatch(key)):
        raise CloudError("INVALID_IDEMPOTENCY_KEY", "Use an opaque retry key of 8-128 safe characters")


def _evaluate_ok(plan):
    if isinstance(plan,dict) and (plan.get("schema")=="interior.house.plan.v1" or plan.get("plan_scope")=="house"):
        from . import house_scene, house_ops
        if plan.get("schema")!="interior.house.plan.v1" or set(plan)-{
                "schema","plan_scope","site","required_outline_kind","analytic_requirements"}:
            raise CloudError("INVALID_HOUSE_PLAN",
                             "Only a typed House site and immutable mandatory outline are accepted")
        try:
            preview=house_scene.build(plan.get("site"),
                required_outline_kind=plan.get("required_outline_kind"), design_scope=plan.get("plan_scope"))
            if plan.get("analytic_requirements") is not None:
                from .analytic_requirements import verify
                preview["requirements_audit"]=verify(preview,plan["analytic_requirements"])
        except Exception as exc:
            from .curved_geometry import CurveError
            if isinstance(exc,CurveError):
                raise CloudError(exc.code,str(exc)[:180]) from None
            raise
        if preview.get("ok") is not True or preview.get("status")!="geometry_validated_only":
            raise CloudError("HOUSE_VALIDATION_FAILED","House geometry validation failed")
        # Store compact verified facts with immutable revisioned source, not
        # tens of thousands of triangles per revision. Recompile on get_scene.
        result={
            "schema":"interior.house.validation.v1","ok":True,"scope":plan["plan_scope"],
            "status":"geometry_validated_only","full_3d_complete":False,
            "release_approved":False,
            "levels":[{"id":l["id"],"elevation_cm":l["elevation_cm"],
                       "shape":l["shape"],"floor_area_m2":l["floor_area_m2"],
                       "facade_opening_count":len(l["facade_openings"]),
                       "furniture_count":len(l["furniture"]),
                       "fixture_count":len(l["fixtures"]),
                       "clearance_audit":l["clearance_audit"],
                       **({"room_topology_status":l["room_graph"]["status"],
                           "room_count":len(l["room_graph"]["rooms"])}
                          if "room_graph" in l else {})}
                      for l in preview["levels"]],
            "vertical_connections":[{
                "id":c["id"],"from":c["from"],"to":c["to"],
                "geometry_status":c["geometry_status"]}
                for c in preview["vertical_connections"]],
            "totals":preview["totals"],
            "outstanding_gates":preview["outstanding_gates"],
            **({"requirements_audit":preview["requirements_audit"]} if "requirements_audit" in preview else {}),
            "level_digests":house_ops.level_digests(plan),
            "fingerprint":_sha(plan),
        }
        return result
    result = validator.evaluate(plan)
    if not result["ok"]:
        errors = result.get("errors") or [
            e for g in result.get("gates", []) if not g["pass"]
            for e in (g["detail"].get("problems") or g["detail"].get("constraint_errors") or
                      g["detail"].get("failed") or [{"code": g["id"]}])]
        code = {"unsupported": "PLAN_UNSUPPORTED", "needs_input": "PLAN_NEEDS_INPUT"}.get(result["status"], "PLAN_INVALID")
        raise CloudError(code, "Floor plan did not pass whole-home validation",
                         reference=result.get("failed_gates"), details=errors)
    if plan.get("door_swing_required") is True:
        from . import swing
        swept = swing.check(result, plan)
        if not swept["pass"]:
            blocked = [x for x in swept["doors"] if not x["pass"]]
            raise CloudError("DOOR_SWING_BLOCKED",
                             "Door leaf cannot swing without collisions",
                             reference=[x["id"] for x in blocked], details=blocked)
        result["door_swing"] = swept
    result["fingerprint"] = validator.fingerprint(result)
    return result


def _require_v2_schema(cur):
    """Fail explicitly if the isolated V2 migration has not been installed."""
    cur.execute("SELECT to_regclass('wholehome_projects') AS table_name")
    if cur.fetchone()["table_name"] is None:
        raise CloudError("WHOLEHOME_SCHEMA_NOT_MIGRATED",
                         "Whole-home storage is not yet enabled; the V2 migration is required")


def _creation_source(owner, source_hash):
    if owner.startswith("mcp-oauth:"):
        return hashlib.sha256(owner.encode("utf8")).hexdigest()
    if not owner.startswith("anonymous:"):
        return None  # verified internal owners remain isolated from MCP
    if not isinstance(source_hash, str) or re.fullmatch(r"[0-9a-f]{64}", source_hash) is None:
        raise CloudError("SOURCE_UNVERIFIED",
                         "A verified network source is required to create a whole-home")
    return source_hash


def _creation_network(owner, network_hash):
    if not owner.startswith(("anonymous:","mcp-oauth:")):
        return None
    if not isinstance(network_hash, str) or re.fullmatch(r"[0-9a-f]{64}", network_hash) is None:
        raise CloudError("SOURCE_UNVERIFIED",
                         "An independently attested egress network is required for creation")
    return network_hash


def _enforce_creation_budget(cur, source_hash, network_hash):
    """Atomic under the global advisory lock. Ledger entries outlive deletion."""
    if source_hash is None:
        return  # Authenticated internal owner, not the anonymous MCP.
    cur.execute("SELECT to_regclass('wholehome_creation_events') AS table_name")
    if cur.fetchone()["table_name"] is None:
        raise CloudError("WHOLEHOME_QUOTA_SCHEMA_MISSING",
                         "Whole-home creation is disabled until the quota migration is applied")
    # Prune old ledger records only; never evict a user's active project.
    cur.execute("DELETE FROM wholehome_creation_events WHERE created_at < now()-interval '31 days'")
    checks = (
        ("GLOBAL_DAILY_LIMIT", GLOBAL_DAY_LIMIT,
         "created_at > now()-interval '24 hours'", ()),
        ("GLOBAL_30D_LIMIT", GLOBAL_30D_LIMIT,
         "created_at > now()-interval '30 days'", ()),
        ("NETWORK_DAILY_LIMIT", NETWORK_DAY_LIMIT,
         "network_hash=%s AND created_at > now()-interval '24 hours'", (network_hash,)),
        ("NETWORK_30D_LIMIT", NETWORK_30D_LIMIT,
         "network_hash=%s AND created_at > now()-interval '30 days'", (network_hash,)),
        ("SOURCE_DAILY_LIMIT", SOURCE_DAY_LIMIT,
         "source_hash=%s AND created_at > now()-interval '24 hours'", (source_hash,)),
    )
    for code, limit, where, args in checks:
        cur.execute("SELECT count(*) AS n FROM wholehome_creation_events WHERE "+where,args)
        if cur.fetchone()["n"] >= limit:
            raise CloudError(code, "Whole-home creation quota reached. Existing projects "
                             "are preserved; please retry after the rolling quota resets")


def _lookup(cur, handle, owner, lock=False):
    if not isinstance(handle, str) or not _HANDLE.fullmatch(handle):
        raise CloudError(*DENIED)
    _require_v2_schema(cur)
    cur.execute("SELECT * FROM wholehome_projects WHERE handle=%s" +
                (" FOR UPDATE" if lock else ""), (handle,))
    row = cur.fetchone()
    if row is None or not hmac.compare_digest(row["owner_id"], owner):
        raise CloudError(*DENIED)
    if row["expires_at"] <= datetime.now(timezone.utc):
        raise CloudError("PROJECT_EXPIRED",
                         "This whole-home has passed its 30-day retention period")
    return row


def _revision(cur, handle, revision):
    cur.execute("SELECT * FROM wholehome_project_revisions WHERE project=%s AND revision=%s", (handle, revision))
    return cur.fetchone()


def _public(project, rev):
    return {
        "project_id": project["handle"], "title": project["title"],
        "revision": rev["revision"], "head_revision": project["head_revision"],
        "parent_revision": rev["parent_revision"], "op": rev["op"],
        "plan": rev["plan"], "result": rev["result"], "space_digests": rev["space_digests"],
        "fingerprint": rev["fingerprint"],
        "created_at": project["created_at"].isoformat(), "updated_at": project["updated_at"].isoformat(),
        "expires_at": project["expires_at"].isoformat(),
    }


def _insert_revision(cur, handle, revision, parent, op, plan, result, digests):
    cur.execute(
        """INSERT INTO wholehome_project_revisions(project,revision,parent_revision,op,plan,result,space_digests,fingerprint)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s) RETURNING *""",
        (handle, revision, parent, Jsonb(op), Jsonb(plan), Jsonb(result), Jsonb(digests),
         result["fingerprint"]))
    return cur.fetchone()


def _prune(cur, handle, head):
    cur.execute("DELETE FROM wholehome_project_revisions WHERE project=%s AND revision<=%s", (handle, head - REVISION_LIMIT))


# --------------------------------------------------------------------------- create / read
def create(plan, title="", *, owner_id=None, anonymous_key=None, idempotency_key=None,
           source_hash=None, network_hash=None):
    owner = _owner(owner_id, anonymous_key)
    source_hash = _creation_source(owner, source_hash)
    network_hash = _creation_network(owner, network_hash)
    _check_retry(idempotency_key)
    req = _sha({"plan": plan, "title": str(title)[:80]})
    if idempotency_key:
        with v1_store.db_connection() as conn, conn.cursor() as cur:
            _require_v2_schema(cur)
            prev = _receipt(cur, owner, "create", idempotency_key, req)
            if prev:
                return _replay_create(cur, prev)
    result = _evaluate_ok(plan)  # expensive work outside any lock
    digests = ops.space_digests(result)
    handle = "imp_" + secrets.token_hex(16)
    with v1_store.db_connection() as conn, conn.cursor() as cur:
        _require_v2_schema(cur)
        cur.execute("SELECT pg_advisory_xact_lock(hashtext('interior:v2:project-capacity'))")
        prev = _receipt(cur, owner, "create", idempotency_key, req)  # concurrent retry won the race
        if prev:
            return _replay_create(cur, prev)
        # Never delete another user's live project to make room. Keep expired
        # tombstones for seven days so an authorized client sees PROJECT_EXPIRED.
        cur.execute("DELETE FROM wholehome_projects WHERE expires_at<=now()-interval '7 days'")
        _enforce_creation_budget(cur, source_hash, network_hash)
        if source_hash is not None:
            # The existing global advisory lock makes cross-instance quota
            # enforcement atomic, even when keys rotate or projects are edited.
            cur.execute("""SELECT count(*) AS n FROM wholehome_projects
                           WHERE source_hash=%s AND expires_at>now()""",
                        (source_hash,))
            if cur.fetchone()["n"] >= SOURCE_PROJECT_LIMIT:
                raise CloudError("SOURCE_PROJECT_LIMIT",
                                 "This source has reached its active whole-home project limit; "
                                 "delete an unused project or wait for expiration")
        cur.execute("SELECT count(*) AS n FROM wholehome_projects WHERE expires_at>now()")
        active = cur.fetchone()["n"]
        if active >= CAPACITY_WARN_RATIO * PROJECT_CAPACITY:
            # Operational alert hook: log drains / Vercel alerts match this line.
            _log.warning("wholehome capacity high: active=%d capacity=%d", active, PROJECT_CAPACITY)
        if active >= PROJECT_CAPACITY:
            raise CloudError("PROJECT_CAPACITY",
                             "Whole-home project capacity reached; existing projects are preserved")
        cur.execute(
            """INSERT INTO wholehome_projects(handle,owner_id,source_hash,title,head_revision,expires_at)
               VALUES (%s,%s,%s,%s,1,now()+interval '30 days') RETURNING *""",
            (handle, owner, source_hash, str(title)[:80]))
        project = cur.fetchone()
        rev = _insert_revision(cur, handle, 1, None, {"kind": "create", "affected_spaces": ["*"]},
                               plan, result, digests)
        if source_hash is not None:
            cur.execute("""INSERT INTO wholehome_creation_events (source_hash,network_hash)
                           VALUES (%s,%s)""", (source_hash,network_hash))
        response = _public(project, rev)
        _store_receipt(cur, owner, "create", idempotency_key, req, handle, response)
        conn.commit()
    return response


def create_anonymous(plan, title="", *, source_hash=None, network_hash=None):
    """Returns (project_view, key). The key is shown once and stored only as a digest."""
    key = anonymous_access.issue_key()
    return create(plan, title, anonymous_key=key, source_hash=source_hash,
                  network_hash=network_hash), key


def get(handle, *, owner_id=None, anonymous_key=None, revision=None):
    owner = _resolve_owner(owner_id, anonymous_key)
    with v1_store.db_connection() as conn, conn.cursor() as cur:
        project = _lookup(cur, handle, owner)
        rev = _revision(cur, handle, project["head_revision"] if revision is None else revision)
        if rev is None:
            raise CloudError("REVISION_NOT_FOUND", "Revision not retained", reference=revision)
        return _public(project, rev)


def list_revisions(handle, *, owner_id=None, anonymous_key=None):
    owner = _resolve_owner(owner_id, anonymous_key)
    with v1_store.db_connection() as conn, conn.cursor() as cur:
        _lookup(cur, handle, owner)
        cur.execute("""SELECT revision,parent_revision,op,fingerprint,created_at FROM wholehome_project_revisions
                       WHERE project=%s ORDER BY revision""", (handle,))
        return [{"revision": r["revision"], "parent_revision": r["parent_revision"], "op": r["op"],
                 "fingerprint": r["fingerprint"], "created_at": r["created_at"].isoformat()}
                for r in cur.fetchall()]


def list_for_owner(owner_id, limit=8):
    owner = _owner(owner_id, None)
    with v1_store.db_connection() as conn, conn.cursor() as cur:
        cur.execute("""SELECT handle,title,head_revision,updated_at,expires_at FROM wholehome_projects
                       WHERE owner_id=%s AND expires_at>now() ORDER BY updated_at DESC, handle LIMIT %s""",
                    (owner, max(1, min(int(limit), 50))))
        return [{"project_id": r["handle"], "title": r["title"], "revision": r["head_revision"],
                 "updated_at": r["updated_at"].isoformat(), "expires_at": r["expires_at"].isoformat()}
                for r in cur.fetchall()]


# --------------------------------------------------------------------------- writes
def _require_expected(expected_revision):
    if type(expected_revision) is not int or expected_revision < 1:
        raise CloudError("EXPECTED_REVISION_REQUIRED", "Every edit must state expected_revision")


def _receipt(cur, owner, scope, key, req):
    """Return the stored response for a live receipt, or None. Conflicting request -> error."""
    if not key:
        return None
    cur.execute("""SELECT * FROM wholehome_project_receipts WHERE owner_id=%s AND scope=%s AND idempotency_key=%s
                   AND expires_at>now()""", (owner, scope, key))
    row = cur.fetchone()
    if row is None:
        return None
    if row["request_fingerprint"] != req:
        raise CloudError("IDEMPOTENCY_CONFLICT", "The same retry key was used with a different request")
    return row


def _store_receipt(cur, owner, scope, key, req, project, response):
    if not key:
        return
    cur.execute("DELETE FROM wholehome_project_receipts WHERE expires_at<=now()")
    cur.execute("""INSERT INTO wholehome_project_receipts(owner_id,scope,idempotency_key,request_fingerprint,project,
                                                response,expires_at)
                   VALUES (%s,%s,%s,%s,%s,%s,now()+make_interval(days=>%s))""",
                (owner, scope, key, req, project, Jsonb(response), RECEIPT_TTL_DAYS))


def _replay_create(cur, row):
    cur.execute("SELECT expires_at FROM wholehome_projects WHERE handle=%s",
                (row["project"],))
    project = cur.fetchone()
    if project is None:
        raise CloudError("PROJECT_DELETED",
                         "This whole-home was deleted; use a new key to create another")
    if project["expires_at"] <= datetime.now(timezone.utc):
        raise CloudError("PROJECT_EXPIRED", "This whole-home has expired after 30 days")
    return row["response"]


def mutate(handle, op, expected_revision, *, owner_id=None, anonymous_key=None, idempotency_key=None):
    owner = _resolve_owner(owner_id, anonymous_key)
    _require_expected(expected_revision)
    _check_retry(idempotency_key)
    req = _sha({"op": op, "expected_revision": expected_revision})
    with v1_store.db_connection() as conn, conn.cursor() as cur:
        project = _lookup(cur, handle, owner)
        prev = _receipt(cur, owner, handle, idempotency_key, req)
        if prev:
            return prev["response"]
        if project["head_revision"] != expected_revision:
            raise CloudError("VERSION_CONFLICT", "Refresh the latest project revision before editing",
                             reference=project["head_revision"])
        head = _revision(cur, handle, expected_revision)
    if head["plan"].get("schema")=="interior.house.plan.v1":
        from . import house_ops
        new_plan,affected,post=house_ops.apply(head["plan"],op)
    else:
        new_plan, affected, post = ops.apply(head["plan"], head["result"], op)
    # A strict V2 project cannot disable its physical safety gate on a
    # replace_plan operation or any other subsequent revision.
    if head["plan"].get("door_swing_required") is True and new_plan.get("door_swing_required") is not True:
        raise CloudError("DOOR_SWING_GUARD_REQUIRED",
                         "Whole-home door-leaf safety gate cannot be disabled")
    result = _evaluate_ok(new_plan)
    if post:
        affected = set(affected) | post(result)
    digests = ops.space_digests(result)
    drift = ops.scope_violations(head["space_digests"], digests, set(affected))
    if drift:
        raise CloudError("SCOPE_VIOLATION", "Edit would change spaces outside its declared scope; "
                         "nothing was saved", reference=drift)
    record = dict(op)
    record["affected_spaces"] = sorted(affected)
    with v1_store.db_connection() as conn, conn.cursor() as cur:
        project = _lookup(cur, handle, owner, lock=True)
        prev = _receipt(cur, owner, handle, idempotency_key, req)
        if prev:
            return prev["response"]
        if project["head_revision"] != expected_revision:
            raise CloudError("VERSION_CONFLICT", "Project changed while this edit was computed",
                             reference=project["head_revision"])
        new_rev = expected_revision + 1
        rev = _insert_revision(cur, handle, new_rev, expected_revision, record, new_plan, result, digests)
        cur.execute("""UPDATE wholehome_projects SET head_revision=%s,updated_at=now(),expires_at=now()+interval '30 days'
                       WHERE handle=%s RETURNING *""", (new_rev, handle))
        project = cur.fetchone()
        _prune(cur, handle, new_rev)
        response = _public(project, rev)
        _store_receipt(cur, owner, handle, idempotency_key, req, handle, response)
        conn.commit()
    return response


def undo(handle, expected_revision, *, owner_id=None, anonymous_key=None, idempotency_key=None):
    owner = _resolve_owner(owner_id, anonymous_key)
    _require_expected(expected_revision)
    _check_retry(idempotency_key)
    req = _sha({"op": "undo", "expected_revision": expected_revision})
    with v1_store.db_connection() as conn, conn.cursor() as cur:
        project = _lookup(cur, handle, owner, lock=True)
        prev = _receipt(cur, owner, handle, idempotency_key, req)
        if prev:
            return prev["response"]
        if project["head_revision"] != expected_revision:
            raise CloudError("VERSION_CONFLICT", "Refresh the latest project revision before undo",
                             reference=project["head_revision"])
        head = _revision(cur, handle, expected_revision)
        target = _revision(cur, handle, head["parent_revision"]) if head["parent_revision"] else None
        if target is None:
            raise CloudError("UNDO_UNAVAILABLE", "No earlier retained revision to restore")
        new_rev = expected_revision + 1
        op = {"kind": "undo", "undone_revision": expected_revision, "restored_revision": target["revision"],
              "affected_spaces": sorted(k for k in set(head["space_digests"]) | set(target["space_digests"])
                                        if head["space_digests"].get(k) != target["space_digests"].get(k))}
        rev = _insert_revision(cur, handle, new_rev, target["parent_revision"], op, copy.deepcopy(target["plan"]),
                               copy.deepcopy(target["result"]), copy.deepcopy(target["space_digests"]))
        cur.execute("""UPDATE wholehome_projects SET head_revision=%s,updated_at=now(),expires_at=now()+interval '30 days'
                       WHERE handle=%s RETURNING *""", (new_rev, handle))
        project = cur.fetchone()
        _prune(cur, handle, new_rev)
        response = _public(project, rev)
        _store_receipt(cur, owner, handle, idempotency_key, req, handle, response)
        conn.commit()
    return response


def delete(handle, *, owner_id=None, anonymous_key=None):
    owner = _resolve_owner(owner_id, anonymous_key)
    with v1_store.db_connection() as conn, conn.cursor() as cur:
        _lookup(cur, handle, owner, lock=True)
        cur.execute("DELETE FROM wholehome_projects WHERE handle=%s", (handle,))
        # edit/undo receipts die with the project; the create receipt is kept so
        # a late create retry reports PROJECT_DELETED instead of duplicating.
        cur.execute("DELETE FROM wholehome_project_receipts WHERE scope=%s", (handle,))
        conn.commit()
