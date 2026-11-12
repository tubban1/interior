#!/usr/bin/env python3
"""Durable roadmap selection for an authorized ChatGPT night run.

Does NOT start Blender or edit source. Only marks a one-per-night lease in
Mac-local output/; Windows OS Night Factory keeps its independent jobs.v1 plan.
"""
from __future__ import annotations

import argparse
from contextlib import closing
from collections import Counter
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = Path(__file__).resolve().parents[1]
TAXONOMY = ROOT / "catalog" / "home_categories.v1.json"
ROADMAP = ROOT / "catalog" / "model_roadmap.v1.json"
DEFAULT_DB = ROOT / "output" / "catalog_roadmap.sqlite3"
try:
    TZ = ZoneInfo("Europe/Zurich")
except ZoneInfoNotFoundError:
    # Windows Python without tzdata: use the user's configured local timezone.
    TZ = datetime.now().astimezone().tzinfo


def read_manifest():
    taxonomy = json.loads(TAXONOMY.read_text(encoding="utf-8"))
    roadmap = json.loads(ROADMAP.read_text(encoding="utf-8"))
    if taxonomy.get("schema_version") != 1 or roadmap.get("schema_version") != 1:
        raise ValueError("Unknown category/roadmap schema version")
    categories = taxonomy.get("categories", [])
    if len({x["id"] for x in categories}) != len(categories):
        raise ValueError("Duplicate category")
    family_owner = {}
    for cat in categories:
        for family in cat["existing_families"]:
            if family in family_owner:
                raise ValueError("Existing family belongs to multiple categories")
            family_owner[family] = cat["id"]
    if len(family_owner) != 31:
        raise ValueError("Expected current 31 registered families")
    scenarios = json.loads((ROOT / "catalog" / "parameter_scenarios.v1.json").read_text(encoding="utf-8"))
    if len(scenarios.get("tests", [])) != 18:
        raise ValueError("Expected 18 runtime parameter acceptance scenarios")
    declared = {x["id"] for x in categories}
    jobs = roadmap.get("jobs", [])
    if len({x["id"] for x in jobs}) != len(jobs):
        raise ValueError("Duplicate model job ID")
    for job in jobs:
        if job["category"] not in declared or job.get("host") != "windows":
            raise ValueError("Invalid Windows category task")
        if job["job_type"] != "new_form":
            raise ValueError("Model expansion queue must not contain parameter variants")
        if job["status"] == "ready_for_agent_authoring":
            if job["priority"] != "P1" or job.get("params") is not None:
                raise ValueError("Only non-existing P1 forms can enter nightly authoring")
        if job["priority"] == "P2" and job["status"] != "blocked_on_space_semantics":
            raise ValueError("Installed fixtures require Mac spatial semantics first")
    return taxonomy, roadmap


def connect(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=8)
    conn.execute("PRAGMA busy_timeout=8000")
    conn.execute("""CREATE TABLE IF NOT EXISTS runs (
        job_id TEXT PRIMARY KEY,
        night TEXT NOT NULL,
        status TEXT NOT NULL CHECK (status IN ('claimed','candidate_verified','blocked')),
        run_id TEXT,
        glb_sha256 TEXT,
        note TEXT,
        updated_at TEXT NOT NULL
    )""")
    conn.execute("""CREATE UNIQUE INDEX IF NOT EXISTS one_claim_per_night
                    ON runs(night)""")
    conn.commit()
    return conn


def shift_date():
    return datetime.now(TZ).date().isoformat()


def stamp():
    return datetime.now(TZ).isoformat(timespec="seconds")


