"""30-day owner-bound and anonymous-capability Postgres designs.

No OAuth tokens are put in tool inputs, data records, URLs or logs.
An independently signed, reusable 30-day viewer capability authorizes read-only
browser rendering. Account models use a verified OAuth subject. Anonymous
models use one high-entropy per-design key, stored only as a digest.
"""
import copy
import hashlib
import hmac
import json
import re
import os
import secrets
from datetime import datetime, timezone
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from engine import CloudError
import design_learning
import anonymous_access

CAPACITY = 5000
TTL_DAYS = 30
VERSION_HISTORY_LIMIT = 12

def _public(row):
    return {
        "handle": row["handle"],
        "title": row["title"],
        "data": row["data"],
        "layout": row["layout"],
        "solution": row["solution"],
        "validation": row["validation"],
        "version": row["version"],
        "created_at": row["created_at"].isoformat(),
        "updated_at": row["updated_at"].isoformat(),
        "expires_at": row["expires_at"].isoformat(),
    }

@contextmanager
def db_connection():
    url = os.getenv("DATABASE_URL")
    if not url:
        raise CloudError("STORAGE_NOT_CONFIGURED", "Persistent draft store unavailable")
    try:
        with psycopg.connect(url, row_factory=dict_row, connect_timeout=8,
                             options="-c statement_timeout=12000") as conn:
            yield conn
    except CloudError:
        raise
    except psycopg.Error as exc:
        # Do not expose connection details, SQL or credentials to clients.
        if os.getenv("VERCEL_ENV") == "preview":
            import logging
            reason = str(exc).lower()
            category = ("AUTH_FAILED" if "password authentication failed" in reason
                        else "NETWORK" if "timeout" in reason or "connection refused" in reason
                        else "DNS" if "name or service not known" in reason or "could not translate host" in reason
                        else "TLS" if "ssl" in reason or "certificate" in reason
                        else "CONNECTION_OTHER")
            logging.getLogger(__name__).warning("preview_db_failure category=%s psycopg_type=%s",
                                                category,type(exc).__name__)
        raise CloudError("STORAGE_UNAVAILABLE", "Draft store temporarily unavailable")

def _lookup(cur, handle, lock=False):
    if not isinstance(handle,str) or len(handle)!=36 or not handle.startswith("imd_") or any(c not in "0123456789abcdef" for c in handle[4:]):
        raise CloudError("INVALID_HANDLE", "Malformed draft handle")
    sql = "SELECT * FROM drafts WHERE handle=%s AND expires_at > now()"
    if lock:
        sql += " FOR UPDATE"
    cur.execute(sql,(handle,))
    row=cur.fetchone()
    if row is None:
        raise CloudError("DRAFT_NOT_FOUND", "Draft not found or expired")
    return row

def get(handle):
    with db_connection() as conn, conn.cursor() as cur:
        return _public(_lookup(cur,handle))

def _authorize(row, owner_id):
    if not isinstance(owner_id,str) or not owner_id or row["owner_id"] != owner_id:
        raise CloudError("DESIGN_ACCESS_DENIED", "Design not found or access denied")

def _lookup_anonymous(cur, handle, lock=False):
    """Hide draft existence even from callers without the capability."""
    try:
        return _lookup(cur, handle, lock=lock)
    except CloudError as exc:
        if exc.code in ("INVALID_HANDLE", "DRAFT_NOT_FOUND"):
            raise CloudError("DESIGN_ACCESS_DENIED",
                             "Design not found or access denied") from None
        raise


def _anonymous_owner(key: str) -> str:
    """Derive a private synthetic owner ID from one 256-bit secret.

    Uses existing owner_id column: no production schema migration required.
    """
    return "anonymous:" + anonymous_access.digest(key)


def _authorize_anonymous(row, key):
    owner = row.get("owner_id")
    expected = _anonymous_owner(key)
    if not (isinstance(owner, str) and owner.startswith("anonymous:") and
            hmac.compare_digest(owner, expected)):
        raise CloudError("DESIGN_ACCESS_DENIED", "Design not found or access denied")


def get_for_anonymous(handle, key):
    """Read a draft only with its own private anonymous design key."""
    with db_connection() as conn, conn.cursor() as cur:
        row = _lookup_anonymous(cur, handle)
        _authorize_anonymous(row, key)
        return _public(row)


def get_for_owner(handle, owner_id):
    """Read a private design only for its verified OAuth subject."""
    with db_connection() as conn, conn.cursor() as cur:
        row = _lookup(cur, handle)
        _authorize(row, owner_id)
        return _public(row)

