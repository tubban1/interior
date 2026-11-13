#!/usr/bin/env python3
"""Local durable nightly Interior Blender worker, stdlib-only, one job per tick.

Both hosts load the SAME Git-versioned job plan, partitioned by host ID.
A host's SQLite database records attempts; each Form/profile has one mutable candidate output;
no local HTTP port, cloud secret, or asset publication is required.
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import time
import traceback
from contextlib import contextmanager
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "output" / "night_factory"
PLAN = ROOT / "tools" / "night_factory" / "jobs.v1.json"
try:
    TZ = ZoneInfo("Europe/Zurich")
except ZoneInfoNotFoundError:
    # Windows Python without tzdata: require W. Europe host TZ and use system clock.
    TZ = datetime.now().astimezone().tzinfo
NIGHT_BEGIN = 0 * 60 + 30
NIGHT_END = 8 * 60 + 30
MAC_MIN_DISK_GB = 12
WINDOWS_MIN_DISK_GB = 10
MIN_MEMORY_GB = 2.5


def timestamp() -> str:
    return datetime.now(TZ).isoformat(timespec="seconds")


def night_date(now: datetime | None = None) -> str:
    now = now or datetime.now(TZ)
    # Clock before 09:00 belongs to that calendar date's night shift.
    return now.date().isoformat()


def allowed(now: datetime | None = None) -> bool:
    d = now or datetime.now(TZ)
    minutes = d.hour * 60 + d.minute
    return NIGHT_BEGIN <= minutes < NIGHT_END


def safe_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def db_path(host: str) -> Path:
    return BASE / (host + ".sqlite3")


def db(host: str):
    BASE.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path(host), timeout=5)
    conn.execute("PRAGMA busy_timeout=5000")
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS jobs (
            id TEXT PRIMARY KEY,
            host TEXT NOT NULL,
            family TEXT NOT NULL,
            form TEXT NOT NULL,
            params TEXT NOT NULL,
            plan_hash TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'queued',
            attempts INTEGER NOT NULL DEFAULT 0,
            last_error TEXT,
            updated TEXT,
            heartbeat TEXT,
            started TEXT,
            completed TEXT,
            run_id TEXT,
            output_glb TEXT,
            output_sha256 TEXT,
            source_commit TEXT
        );
        CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS idx_jobs_host_status ON jobs(host,status);
    """)
    conn.commit()
    return conn


def manifest_jobs(host: str) -> list[dict]:
    data = json.loads(PLAN.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1 or not isinstance(data.get("jobs"), list):
        raise RuntimeError("Invalid versioned Night Factory plan")
    seen = set()
    jobs = []
    for row in data["jobs"]:
        if row["id"] in seen:
            raise RuntimeError("Duplicate job ID in plan")
        seen.add(row["id"])
        if row["host"] == host:
            jobs.append(row)
    if not jobs:
        raise RuntimeError("No jobs assigned to this host")
    return jobs


def seed(conn: sqlite3.Connection, host: str) -> dict:
    jobs = manifest_jobs(host)
    before = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
    with conn:
        for row in jobs:
            conn.execute(
                "INSERT OR IGNORE INTO jobs (id,host,family,form,params,plan_hash,status,updated) "
                "VALUES (?,?,?,?,?,?,'queued',?)",
                (row["id"], host, row["family"], row["form"],
                 json.dumps(row["params"], separators=(",", ":"), sort_keys=True),
                 row["sha256"], timestamp())
            )
    return {"host": host, "plan_jobs": len(jobs), "new_jobs": conn.execute(
        "SELECT COUNT(*) FROM jobs").fetchone()[0] - before}


@contextmanager
def worker_lock(host: str):
    """Nonblocking host-scoped runner lock. A long build skips subsequent ticks."""
    lock_path = BASE / (host + ".runner.lock")
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    stream = open(lock_path, "a+b")
    acquired = False
    try:
        if os.name == "nt":
            import msvcrt
            stream.seek(0)
            if not stream.read(1):
                stream.write(b"0")
                stream.flush()
            stream.seek(0)
            try:
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                acquired = True
            except OSError:
                yield False
                return
        else:
            import fcntl
            try:
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                acquired = True
            except BlockingIOError:
                yield False
                return
        yield True
    finally:
        if acquired:
            if os.name == "nt":
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)
        stream.close()


