#!/usr/bin/env python3
"""S2 canonical single-writer durable task queue (SQLite on Windows).
No Blender or AI session invocation: claims are explicit authorized commands
issued through OWL LAB. This replaces the previous task-draft-only S2 status,
not the separate Night Factory parameter-variation queue.
"""
from __future__ import annotations
import argparse
from contextlib import closing
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import re
import secrets
import sqlite3
import sys
import time

ROOT=Path(__file__).resolve().parents[2]
DB_DEFAULT=ROOT/"output"/"production"/"s2_queue.sqlite3"
STATES={"ready_for_authoring":"ready","registered_verified":"registered",
        "blocked_space_contract":"blocked_space","deferred_future":"future"}
ACTIVE=("ready","leased","handed_off")

def now():return datetime.now(timezone.utc).isoformat(timespec="seconds")
def load(path):return json.loads(path.read_text(encoding="utf-8-sig"))
def canonical(o):return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False)
def fingerprint(o):return hashlib.sha256(canonical(o).encode("utf8")).hexdigest()
def connect(db):
    db.parent.mkdir(parents=True,exist_ok=True)
    db=db.resolve()
    if not db.is_relative_to((ROOT/"output").resolve()):
        raise ValueError("SQLite queue must remain inside this worktree's output/")
    conn=sqlite3.connect(db,timeout=12,isolation_level=None)
    conn.row_factory=sqlite3.Row
    conn.execute("PRAGMA busy_timeout=12000")
    conn.execute("PRAGMA journal_mode=WAL")
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS tasks(
        task_id TEXT PRIMARY KEY,
        family TEXT NOT NULL,
        form TEXT NOT NULL,
        category TEXT NOT NULL,
        priority TEXT NOT NULL,
        source_commit TEXT NOT NULL,
        actor TEXT NOT NULL,
        host TEXT NOT NULL,
        definition_sha256 TEXT NOT NULL,
        status TEXT NOT NULL CHECK(status IN
          ('ready','registered','blocked_space','future','leased','handed_off')),
        lease_token TEXT,
        lease_owner TEXT,
        lease_until REAL,
        attempts INTEGER NOT NULL DEFAULT 0,
        handoff_receipt TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS events(
        seq INTEGER PRIMARY KEY AUTOINCREMENT,
        task_id TEXT NOT NULL,
        event TEXT NOT NULL,
        actor TEXT NOT NULL,
        data_json TEXT NOT NULL,
        created_at TEXT NOT NULL);
    """)
    return conn

def event(conn,tid,ev,actor,data):
    conn.execute("INSERT INTO events(task_id,event,actor,data_json,created_at) VALUES (?,?,?,?,?)",
                 (tid,ev,actor,canonical(data),now()))
def seed(conn,plan):
    if plan.get("stage")!="S2" or plan.get("task_count")!=len(plan.get("tasks",[])):
        raise ValueError("S2 plan contract mismatch")
    if not re.fullmatch(r"[a-f0-9]{40}",plan.get("source_commit","")):
        raise ValueError("Missing valid source_commit")
    jobs=plan["tasks"]
    if len({j["task_id"] for j in jobs})!=len(jobs):
        raise ValueError("Duplicate IDs in plan")
    initial=0; existing=0; changed=0
    conn.execute("BEGIN IMMEDIATE")
    try:
        for j in jobs:
            state=STATES.get(j["status"])
            if not state:raise ValueError("Unrecognized S1 status "+j["status"])
            data={k:j[k] for k in ("task_id","family","form","category","priority","source_commit",
                                  "assigned_role","host","status")}
            digest=fingerprint(data)
            row=conn.execute("SELECT * FROM tasks WHERE task_id=?",(j["task_id"],)).fetchone()
            if row:
                if row["definition_sha256"]==digest:
                    existing+=1;continue
                if row["status"] in ("leased","handed_off"):
                    raise ValueError("Cannot replace an active/handed-off task "+j["task_id"])
                conn.execute("""UPDATE tasks SET family=?,form=?,category=?,priority=?,source_commit=?,
                    actor=?,host=?,definition_sha256=?,status=?,lease_token=NULL,lease_owner=NULL,
                    lease_until=NULL,updated_at=? WHERE task_id=?""",
                    (j["family"],j["form"],j["category"],j["priority"],j["source_commit"],
                     j["assigned_role"],j["host"],digest,state,now(),j["task_id"]))
                event(conn,j["task_id"],"updated_plan","planner",{"state":state,"definition_sha256":digest})
                changed+=1
            else:
                conn.execute("""INSERT INTO tasks(task_id,family,form,category,priority,source_commit,
                    actor,host,definition_sha256,status,created_at,updated_at)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (j["task_id"],j["family"],j["form"],j["category"],j["priority"],
                     j["source_commit"],j["assigned_role"],j["host"],digest,state,now(),now()))
                event(conn,j["task_id"],"enqueued","planner",{"state":state,"definition_sha256":digest})
                initial+=1
        conn.commit()
    except BaseException:
        conn.rollback();raise
    return {"seeded":initial,"unchanged":existing,"updated":changed,
            "queue_counts":status(conn)["counts"]}

def status(conn):
    counts={r["status"]:r["n"] for r in conn.execute("SELECT status,COUNT(*) n FROM tasks GROUP BY status")}
    exp=conn.execute("SELECT COUNT(*) FROM tasks WHERE status='leased' AND lease_until<=?",(time.time(),)).fetchone()[0]
    nexts=[dict(x) for x in conn.execute(
      "SELECT task_id,category,family,form,priority,actor,host,status FROM tasks WHERE status='ready' ORDER BY priority,task_id LIMIT 20")]
    return {"count":sum(counts.values()),"counts":counts,"expired_leases_waiting_reclaim":exp,
            "ready_tasks":nexts,"mode":"single_writer_windows_authorized_OWL_commands",
            "agents_automatically_invoked":False}

