"""Deterministically plan safe host dispatch; execute only with explicit local authorization."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, subprocess, sys, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
MIN_RAM=2500*1024**2

def plan(tasks, hosts, min_ram=MIN_RAM):
    eligible=[]
    for h in hosts:
        if h.get("blender_busy") is not False or not isinstance(h.get("available_ram_bytes"),int) or h["available_ram_bytes"]<min_ram: continue
        eligible.append(h)
    eligible.sort(key=lambda h:(-h["available_ram_bytes"],str(h.get("host",""))))
    assignments=[]
    for i,t in enumerate(tasks):
        assignments.append({"task_id":t["task_id"],"family":t["family_id"],"form":t.get("form"),"host":eligible[i%len(eligible)].get("host"),"wave":i//len(eligible)+1} if eligible else {"task_id":t["task_id"],"family":t["family_id"],"form":t.get("form"),"host":None,"wave":None,"blocked":"no idle host meets RAM threshold"})
    return {"schema_version":"interior.dispatch_plan.v1","status":"plan_only","eligible_hosts":[h.get("host") for h in eligible],"parallel_slots":len(eligible),"waves":(len(tasks)+len(eligible)-1)//len(eligible) if eligible else 0,"assignments":assignments,"remote_agents_contacted":False}

def run_local(task, workflow=ROOT/"tools/component_factory/workflow.py", runs=ROOT/"output/production/dispatch"):
    if not task.get("form"): raise ValueError("Task has no defined Form")
    seed=f"{task['task_id']}:{time.time_ns()}"; run="dispatch-"+hashlib.sha256(seed.encode()).hexdigest()[:16]
    folder=runs/run; folder.mkdir(parents=True,exist_ok=False)
    log=folder/"dispatch.log"
    cmds=[[sys.executable,str(workflow),"build","--run",run,"--family",task["family_id"],"--form",task["form"],"--params","{}"],[sys.executable,str(workflow),"verify","--run",run]]
    with log.open("w",encoding="utf8") as out:
        for cmd in cmds:
            proc=subprocess.run(cmd,cwd=ROOT,stdout=out,stderr=subprocess.STDOUT,check=False)
            if proc.returncode: raise RuntimeError(f"workflow failed ({proc.returncode}); see {log}")
    return {"task_id":task["task_id"],"run_id":run,"log":str(log),"status":"built_and_verified"}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--worklist",type=Path,help="optional saved interior.live_worklist.v1.json"); p.add_argument("--hosts",type=Path,required=True,help="JSON array of host probe records"); p.add_argument("--limit",type=int,default=10); p.add_argument("--min-ram-gib",type=float,default=2.5); p.add_argument("--execute-local",action="store_true"); p.add_argument("--task-id"); p.add_argument("--workflow",type=Path,default=ROOT/"tools/component_factory/workflow.py")
    a=p.parse_args(argv)
    if a.worklist:
        live=json.loads(a.worklist.read_text())
        if live.get("schema_version")!="interior.live_worklist.v1": p.error("--worklist must be live_worklist.v1; canonical Family-only list is not dispatchable")
    else:
        from live_worklist import build as build_live
        live=build_live()
    hosts=json.loads(a.hosts.read_text()); tasks=[]
    for x in live["tasks"]:
        if not x.get("form_registered"): continue
        tasks.append(dict(x,task_id=f"family:{x['family_id']}/form:{x['form']}"))
        if len(tasks)>=a.limit: break
    result=plan(tasks,hosts,a.min_ram_gib*1024**3)
    if a.execute_local:
        local=next((h for h in hosts if h.get("host")==platform.node() and h.get("blender_busy") is False),None)
        if not local: p.error("local host is not authorized and idle in host JSON")
        chosen=next((t for t in tasks if t["task_id"]==a.task_id and t.get("form")),None) if a.task_id else None
        if not chosen: p.error("--execute-local requires one eligible --task-id")
        result["local_execution"]=run_local({"task_id":chosen["task_id"],"family_id":chosen["family_id"],"form":chosen["form"]},a.workflow)
    print(json.dumps(result,indent=2,sort_keys=True)); return 0
if __name__=="__main__": raise SystemExit(main())