def select_job(conn, jobs, night):
    current = conn.execute("SELECT job_id,status,run_id,note FROM runs WHERE night=?",
                           (night,)).fetchone()
    if current:
        selected = next((job for job in jobs if job["id"] == current[0]), None)
        return {"state": "already_assigned", "job": selected, "current":
                {"job_id": current[0], "status":current[1],
                 "run_id":current[2], "note":current[3]}, "night":night}
    completed = {row[0] for row in conn.execute("SELECT job_id FROM runs")}
    available = [job for job in jobs if job["status"] == "ready_for_agent_authoring"
                 and job["job_type"] == "new_form"
                 and job["id"] not in completed]
    available.sort(key=lambda x: (int(x["priority"][1:]), x["id"]))
    return {"state": "ready" if available else "empty", "job":
            available[0] if available else None, "remaining_ready": len(available),
            "night": night}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["validate","status","next","claim","complete","block"])
    p.add_argument("--db", type=Path, default=DEFAULT_DB)
    p.add_argument("--night", type=str, default=None)
    p.add_argument("--job", type=str, default=None)
    p.add_argument("--run-id", type=str, default=None)
    p.add_argument("--sha256", type=str, default=None)
    p.add_argument("--note", type=str, default=None)
    args = p.parse_args(argv)
    taxonomy, roadmap = read_manifest()
    jobs = roadmap["jobs"]
    if args.action == "validate":
        by_priority = Counter(j["priority"] for j in jobs)
        print(json.dumps({"valid":True,"categories":len(taxonomy["categories"]),
                          "existing_families":31,"new_model_jobs":len(jobs),
                          "runtime_parameter_tests":18,
                          "priority_counts":dict(by_priority)},ensure_ascii=False))
        return 0
    night = args.night or shift_date()
    if not re.fullmatch(r"20\d\d-\d\d-\d\d", night):
        p.error("Invalid night date format")
    db_path = args.db if args.db.is_absolute() else (ROOT / args.db).resolve()
    if not db_path.is_relative_to(ROOT / "output"):
        p.error("SQLite state must remain inside output/")
    with closing(connect(db_path)) as conn:
        if args.action == "status":
            counts = Counter(s for (s,) in conn.execute("SELECT status FROM runs"))
            nxt = select_job(conn, jobs, night)
            print(json.dumps({"night":night,"progress":dict(counts),
                              "next":nxt,"night_factory_not_modified":True},
                             ensure_ascii=False))
        elif args.action == "next":
            print(json.dumps(select_job(conn, jobs, night),ensure_ascii=False))
        elif args.action == "claim":
            # Exclusive transaction enforces at most one job on each local night.
            with conn:
                conn.execute("BEGIN IMMEDIATE")
                selection = select_job(conn, jobs, night)
                if selection["state"] != "ready":
                    print(json.dumps(selection,ensure_ascii=False))
                    return 2
                job = selection["job"]
                conn.execute("INSERT INTO runs(job_id,night,status,updated_at) VALUES (?,?,?,?)",
                             (job["id"],night,"claimed",stamp()))
            print(json.dumps({"claimed":True,"night":night,"job":job,
                              "instruction":"Author new geometry in isolated Windows model worktree; do not treat parameters as new models"},ensure_ascii=False))
        elif args.action in ("complete","block"):
            if not args.job:
                p.error("--job is required")
            if args.action == "complete":
                if (not args.run_id or not re.fullmatch(r"[A-Za-z0-9_-]{4,100}",args.run_id)
                        or not args.sha256 or not re.fullmatch(r"[a-f0-9]{64}",args.sha256)):
                    p.error("Complete requires evidence run ID and 64-char lowercase SHA")
            if args.action == "block" and not args.note:
                p.error("Blocked task requires a reason")
            with conn:
                conn.execute("BEGIN IMMEDIATE")
                row = conn.execute("SELECT status FROM runs WHERE job_id=? AND night=?",
                                   (args.job,night)).fetchone()
                if not row or row[0] != "claimed":
                    raise ValueError("Task is not actively claimed for this night")
                state = "candidate_verified" if args.action == "complete" else "blocked"
                conn.execute("UPDATE runs SET status=?,run_id=?,glb_sha256=?,note=?,"
                             "updated_at=? WHERE job_id=?",
                             (state,args.run_id,args.sha256,args.note,stamp(),args.job))
            print(json.dumps({"job_id":args.job,"status":state,
                              "note":"Metadata only; external SHA, Blender QA and visual approvals must be independently verified"},
                             ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError,sqlite3.Error) as e:
        print(json.dumps({"ok":False,"error":str(e)}),file=sys.stderr)
        sys.exit(3)