def free_memory_gb() -> float | None:
    if os.name == "nt":
        class STATUS(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]
        s = STATUS()
        s.dwLength = ctypes.sizeof(s)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)):
            return round(s.ullAvailPhys / 1024**3, 2)
        return None
    if sys.platform == "darwin":
        try:
            output = subprocess.run(["vm_stat"], capture_output=True, text=True, timeout=5, check=True).stdout
            import re
            size = 16384
            m = re.search(r"page size of (\d+) bytes", output)
            if m:
                size = int(m.group(1))
            pages = {}
            for key in ("Pages free", "Pages inactive", "Pages speculative", "Pages purgeable"):
                m = re.search(re.escape(key) + r":\s*([\d.]+)", output)
                pages[key] = int(float(m.group(1))) if m else 0
            return round(sum(pages.values()) * size / 1024**3, 2)
        except (OSError, ValueError, subprocess.SubprocessError):
            return None
    return None


def competing_blender() -> bool:
    try:
        if os.name == "nt":
            p = subprocess.run(["tasklist", "/FI", "IMAGENAME eq blender.exe", "/NH"],
                               capture_output=True, text=True, timeout=8)
            return "blender.exe" in p.stdout.lower()
        p = subprocess.run(["pgrep", "-ix", "blender"], capture_output=True, text=True, timeout=5)
        return p.returncode == 0
    except (OSError, subprocess.SubprocessError):
        # Missing process monitor means fail closed.
        return True


def resource_check(host: str) -> dict:
    disk = round(shutil.disk_usage(ROOT).free / 1024**3, 2)
    ram = free_memory_gb()
    # Mac and Windows have 16 GiB; fail closed if memory cannot be measured.
    required_disk = MAC_MIN_DISK_GB if host == "mac" else WINDOWS_MIN_DISK_GB
    active = competing_blender()
    ok = disk >= required_disk and ram is not None and ram >= MIN_MEMORY_GB and not active
    return {"ok": ok, "free_disk_gb": disk, "free_memory_gb": ram,
            "required_disk_gb": required_disk, "minimum_memory_gb": MIN_MEMORY_GB,
            "another_blender_running": active}


def commit() -> str:
    p = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                       text=True, capture_output=True, timeout=8)
    return p.stdout.strip() if p.returncode == 0 else "(unknown)"


def summary(conn, host: str, *, day: str | None = None) -> dict:
    groups = {row[0]: row[1] for row in conn.execute(
        "SELECT status,COUNT(*) FROM jobs GROUP BY status")}
    records = conn.execute(
        "SELECT id,status,attempts,run_id,output_sha256,last_error,completed FROM jobs "
        "WHERE status IN ('candidate_verified','failed','running','paused') "
        "ORDER BY COALESCE(completed,started,updated) DESC LIMIT 30"
    ).fetchall()
    result = {"host": host, "generated_at": timestamp(), "night_date": day or night_date(),
              "commit": commit(), "counts": groups,
              "recent": [
                  {"id": a, "status": b, "attempts": c, "run_id": d,
                   "sha256": e, "last_error": f, "completed": g}
                  for a,b,c,d,e,f,g in records
              ]}
    return result


def write_report(conn, host: str) -> Path:
    report = summary(conn, host)
    date = report["night_date"]
    target = BASE / "reports" / f"{date}-{host}.json"
    safe_write(target, json.dumps(report, sort_keys=True, ensure_ascii=False, indent=2) + "\n")
    lines = [f"# Interior Night Factory — {date} — {host}",
             f"Generated: {report['generated_at']}  | Git: {report['commit']}",
             "", "## Counts", ""]
    for k,v in sorted(report["counts"].items()):
        lines.append(f"- {k}: {v}")
    lines += ["", "## Latest candidates and failures", ""]
    for job in report["recent"]:
        lines.append(f"- {job['id']} — {job['status']} (attempts={job['attempts']}) "
                     + (f"SHA={job['sha256']} " if job["sha256"] else "")
                     + (f"error={job['last_error']}" if job["last_error"] else ""))
    lines += ["", "Machine verification does NOT imply reviewed, staged or cloud-published GLB.", ""]
    safe_write(target.with_suffix(".md"), "\n".join(lines))
    return target


