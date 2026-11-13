"""Deterministically plan safe host dispatch; execute only with explicit local authorization."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
MIN_RAM=2500*1024**2

def plan(tasks, hosts, min_ram=MIN_RAM):
    eligible=[]
    for h in hosts:
        if h.get("blender_busy") is not False or not isinstance(h.get("available_ram_bytes"),int) or h["available_ram_bytes"]<min_ram: continue
        eligible.append(h)
    eligible.sort(key=lambda h:(h.get("cpu_load_pct", 0) if isinstance(h.get("cpu_load_pct"),(int,float)) else 0,
                                    -h["available_ram_bytes"],str(h.get("host",""))))
    assignments=[]
    for i,t in enumerate(tasks):
        assignments.append({"task_id":t["task_id"],"family":t["family_id"],"form":t.get("form"),"host":eligible[i%len(eligible)].get("host"),"wave":i//len(eligible)+1} if eligible else {"task_id":t["task_id"],"family":t["family_id"],"form":t.get("form"),"host":None,"wave":None,"blocked":"no idle host meets RAM threshold"})
    return {"schema_version":"interior.dispatch_plan.v1","status":"plan_only","eligible_hosts":[h.get("host") for h in eligible],"parallel_slots":len(eligible),"waves":(len(tasks)+len(eligible)-1)//len(eligible) if eligible else 0,"assignments":assignments,"remote_agents_contacted":False}

def run_local(task, workflow=ROOT/"tools/component_factory/workflow.py", runs=ROOT/"output/production/dispatch"):
    if not task.get("form"): raise ValueError("Task has no defined Form")
    # Same Form/profile uses the same working candidate across retries.
    seed=json.dumps({"family":task["family_id"],"form":task["form"],
                     "profile":task.get("profile_id","default")},sort_keys=True,separators=(",",":"))
    run="work-"+hashlib.sha256(seed.encode()).hexdigest()[:20]
    folder=runs/run; folder.mkdir(parents=True,exist_ok=True)
    log=folder/"dispatch.log"
    cmds=[[sys.executable,str(workflow),"build","--run",run,"--family",task["family_id"],"--form",task["form"],"--params",json.dumps(task.get("params",{}),sort_keys=True)],[sys.executable,str(workflow),"verify","--run",run]]
    with log.open("w",encoding="utf8") as out:
        for cmd in cmds:
            proc=subprocess.run(cmd,cwd=ROOT,stdout=out,stderr=subprocess.STDOUT,check=False)
            if proc.returncode: raise RuntimeError(f"workflow failed ({proc.returncode}); see {log}")
    return {"task_id":task["task_id"],"run_id":run,"log":str(log),"status":"built_and_verified"}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--worklist",type=Path,
        help="Saved interior.live_form_worklist.v2 JSON; otherwise dynamically inspect current source")
    p.add_argument("--hosts",type=Path,required=True,help="JSON array of current host_probe records")
    p.add_argument("--runs",action="append",type=Path,default=[],
                   help="External Blender run roots to avoid rescheduling evidenced completed Forms")
    p.add_argument("--limit",type=int,default=10)
    p.add_argument("--min-ram-gib",type=float,default=2.5)
    p.add_argument("--execute-local",action="store_true")
    p.add_argument("--task-id")
    p.add_argument("--workflow",type=Path,default=ROOT/"tools/component_factory/workflow.py")
    a=p.parse_args(argv)
    if a.limit<1 or a.limit>500 or not 1.0<=a.min_ram_gib<=128:
        p.error("Invalid dispatch limit or minimum free memory")
    if a.worklist:
        live=json.loads(a.worklist.read_text(encoding="utf-8-sig"))
        if live.get("schema_version")!="interior.live_form_worklist.v2":
            p.error("Only canonical live_form_worklist.v2 is dispatchable")
    else:
        if __package__:
            from .live_worklist import build as build_live
        else:
            from live_worklist import build as build_live
        live=build_live(run_roots=a.runs)
    hosts=json.loads(a.hosts.read_text(encoding="utf-8-sig"))
    if not isinstance(hosts,list):
        p.error("Hosts must be a JSON array of probe snapshots")
    if len({h.get("host") for h in hosts})!=len(hosts):
        p.error("Duplicate host names in probe snapshot")
    tasks=[]
    for x in live["tasks"]:
        if (not x.get("form") or not x.get("source_declared") or
                x.get("published") or x.get("build_status")=="technical_verified"):
            continue
        # A static source declaration alone is not a completed Blender import.
        # An authoring task still needs Blender validation in stage 2.
        tasks.append(dict(x))
        if len(tasks)>=a.limit:
            break
    threshold=int(a.min_ram_gib*1024**3)
    result=plan(tasks,hosts,threshold)
    if a.execute_local:
        if not a.task_id:
            p.error("--execute-local requires one exact --task-id")
        wanted=next((x for x in tasks if x["task_id"]==a.task_id),None)
        if wanted is None:
            p.error("Task ID is absent or already technically verified")
        local_host=platform.node()
        snapshot=next((h for h in hosts if h.get("host")==local_host),None)
        if snapshot is None or snapshot not in [h for h in hosts if h.get("host") in result["eligible_hosts"]]:
            p.error("Local host is not available in the probe snapshot")
        if __package__:
            from .host_probe import probe
        else:
            from host_probe import probe
        live_probe=probe()
        if (live_probe.get("blender_busy") is not False or
                not isinstance(live_probe.get("available_ram_bytes"),int) or
                live_probe["available_ram_bytes"]<threshold):
            p.error("Local host currently busy or insufficient free RAM; stale snapshot rejected")
        # Never invoke a "remote" host through an unattended local command.
        result["local_execution"]=run_local(
            {"task_id":wanted["task_id"],"family_id":wanted["family_id"],
             "form":wanted["form"]},a.workflow)
    print(json.dumps(result,indent=2,sort_keys=True))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
