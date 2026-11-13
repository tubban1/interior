"""Capture actual Blender Registry at committed source tree and probe QA35 mat, under the shared lock.
Run this on Windows from the worktree, outside an active Blender render window.
"""
from pathlib import Path
import json, os, subprocess, sys, time
from tools.component_factory.workflow import file_lock, FactoryError

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"output"/"qa35"
BLENDER=Path(os.environ.get("INTERIOR_BLENDER") or
 r"C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe")
LOCK=Path(r"C:\Users\i95i\mcp-workspace\interior\output\.interior_blender.lock")
os.environ["INTERIOR_BLENDER_LOCK_PATH"]=str(LOCK)
OUT.mkdir(parents=True,exist_ok=True)
steps=[
 ["s0_registry",str(BLENDER),"-b","-t","1","--python",str(ROOT/"tools/production/probe_registry_blender.py"),"--",str(OUT/"s0_raw.json")],
 ["mat_probe",str(BLENDER),"-b","-t","1","--python",str(ROOT/"tests/blender_qa35_mat_probe.py")]
]
with file_lock(".interior_blender.lock"):
    for step in steps:
        name,*cmd=step
        print("QA35_START",name,flush=True)
        run=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=420)
        (OUT/(name+".log")).write_text(run.stdout+"\nSTDERR:\n"+run.stderr,encoding="utf-8")
        print("QA35_END",name,run.returncode,flush=True)
        marker = "REGISTRY_PROBE_OK" if name == "s0_registry" else "QA35_MAT_PROBE_PASS"
        if run.returncode != 0 or "Traceback" in run.stderr or marker not in run.stdout:
            print("QA35_PROBE_FAILED",name,"exit",run.returncode,"marker",marker,flush=True)
            print(run.stderr[-3500:],flush=True)
            sys.exit(1)
print("QA35_BLENDER_PROBES_COMPLETE",flush=True)