def claim(conn,owner,task_id=None,ttl=1800):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9:_-]{2,79}",owner):
        raise ValueError("Invalid owner")
    if not 60<=ttl<=86400:raise ValueError("TTL outside 60-86400 seconds")
    conn.execute("BEGIN IMMEDIATE")
    try:
        if task_id:
            row=conn.execute("SELECT * FROM tasks WHERE task_id=?",(task_id,)).fetchone()
        else:
            row=conn.execute("""SELECT * FROM tasks WHERE status='ready' OR
                (status='leased' AND lease_until<=?) ORDER BY priority,task_id LIMIT 1""",(time.time(),)).fetchone()
        if not row:raise ValueError("No eligible task")
        if row["status"]=="leased" and row["lease_until"]>time.time():
            raise ValueError("Task has an active lease")
        if row["status"] not in ("ready","leased"):
            raise ValueError("Task is not ready: "+row["status"])
        if row["actor"]!="ChatGPT":
            raise ValueError("Only ChatGPT new-form tasks may be claimed by this S2 queue")
        token=secrets.token_hex(20)
        expires=time.time()+ttl
        conn.execute("""UPDATE tasks SET status='leased',lease_token=?,lease_owner=?,lease_until=?,
                     attempts=attempts+1,updated_at=? WHERE task_id=?""",
                     (token,owner,expires,now(),row["task_id"]))
        event(conn,row["task_id"],"leased",owner,{"attempt":row["attempts"]+1,"ttl_seconds":ttl})
        conn.commit()
        return {"task_id":row["task_id"],"owner":owner,"lease_token":token,"lease_until_epoch":expires,
                "next":"S3_ChatGPT_source_authoring","not_AI_auto_invocation":True}
    except BaseException:
        conn.rollback();raise

def transition(conn,action,tid,token,owner,seconds=None,receipt=None):
    conn.execute("BEGIN IMMEDIATE")
    try:
        row=conn.execute("SELECT * FROM tasks WHERE task_id=?",(tid,)).fetchone()
        if not row or row["status"]!="leased" or row["lease_token"]!=token or row["lease_owner"]!=owner:
            raise ValueError("Invalid/obsolete lease")
        if row["lease_until"]<=time.time():raise ValueError("Lease expired; reclaim requires new token")
        if action=="renew":
            if not isinstance(seconds,int) or not 60<=seconds<=86400:
                raise ValueError("Renew TTL outside 60-86400")
            conn.execute("UPDATE tasks SET lease_until=?,updated_at=? WHERE task_id=?",
                         (time.time()+seconds,now(),tid))
            state="leased"
        elif action=="release":
            if not receipt or not str(receipt).strip():raise ValueError("Release requires reason")
            conn.execute("""UPDATE tasks SET status='ready',lease_token=NULL,lease_owner=NULL,
                lease_until=NULL,updated_at=? WHERE task_id=?""",(now(),tid))
            state="ready"
        elif action=="handoff":
            if not isinstance(receipt,dict) or not receipt.get("source_branch") or not receipt.get("task_document"):
                raise ValueError("S3 handoff requires actual consumer task_document and source_branch")
            # Metadata contract only. Claim of AI execution must be corroborated externally.
            conn.execute("""UPDATE tasks SET status='handed_off',lease_token=NULL,lease_owner=NULL,
                lease_until=NULL,handoff_receipt=?,updated_at=? WHERE task_id=?""",
                (canonical(receipt),now(),tid))
            state="handed_off"
        else:raise ValueError("Unknown transition")
        event(conn,tid,action,owner,{"state":state,"receipt":receipt if action!="renew" else None})
        conn.commit()
        return {"task_id":tid,"status":state,"next":"S3" if state=="handed_off" else "S2",
                "AI_started":False}
    except BaseException:
        conn.rollback();raise

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("seed","status","claim","renew","release","handoff"))
    p.add_argument("--db",type=Path,default=DB_DEFAULT)
    p.add_argument("--plan",type=Path)
    p.add_argument("--task")
    p.add_argument("--owner")
    p.add_argument("--token")
    p.add_argument("--ttl",type=int,default=1800)
    p.add_argument("--reason")
    p.add_argument("--source-branch")
    p.add_argument("--task-document")
    a=p.parse_args(argv)
    with closing(connect(a.db)) as conn:
        if a.action=="seed":
            if not a.plan:raise ValueError("--plan required")
            result=seed(conn,load(a.plan))
        elif a.action=="status":result=status(conn)
        elif a.action=="claim":
            if not a.owner:raise ValueError("--owner required")
            result=claim(conn,a.owner,a.task,a.ttl)
        else:
            if not a.task or not a.owner or not a.token:
                raise ValueError("Transition requires --task --owner --token")
            rec=({"source_branch":a.source_branch,"task_document":a.task_document}
                 if a.action=="handoff" else a.reason)
            result=transition(conn,a.action,a.task,a.token,a.owner,
                              seconds=a.ttl,receipt=rec)
    print(json.dumps({"ok":True,**result},ensure_ascii=False))
    return 0

if __name__=="__main__":
    try:sys.exit(main())
    except (ValueError,OSError,sqlite3.Error,KeyError) as e:
        print(json.dumps({"ok":False,"error":str(e)},ensure_ascii=False),file=sys.stderr)
        sys.exit(2)
