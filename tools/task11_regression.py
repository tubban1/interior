"""Re-run every registered default shape 3 times in independent, single-thread Blender processes.
Keep original failure evidence in runs.json/form_results.json.
"""
import concurrent.futures, json, pathlib, time, traceback, sys
import task11_audit as audit
def main():
    t=time.time()
    specs=json.loads((audit.OUT/"specs.json").read_text(encoding="utf8"))
    results=[];jobs=[(s,n) for s in specs for n in (1,2,3)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as p:
        futures={p.submit(audit.form_run,job):job for job in jobs}
        for f in concurrent.futures.as_completed(futures):
            result=f.result();results.append(result)
            if len(results)%10==0 or not result["ok"]:
                print("RECHECK",len(results),"/",len(jobs),result["family"],result["form"],result["run"],"ok",result["ok"],flush=True)
                audit.write_json("runs_singlethread_partial.json",results)
    results.sort(key=lambda x:(x["family"],x["form"],x["run"]))
    audit.write_json("runs_singlethread.json",results)
    all_results=[]
    for s in specs:
        a=[x for x in results if x["family"]==s["family"] and x["form"]==s["form"]]
        ok=len(a)==3 and all(x["ok"] for x in a)
        same=ok and len(set(x["sha256_glb"] for x in a))==1 and len(set(x["sha256_json"] for x in a))==1
        all_results.append({"family":s["family"],"form":s["form"],"generated":ok,"deterministic":same,
            "sha256_glb":[x["sha256_glb"] for x in a],"sha256_json":[x["sha256_json"] for x in a],
            "node_count":a[0].get("glb",{}).get("node_count") if a else 0,
            "glb_nodes":a[0].get("glb",{}).get("nodes") if a else [],"vertex_count":a[0].get("glb",{}).get("vertices") if a else 0,
            "errors":[x.get("error") or x.get("glb_error") for x in a if not x["ok"]]})
    audit.write_json("form_results_singlethread.json",all_results)
    print("SINGLE_THREAD_FINAL",len(specs),"pass",sum(x["deterministic"] for x in all_results),"fail",len(specs)-sum(x["deterministic"] for x in all_results),"seconds",round(time.time()-t),flush=True)
    (audit.OUT/"singlethread_finished.txt").write_text(str(time.time()),encoding="utf8")
if __name__=="__main__":
    try:main()
    except Exception:traceback.print_exc();sys.exit(1)
