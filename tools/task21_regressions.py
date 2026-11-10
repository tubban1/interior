"""Serial task21 regressions, preserving task20 evidence and Blender exclusivity."""
import json
import os
import pathlib
import subprocess
import sys
import time

ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/"output"/"task21"
OUT.mkdir(parents=True,exist_ok=True)
CASES=("verify_scene.py","verify_mcp_persistence.py","verify_mcp.py")
env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","INTERIOR_VERIFY_MCP_OUT":str(OUT)}
rows=[]
for name in CASES:
    start=time.perf_counter()
    print("START",name,flush=True)
    with (OUT/(name+".stdout.log")).open("w",encoding="utf-8") as stdout, (OUT/(name+".stderr.log")).open("w",encoding="utf-8") as stderr:
        try:
            run=subprocess.run([sys.executable,"-B","-u",str(ROOT/"tests"/name)],cwd=ROOT,env=env,
                               stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,
                               timeout=1800,creationflags=(subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0))
            code=run.returncode
        except subprocess.TimeoutExpired:
            code=124
            stderr.write("REGRESSION_TIMEOUT\n")
    row={"test":name,"exit_code":code,"elapsed_s":round(time.perf_counter()-start,3),
         "stdout":str(OUT/(name+".stdout.log")),"stderr":str(OUT/(name+".stderr.log"))}
    rows.append(row)
    (OUT/"regression_results.json").write_text(json.dumps({"tests":rows},indent=2)+"\n",encoding="utf-8")
    print("DONE",name,"exit",code,"seconds",row["elapsed_s"],flush=True)
    if code!=0: break
print("SUMMARY",json.dumps({"tests":[{"test":x["test"],"exit_code":x["exit_code"]} for x in rows]}),flush=True)
if len(rows)!=len(CASES) or any(x["exit_code"]!=0 for x in rows):
    raise SystemExit(1)
