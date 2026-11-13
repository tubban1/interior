"""QA34 Claude runner: probe + new candidate builds, one Blender at a time.

Holds ~/.interior-night-blender.lock for the whole run (same as Codex's next.py) and sets
INTERIOR_BLENDER_LOCK_PATH to the shared Interior lock that workflow.run_blender takes per step,
so neither the Night Factory nor another agent can start Blender concurrently. Waits while any
blender.exe is alive. Never overwrites: every job has its own new run id; an existing run dir is
skipped (resume after interruption). Progress: claude_progress.json, log: claude_run.log.
"""
import json
import msvcrt
import os
import subprocess
import sys
import time
import traceback
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path.insert(0, str(ROOT))
os.environ["INTERIOR_BLENDER_LOCK_PATH"] = r"C:\Users\i95i\mcp-workspace\interior\output\.interior_blender.lock"
from tools.component_factory import workflow as w  # noqa: E402

PY = r"C:\Python314\python.exe"
RUNS = ROOT / "output" / "component_factory" / "runs"
JOBS = [
    ("qa34-claude-20261113-candle-tealight-01", "candle", "tealight",
     {"holder": "glass", "holder_diameter": 5.95, "holder_height": 7, "lit": "on", "wax": "wax_ivory"},
     ["votive@0,-1,1", "votive@1,0,0.2"]),
    ("qa34-claude-20261113-curtain-straight-01", "curtain", "straight",
     {"drop": 240, "fabric": "linen_oat", "fullness": 2.0, "open": 40, "panels": "pair", "projection": 12,
      "rod": "brass", "seed": 5, "width": 170.0},
     ["panel_right_hem", "panel_left@0,-1,0"]),
    ("qa34-claude-20261113-floor-mat-door-01", "floor_mat", "door",
     {"border_width": 3.5, "depth": 45, "edge": "dark_wood", "pile": "fabric_ink", "ridge_pitch": 3.4, "width": 75},
     ["fiber_field@0,-1,1"]),
    ("qa34-claude-20261113-bench-fabric-01", "bench", "entry",
     {"depth": 49, "frame": "walnut", "height": 50, "seat_material": "linen_oat", "width": 160},
     ["seat_cushion@0,-1,1"]),
    ("qa34-claude-20261113-curtain-straight-min-01", "curtain", "straight",
     {"width": 80, "drop": 120, "panels": "single_left", "fabric": "velvet_rust"}, ["panel_left@0,-1,0"]),
    ("qa34-claude-20261113-curtain-straight-max-01", "curtain", "straight",
     {"width": 400, "drop": 300, "fabric": "linen_sheer"}, ["panel_right@0,-1,0"]),
]


def log(msg):
    with open(OUT / "claude_run.log", "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%dT%H:%M:%S ") + msg + "\n")


def state(**kw):
    p = OUT / "claude_progress.json"
    s = json.loads(p.read_text()) if p.exists() else {"jobs": {}}
    s.update({k: v for k, v in kw.items() if k != "job"})
    if "job" in kw:
        s["jobs"][kw["job"][0]] = kw["job"][1]
    s["updated"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    p.write_text(json.dumps(s, indent=1))


def blender_alive():
    out = subprocess.check_output(["tasklist", "/FI", "IMAGENAME eq blender.exe", "/FO", "CSV"], text=True)
    return "blender.exe" in out.lower()


def wf(*args, timeout=2400):
    r = subprocess.run([PY, str(ROOT / "tools/component_factory/workflow.py"), *args], cwd=ROOT,
                       capture_output=True, text=True, timeout=timeout, env=os.environ)
    return r.returncode, (r.stdout + r.stderr)[-3000:]


def main():
    lock = open(Path.home() / ".interior-night-blender.lock", "a+b")
    while True:
        while blender_alive():
            state(phase="waiting_for_blender")
            time.sleep(30)
        try:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            break
        except OSError:
            state(phase="waiting_for_night_lock")
            time.sleep(30)
    try:
        log("START commit=" + subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip())
        if not (OUT / "claude_parameter_tests.json").exists():
            state(phase="probe")
            w.run_blender(w.resolve_blender(None), ROOT / "tests/blender_qa34_claude_probe.py", [str(OUT)],
                          OUT / "claude_probe.log", 1800)
            log("probe done")
        for run, fam, form, params, detail in JOBS:
            if (RUNS / run).exists():
                log("skip existing " + run)
                continue
            state(phase="build", job=(run, "building"))
            t = time.time()
            rc_b, out_b = wf("build", "--run", run, "--family", fam, "--form", form, "--params", json.dumps(params),
                             "--timeout-seconds", "1800")
            rc_v, out_v = wf("verify", "--run", run)
            glb = next((RUNS / run / "items").glob("*/item.glb"), None) if (RUNS / run / "items").exists() else None
            rc_r = None
            if glb is not None:
                dest = OUT / "before_after" / fam / ("after_" + run.split("20261113-")[1])
                try:
                    w.run_blender(w.resolve_blender(None), ROOT / "tools/component_factory/render_reimport.py",
                                  ["--glb", str(glb), "--out", str(dest), "--samples", "16"]
                                  + sum((["--detail", x] for x in detail), []), OUT / (run + "_render.log"), 1800)
                    rc_r = 0
                except Exception as exc:  # noqa: BLE001
                    rc_r = 1
                    log("render failed %s: %s" % (run, exc))
            ok = rc_b == 0 and rc_v == 0 and rc_r == 0
            log("%s build=%s verify=%s render=%s ok=%s secs=%d" % (run, rc_b, rc_v, rc_r, ok, time.time() - t))
            if not ok:
                log(out_b + "\n" + out_v)
            state(job=(run, "ok" if ok else "failed"))
        state(phase="complete")
        log("DONE")
    except Exception as exc:  # noqa: BLE001
        state(phase="failed", error=str(exc), trace=traceback.format_exc())
        log("FAILED " + traceback.format_exc())
        raise
    finally:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
        lock.close()


if __name__ == "__main__":
    main()