def list_for_owner(owner_id, limit=8):
    """Only the authenticated owner's still-active design summaries.

    No raw furniture catalog, GLB URL, internal solver output or credentials
    are returned in discovery results.
    """
    if not isinstance(owner_id,str) or not 1<=len(owner_id)<=180:
        raise CloudError("AUTH_IDENTITY_MISSING","Verified identity is required")
    if type(limit) is not int or not 1<=limit<=12:
        raise CloudError("INVALID_LIMIT","Design listing limit must be 1–12")
    with db_connection() as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT handle,title,version,updated_at,expires_at,
                      jsonb_array_length(COALESCE(data->'items','[]'::jsonb)) AS item_count
               FROM drafts
               WHERE owner_id=%s AND expires_at>now()
               ORDER BY updated_at DESC, handle DESC LIMIT %s""",
            (owner_id,limit))
        return [{
            "design_id":row["handle"],
            "title":row["title"],
            "revision":row["version"],
            "item_count":row["item_count"],
            "updated_at":row["updated_at"].isoformat(),
            "expires_at":row["expires_at"].isoformat(),
        } for row in cur.fetchall()]


def _request_fingerprint(data):
    """Canonical semantic payload; never hash generated random scene IDs."""
    normalized=copy.deepcopy(data)
    normalized.pop("id",None)
    return hashlib.sha256(json.dumps(normalized,sort_keys=True,
                                     ensure_ascii=False,separators=(",",":")).encode("utf-8")).hexdigest()


def _record_design_event(cur, row, kind):
    # Off until the Interior-only 002 migration passes real DB integration QA.
    # When enabled, failure aborts the same transaction: no unlogged mutation.
    if os.getenv("INTERIOR_DESIGN_EVENTS_ENABLED") != "1":
        return
    if kind not in design_learning.KINDS:
        raise ValueError("Unsupported design event kind")
    cur.execute(
        "INSERT INTO design_events(design_id,revision,event_kind,metrics) "
        "VALUES (%s,%s,%s,%s)",
        (row["handle"],row["version"],kind,Jsonb(design_learning.observation(row))))


def create(owner_id, data, compiled, title="", idempotency_key=None,
           *, request_fingerprint=None):
    """Create a design bound to a verified owner identity."""
    if not isinstance(owner_id,str) or not 1 <= len(owner_id) <= 180:
        raise CloudError("AUTH_IDENTITY_MISSING", "Verified owner identity is required")
    if idempotency_key is not None and (
        not isinstance(idempotency_key,str) or
        not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{7,127}",idempotency_key)
    ):
        raise CloudError("INVALID_IDEMPOTENCY_KEY",
                         "Use an opaque retry key of 8–128 safe characters")
    if request_fingerprint is not None and not (
        isinstance(request_fingerprint,str) and re.fullmatch(r"[a-f0-9]{64}",request_fingerprint)):
        raise CloudError("INVALID_IDEMPOTENCY_KEY","Invalid semantic retry fingerprint")
    fingerprint=(request_fingerprint or _request_fingerprint(data)) if idempotency_key else None
    handle = "imd_" + secrets.token_hex(16)
    with db_connection() as conn, conn.cursor() as cur:
        cur.execute("SELECT pg_advisory_xact_lock(hashtext('interior:mcp:capacity'))")
        if idempotency_key:
            cur.execute("""SELECT * FROM drafts WHERE owner_id=%s AND idempotency_key=%s
                           AND expires_at>now() FOR UPDATE""",
                        (owner_id,idempotency_key))
            previous=cur.fetchone()
            if previous:
                if previous["request_fingerprint"]!=fingerprint:
                    raise CloudError("IDEMPOTENCY_CONFLICT",
                                     "The same retry key was used with a different design request")
                return _public(previous)
        cur.execute("DELETE FROM drafts WHERE expires_at <= now()")
        cur.execute("SELECT count(*) AS count FROM drafts WHERE expires_at>now()")
        if cur.fetchone()["count"] >= CAPACITY:
            raise CloudError("DRAFT_CAPACITY", "Interior design capacity reached")
        cur.execute(
            """INSERT INTO drafts(handle,owner_id,idempotency_key,request_fingerprint,
                                  title,data,layout,solution,validation,history,expires_at)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,'[]'::jsonb, now()+interval '30 days')
               RETURNING *""",
            (handle,owner_id,idempotency_key,fingerprint,str(title)[:80], Jsonb(data),
             Jsonb(compiled.get("layout")), Jsonb(compiled.get("solution")),
             Jsonb(compiled.get("validation"))))
        result=_public(cur.fetchone())
        _record_design_event(cur, result, "design_created")
        conn.commit()
    return result

def create_anonymous(data, compiled, title="", *, retry_token=None,
                     request_fingerprint=None):
    """Create idempotently when Agent supplies a high-entropy retry_token.

    The DB stores only the derived owner digest and the opaque retry token.
    The creator key is recreated from the trusted server signing secret, so a
    timeout/retry recovers the original design, even across Vercel instances.
    """
    if retry_token is None:
        key=anonymous_access.issue_key()
        row=create(_anonymous_owner(key),data,compiled,title)
    else:
        if not isinstance(request_fingerprint,str):
            raise CloudError("INVALID_RETRY_TOKEN","Retry requires semantic fingerprint")
        key=anonymous_access.derive_retry_key(retry_token)
        # Do not persist the raw client nonce: derive a stable, nonreversible
        # DB idempotency key separately. Same nonce + different request
        # detects conflict inside row lock.
        record="a"+hashlib.sha256(("create:"+retry_token).encode()).hexdigest()
        row=create(_anonymous_owner(key),data,compiled,title,
                   idempotency_key=record,request_fingerprint=request_fingerprint)
    return row,key


def mutate(handle,owner_id,transform,allow_undo=False,expected_revision=None,
           *,anonymous_key=None):
    with db_connection() as conn, conn.cursor() as cur:
        row=(_lookup_anonymous(cur,handle,lock=True) if anonymous_key is not None
             else _lookup(cur,handle,lock=True))
        if anonymous_key is None:
            _authorize(row,owner_id)
        else:
            _authorize_anonymous(row,anonymous_key)
        if expected_revision is not None and (type(expected_revision) is not int or row["version"] != expected_revision):
            raise CloudError("VERSION_CONFLICT", "Refresh the latest design before modifying it")
        old=_public(row)
        history=copy.deepcopy(row["history"])
        if allow_undo:
            if not history:
                raise CloudError("UNDO_UNAVAILABLE","No earlier version to restore")
            restore=history.pop()
            new_data=copy.deepcopy(restore["data"])
            compiled={"layout":restore.get("layout"), "solution":restore.get("solution"),
                      "validation":restore.get("validation")}
            changed=None
        else:
            new_data,compiled,changed=transform(copy.deepcopy(old))
            if changed:
                before={i["id"]:i for i in (old["solution"] or {}).get("items",[])}
                after={i["id"]:i for i in (compiled.get("solution") or {}).get("items",[])}
                drift=[]
                for iid in before.keys() & after.keys():
                    if iid==changed:continue
                    for key in ("position_cm","rotation_deg","params"):
                        if before[iid].get(key)!=after[iid].get(key):
                            drift.append({"item_id":iid,"field":key})
                if drift:
                    raise CloudError("UNEXPECTED_ITEM_MOVE",
                                     "Change would move an unrelated item",reference=drift)
            history.append({"data":old["data"],"layout":old["layout"],
                            "solution":old["solution"],"validation":old["validation"]})
            history=history[-VERSION_HISTORY_LIMIT:]
        cur.execute(
            """UPDATE drafts SET data=%s,layout=%s,solution=%s,validation=%s,
                 history=%s,version=version+1,updated_at=now(),
                 expires_at=now()+interval '30 days'
               WHERE handle=%s RETURNING *""",
            (Jsonb(new_data), Jsonb(compiled.get("layout")),
             Jsonb(compiled.get("solution")),Jsonb(compiled.get("validation")),
             Jsonb(history),handle))
        result=_public(cur.fetchone())
        event_kind = design_learning.classify_mutation(old, result, undone=allow_undo)
        _record_design_event(cur, result, event_kind)
        conn.commit()
    return result

def mutate_anonymous(handle,key,transform,allow_undo=False,expected_revision=None):
    return mutate(handle,None,transform,allow_undo,expected_revision,
                  anonymous_key=key)


def delete(handle, owner_id, *, anonymous_key=None):
    """Delete one owner-bound private draft and its revision history atomically."""
    with db_connection() as conn, conn.cursor() as cur:
        row = (_lookup_anonymous(cur, handle, lock=True) if anonymous_key is not None
               else _lookup(cur, handle, lock=True))
        if anonymous_key is None:
            _authorize(row, owner_id)
        else:
            _authorize_anonymous(row,anonymous_key)
        cur.execute("DELETE FROM drafts WHERE handle=%s RETURNING handle", (handle,))
        if cur.fetchone() is None:
            raise CloudError("DRAFT_NOT_FOUND", "Draft not found or expired")
        conn.commit()


def delete_anonymous(handle, key):
    return delete(handle,None,anonymous_key=key)
