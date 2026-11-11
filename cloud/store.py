"""30-day OAuth owner-bound Postgres designs.

No OAuth tokens are put in tool inputs, data records, URLs or logs.
An independently signed, short-lived viewer capability authorizes read-only
browser rendering; model actions require a separately validated OAuth subject.
"""
import copy
import hashlib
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
    except psycopg.Error:
        # Never expose connection details, SQL or provider credentials to clients.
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


def create(owner_id, data, compiled, title="", idempotency_key=None):
    """Create a design bound to a verified owner identity."""
    if not isinstance(owner_id,str) or not 1 <= len(owner_id) <= 180:
        raise CloudError("AUTH_IDENTITY_MISSING", "Verified owner identity is required")
    if idempotency_key is not None and (
        not isinstance(idempotency_key,str) or
        not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{7,127}",idempotency_key)
    ):
        raise CloudError("INVALID_IDEMPOTENCY_KEY",
                         "Use an opaque retry key of 8–128 safe characters")
    fingerprint=_request_fingerprint(data) if idempotency_key else None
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

def mutate(handle,owner_id,transform,allow_undo=False,expected_revision=None):
    with db_connection() as conn, conn.cursor() as cur:
        row=_lookup(cur,handle,lock=True)
        _authorize(row,owner_id)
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

def delete(handle, owner_id):
    """Delete one owner-bound private draft and its revision history atomically."""
    with db_connection() as conn, conn.cursor() as cur:
        row = _lookup(cur, handle, lock=True)
        _authorize(row, owner_id)
        cur.execute("DELETE FROM drafts WHERE handle=%s RETURNING handle", (handle,))
        if cur.fetchone() is None:
            raise CloudError("DRAFT_NOT_FOUND", "Draft not found or expired")
        conn.commit()


def check_rate(ip,action="mcp",limit=30):
    if not ip or len(ip)>128:
        ip="unknown"
    key=hashlib.sha256((action+":"+ip).encode("utf-8")).hexdigest()
    with db_connection() as conn, conn.cursor() as cur:
        cur.execute(
            """INSERT INTO rate_limits(rate_key,count,reset_at)
               VALUES(%s,1,now()+interval '1 minute')
               ON CONFLICT(rate_key) DO UPDATE SET
                 count=CASE WHEN rate_limits.reset_at<=now() THEN 1 ELSE rate_limits.count+1 END,
                 reset_at=CASE WHEN rate_limits.reset_at<=now()
                               THEN now()+interval '1 minute' ELSE rate_limits.reset_at END
               WHERE rate_limits.reset_at<=now() OR rate_limits.count<%s
               RETURNING count""",(key,int(limit)))
        allowed=cur.fetchone() is not None
        conn.commit()
    return allowed
