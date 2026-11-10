"""Interior task16 pure-Python regression: 8 actual scenes, 6 negative cases, add/edit/remove."""
import copy,json,pathlib,sys,time
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from interior_engine.scene.source import load_scene,cached_models
from interior_engine.solver.relations import resolve
from interior_engine.validate.scene_checks import validate

def check(file):
    scene,params,derived=load_scene(file)
    models,missing=cached_models(scene)
    if missing:return {"id":scene["id"],"ok":False,"codes":["MEASUREMENT_REQUIRED"],"errors":[missing],"warnings":[],"missing_metadata":missing}
    sol=resolve(scene,derived,models)
    val=validate(scene,derived,sol,models)
    return {"id":scene["id"],"ok":val["ok"],"codes":[e["code"] for e in val["errors"]],"errors":val["errors"],"warnings":val["warnings"],"count":val.get("count",0),"solved":sol,"models":models}

def stability():
    base_file=ROOT/"cases"/"scenes"/"01_l_living_tea.json"
    scene,space,derived=load_scene(base_file);models,_=cached_models(scene)
    def positions(s,m):
        return {a["id"]:(a["position_cm"],a["rotation_deg"]) for a in resolve(s,derived,m)["items"]}
    baseline=positions(scene,models)
    added=copy.deepcopy(scene)
    added["items"].append({"id":"test_added","family":"plant","form":"tabletop","params":{},"place":{"on":"tea_table","at":"corner_ne"}})
    extra,missing=cached_models(added)
    newpos=positions(added,extra)
    add_ok=not missing and all(newpos[k]==v for k,v in baseline.items())
    edited=copy.deepcopy(scene)
    next(x for x in edited["items"] if x["id"]=="lamp_1")["place"]["along"]=115
    newpos=positions(edited,models)
    edit_ok=(newpos["lamp_1"]!=baseline["lamp_1"]) and all(newpos[k]==v for k,v in baseline.items() if k!="lamp_1")
    removed=copy.deepcopy(scene)
    removed["items"]=[i for i in removed["items"] if i["id"]!="lamp_1"]
    newpos=positions(removed,models)
    remove_ok=all(newpos[k]==v for k,v in baseline.items() if k!="lamp_1")
    return {"add":add_ok,"edit":edit_ok,"remove":remove_ok}

def main():
    t=time.monotonic()
    valid=sorted((ROOT/"cases"/"scenes").glob("*.json"))
    invalid=sorted((ROOT/"cases"/"scenes"/"invalid").glob("*.json"))
    results=[check(p) for p in valid];bad=[check(p) for p in invalid]
    expected={"collision":"ITEM_COLLISION","floating":"NO_SUPPORT","door_block":"DOOR_BLOCKED",
              "roof":"ROOF_CLEARANCE","narrow_path":"PATH_NARROW","unknown_reference":"UNKNOWN_ITEM","unknown_wall":"UNKNOWN_WALL"}
    negative={r["id"]:(expected[r["id"][8:]] in r.get("codes",[])) for r in bad}
    stability_result=stability()
    summary={"valid_pass":sum(r["ok"] for r in results),"valid_total":len(valid),
             "invalid_pass":sum(negative.values()),"invalid_total":len(invalid),
             "stability":stability_result,"seconds":round(time.monotonic()-t,4)}
    out={"summary":summary,"valid":[{k:v for k,v in r.items() if k not in ("solved","models")} for r in results],
         "invalid":[{k:v for k,v in r.items() if k not in ("solved","models")} for r in bad],
         "invalid_assertions":negative}
    dest=ROOT/"output"/"task20"/"verify_scene_results.json"
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(out,sort_keys=True,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
    print(json.dumps(summary,ensure_ascii=False,sort_keys=True))
    for r in results:
        if not r["ok"]:print("VALID_FAIL",r["id"],r.get("missing_metadata",[]),r.get("codes",[]))
    for r in bad:
        print("INVALID",r["id"],r.get("codes",[]))
    if not (summary["valid_pass"]==len(valid) and summary["invalid_pass"]==len(invalid) and all(stability_result.values())):
        raise SystemExit(1)

if __name__=="__main__":main()