def recover_interrupted(conn):
    # Worker lock is held. A crashed attempt reuses the same durable work slot;
    # the build transaction keeps the last verified candidate until replacement.
    with conn:
        for job_id, attempts in conn.execute(
            "SELECT id,attempts FROM jobs WHERE status='running'").fetchall():
            conn.execute(
                "UPDATE jobs SET status=?, last_error=?, updated=? WHERE id=?",
                ("queued" if attempts < 2 else "failed",
                 "Worker interrupted; previous run kept for inspection", timestamp(), job_id))


def claim(conn, host: str, max_per_night: int) -> dict | None:
    today = night_date()
    started_today = conn.execute(
        "SELECT COUNT(*) FROM jobs WHERE started LIKE ?",
        (today + "%",)).fetchone()[0]
    if started_today >= max_per_night:
        return None
    row = conn.execute(
        "SELECT id,family,form,params,attempts FROM jobs "
        "WHERE host=? AND status='queued' ORDER BY id LIMIT 1",
        (host,)).fetchone()
    if row is None:
        return None
    job_id, family, form, params_json, attempts = row
    attempt = attempts + 1
    # One durable mutable candidate per queued Form/profile, not one GLB per attempt.
    # Numerical geometry tweaks must not create new slots. The current nightly
    # worklist has one default profile per Form, regardless of params_json.
    seed = json.dumps({"family": family, "form": form,
                       "profile": "default"}, sort_keys=True,
                      separators=(",", ":"))
    run_id = "work-" + hashlib.sha256(seed.encode("utf-8")).hexdigest()[:20]
    with conn:
        conn.execute(
            "UPDATE jobs SET status='running',attempts=?,run_id=?,started=?,heartbeat=?,"
            "updated=?,source_commit=? WHERE id=?",
            (attempt,run_id,timestamp(),timestamp(),timestamp(),commit(),job_id))
    return {"id": job_id, "family": family, "form": form,
            "params": json.loads(params_json), "attempt": attempt, "run_id": run_id}


def blender_for(host: str, override: str | None) -> str:
    if override:
        return override
    if host == "mac":
        return "/Applications/Blender.app/Contents/MacOS/Blender"
    return r"C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"


def execute_job(conn, host: str, job: dict, *, blender: str, timeout: int):
    cmd = [sys.executable, str(ROOT / "tools" / "component_factory" / "workflow.py"),
           "build", "--run", job["run_id"], "--family", job["family"],
           "--form", job["form"],
           "--params", json.dumps(job["params"], separators=(",", ":"), sort_keys=True),
           "--blender", blender, "--timeout-seconds", str(timeout)]
    logfile = BASE / f"{host}.worker.log"
    env = dict(os.environ)
    if host == "mac":
        # macOS background LaunchAgents lack TCC access to the user's Documents tree.
        # Keep the shared night-worker lock in an unprotected per-user home path.
        # competing_blender() also rejects any active Blender process on this host.
        env["INTERIOR_BLENDER_LOCK_PATH"] = str(Path.home() / ".interior-night-blender.lock")
    with logfile.open("a", encoding="utf-8") as f:
        f.write(f"\nSTART {timestamp()} {job['run_id']} {job['family']}/{job['form']}\n")
        f.flush()
        try:
            process = subprocess.Popen(cmd, cwd=ROOT, stdin=subprocess.DEVNULL,
                                       stdout=f, stderr=subprocess.STDOUT, env=env)
            last_heartbeat = time.monotonic()
            while process.poll() is None:
                time.sleep(5)
                if time.monotonic() - last_heartbeat >= 25:
                    with conn:
                        conn.execute("UPDATE jobs SET heartbeat=? WHERE id=?",
                                     (timestamp(), job["id"]))
                    last_heartbeat = time.monotonic()
            code = process.returncode
            f.write(f"EXIT {timestamp()} {job['run_id']} rc={code}\n")
        except Exception:
            f.write("ERROR " + traceback.format_exc() + "\n")
            raise
    run = ROOT / "output" / "component_factory" / "runs" / job["run_id"]
    if code == 0:
        result = json.loads((run / "inspection.json").read_text(encoding="utf-8"))
        if result.get("ok") is not True or not result.get("file_sha256"):
            raise RuntimeError("GLB inspection missing after reported successful build")
        with conn:
            conn.execute(
                "UPDATE jobs SET status='candidate_verified',completed=?,updated=?,"
                "output_glb=?,output_sha256=?,last_error=NULL WHERE id=?",
                (timestamp(),timestamp(),result["file"],result["file_sha256"],job["id"]))
        return {"ok": True, "run_id": job["run_id"], "sha256": result["file_sha256"]}
    raise RuntimeError(f"Component Factory failed with exit code {code}; check {logfile}")


