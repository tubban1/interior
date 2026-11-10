"""Sequential task20 regressions. A single worker; at most one Blender process at a time."""
import json,pathlib,subprocess,sys,time,traceback
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/"output"/"task20"
LOGS=OUT/"regressions";LOGS.mkdir(parents=True,exist_ok=True)
BLENDER=r"C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"
PYTHON=sys.executable
plans=[
  ("verify_space",[PYTHON,"-B","tests/verify_space.py"]),
  ("verify_scene",[PYTHON,"-B","tests/verify_scene.py"]),
  ("verify_rotation",[PYTHON,"-B","tests/verify_rotation.py"]),
  ("verify_mcp_persistence",[PYTHON,"-B","tests/verify_mcp_persistence.py"]),
  ("verify_task01",[PYTHON,"-B","-u","tests/verify_task01.py"]),
  ("verify_lighting",[BLENDER,"-b","-t","1","--python","tests/verify_lighting.py","--","--run","1"])
]
for i in (4,5,6,7,8,9):
    name=f"verify_task{i:02d}"
    plans.append((name,[BLENDER,"-b","-t","1","--python",f"tests/{name}.py","--",str(OUT/"legacy"/name)]))
results=[];summary=OUT/"regression_results.json"
for i,(name,cmd) in enumerate(plans,1):
    start=time.monotonic()
    with (OUT/"regression_progress.log").open("a",encoding="utf-8") as s:
        s.write(f"START {i}/{len(plans)} {name}\n")
    with (LOGS/(name+".stdout.log")).open("w",encoding="utf-8") as out, (LOGS/(name+".stderr.log")).open("w",encoding="utf-8") as err:
        try:
            proc=subprocess.run(cmd,cwd=ROOT,stdout=out,stderr=err,stdin=subprocess.DEVNULL,timeout=360,
                                creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            code=proc.returncode;note=""
        except subprocess.TimeoutExpired as ex:
            code=124;note="Timed out at 360s"
        except Exception as ex:
            code=125;note=repr(ex)
    entry={"name":name,"exit_code":code,"elapsed_s":round(time.monotonic()-start,3),
           "stdout":str(LOGS/(name+".stdout.log")),"stderr":str(LOGS/(name+".stderr.log")),"note":note}
    results.append(entry)
    summary.write_text(json.dumps(results,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"REGRESSION {i}/{len(plans)} {name} code={code} seconds={entry['elapsed_s']}",flush=True)
    with (OUT/"regression_progress.log").open("a",encoding="utf-8") as s:
        s.write(f"END {name} code={code} elapsed_s={entry['elapsed_s']}\n")
print("REGRESSIONS_DONE",len(results),"passed",sum(x["exit_code"]==0 for x in results),flush=True)
if any(x["exit_code"]!=0 for x in results):raise SystemExit(1)
