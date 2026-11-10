"""Verify pure-Python room derivation, runtime schema, and 4 original Blender exports."""
import json, pathlib, sys, traceback
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from interior_engine.space.layout import derive, roof_height, schema_errors
OUT=ROOT/"output/task20"/"verify_space"
OUT.mkdir(parents=True,exist_ok=True)
cases=sorted((ROOT/"cases/spaces").glob("[0-9]*.json"))
expected_codes={"opening_outside_wall":"OPENING_OUTSIDE_WALL",
                "openings_overlap":"OPENINGS_OVERLAP",
                "opening_too_tall":"OPENING_TOO_TALL",
                "negative_dimension":"OUT_OF_RANGE",
                "unknown_shell":"UNKNOWN_SHELL",
                "missing_required":"MISSING_REQUIRED"}
results={"valid":[],"invalid":[],"status":"running"}
for path in cases:
    row={"case":path.stem}
    try:
        params=json.loads(path.read_text(encoding="utf-8"))
        actual=derive(params)
        old_path=ROOT/"output/task13/spaces"/params["id"]/"space.json"
        old=json.loads(old_path.read_text(encoding="utf-8"))
        keys=("id","parameters","outline_cm","walls","zones","floor_area_m2",
              "usable_floor_area_m2","validation")
        diff=[k for k in keys if actual.get(k)!=old.get(k)]
        row.update(ok=not diff and actual["validation"]["ok"],
                   different_fields=diff,walls=len(actual["walls"]),
                   zones=len(actual["zones"]),
                   floor_area_m2=actual["floor_area_m2"])
        if params["shell"]["type"]=="sloped_attic":
            row["height_at_west_cm"]=roof_height(params,-float(params["shell"]["width"])/2,0)
            row["height_at_east_cm"]=roof_height(params,float(params["shell"]["width"])/2,0)
    except Exception as exc:
        row.update(ok=False,error=str(exc))
    results["valid"].append(row)
    print("SPACE_VALID",row,flush=True)
for path in sorted((ROOT/"cases/spaces/invalid").glob("*.json")):
    row={"case":path.stem}
    try:
        params=json.loads(path.read_text(encoding="utf-8"))
        actual=derive(params)
        v=actual["validation"]
        codes=[e["code"] for e in v["errors"]]
        proper=all(all(k in e for k in ("code","message","suggestion")) for e in v["errors"])
        row.update(ok=not v["ok"] and expected_codes.get(path.stem) in codes and proper,
                   codes=codes,errors=v["errors"])
    except Exception as exc:
        row.update(ok=False,error=str(exc),traceback=traceback.format_exc())
    results["invalid"].append(row)
    print("SPACE_INVALID",row["case"],row.get("codes"),row["ok"],flush=True)
results["status"]="PASS" if len(results["valid"])==4 and len(results["invalid"])>=6 and all(x["ok"] for x in results["valid"]+results["invalid"]) else "FAIL"
(OUT/"space_validation.json").write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("SPACE_TEST_STATUS",results["status"],flush=True)
raise SystemExit(0 if results["status"]=="PASS" else 1)