def tick(conn, host: str, args) -> dict:
    with worker_lock(host) as acquired:
        if not acquired:
            return {"ok": True, "status": "busy_previous_tick", "host": host}
        seed_result = seed(conn, host)
        recover_interrupted(conn)
        if not args.force and not allowed():
            report = write_report(conn, host)
            return {"ok": True, "status": "outside_night_window",
                    "now": timestamp(), "report": str(report)}
        resources = resource_check(host)
        if not resources["ok"]:
            report = write_report(conn, host)
            return {"ok": True, "status": "paused_resource_guard",
                    "resources": resources, "report": str(report)}
        job = claim(conn, host, args.max_per_night)
        if not job:
            report = write_report(conn, host)
            return {"ok": True, "status": "queue_empty_or_daily_cap",
                    "seed": seed_result, "report": str(report)}
        try:
            status = execute_job(conn, host, job,
                                 blender=blender_for(host, args.blender),
                                 timeout=args.timeout_seconds)
        except Exception as exc:
            with conn:
                conn.execute(
                    "UPDATE jobs SET status=?,last_error=?,updated=? WHERE id=?",
                    ("queued" if job["attempt"] < 2 else "failed",
                     str(exc)[:1500], timestamp(), job["id"]))
            status = {"ok": False, "status": "candidate_failed",
                      "job": job["id"], "error": str(exc)[:400]}
        status["resources_before"] = resources
        status["report"] = str(write_report(conn, host))
        return status


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("seed", "tick", "status", "report", "check"))
    parser.add_argument("--host", required=True, choices=("mac", "windows"))
    parser.add_argument("--blender", default=None)
    parser.add_argument("--timeout-seconds", type=int, default=7200)
    parser.add_argument("--max-per-night", type=int, default=12)
    parser.add_argument("--force", action="store_true",
                        help="Manual test outside nightly window (resource guards still apply)")
    args = parser.parse_args()
    if not 60 <= args.timeout_seconds <= 14400 or not 1 <= args.max_per_night <= 32:
        parser.error("timeout must be 60-14400s; max-per-night 1-32")
    try:
        with db(args.host) as conn:
            if args.command == "seed":
                result = {"ok": True, **seed(conn, args.host)}
            elif args.command == "check":
                result = {"ok": True, "now": timestamp(), "night": allowed(),
                          "resources": resource_check(args.host),
                          "plan_jobs": len(manifest_jobs(args.host))}
            elif args.command == "tick":
                result = tick(conn, args.host, args)
            elif args.command == "report":
                result = {"ok": True, "report": str(write_report(conn, args.host)),
                          "summary": summary(conn, args.host)}
            else:
                result = {"ok": True, "summary": summary(conn, args.host)}
            print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2), flush=True)
            return 0 if result.get("ok") else 2
    except (OSError, RuntimeError, ValueError, sqlite3.Error, subprocess.SubprocessError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
