"""Pure-Python eight-case determinism and task19 coordinate comparison."""
import json,pathlib,hashlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from interior_engine.scene.source import load_scene,cached_models
from interior_engine.solver.relations import resolve
from interior_engine.validate.scene_checks import validate
audit=[]
for case in sorted((ROOT/"cases"/"scenes").glob("*.json")):
    scene,params,layout=load_scene(case)
    models,missing=cached_models(scene)
    if missing:raise RuntimeError(str(missing))
    solutions=[resolve(scene,layout,models) for _ in range(3)]
    digest=[hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":")).encode()).hexdigest() for x in solutions]
    check=validate(scene,layout,solutions[0],models)
    old_path=ROOT/"output"/"task19"/"scenes"/scene["id"]/"scene.json"
    old=json.loads(old_path.read_text(encoding="utf-8")) if old_path.is_file() else {}
    old_pos={x["id"]:x["position_cm"] for x in old.get("solved_items",[])}
    changes=[{"id":x["id"],"old":old_pos.get(x["id"]),"new":x["position_cm"],"reason":x["basis"]}
             for x in solutions[0]["items"] if x["id"] in old_pos and old_pos[x["id"]]!=x["position_cm"]]
    audit.append({"scene":scene["id"],"ok":check["ok"],"errors":[x["code"] for x in check["errors"]],
                  "warnings":[x["code"] for x in check["warnings"]],"deterministic_3x":len(set(digest))==1,
                  "sha256":digest[0],"coordinate_changes":changes})
out=ROOT/"output"/"task20"/"scene_audit.json"
out.write_text(json.dumps(audit,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
print(json.dumps([{"scene":x["scene"],"ok":x["ok"],"deterministic":x["deterministic_3x"],"changes":len(x["coordinate_changes"]),"warnings":x["warnings"]} for x in audit],ensure_ascii=False))
if any(not x["ok"] or not x["deterministic_3x"] for x in audit):raise SystemExit(1)
