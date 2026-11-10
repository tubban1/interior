"""Generate version-controlled item metadata fixtures using Blender (no GLB/images).

Run: blender -b -t 1 --python tools/build_test_fixtures.py
Loads all 8 positive and 7 negative scene inputs, plus the A4 stability addition.
Results are deterministic and include only measured bbox and mount/surfaces.
"""
import json, pathlib, sys, time
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import bpy
from interior_engine.catalog import registry
from interior_engine.scene.source import metadata_key

CASES=sorted((ROOT/"cases"/"scenes").glob("*.json"))+sorted((ROOT/"cases"/"scenes"/"invalid").glob("*.json"))
FIXTURES=ROOT/"tests"/"fixtures"/"item_metadata"
specs={}
for path in CASES:
    data=json.loads(path.read_text(encoding="utf-8-sig"))
    for it in data.get("items",[]):
        key=(it["family"],it["form"],json.dumps(it.get("params",{}),sort_keys=True))
        specs[key]=(it["family"],it["form"],it.get("params",{}))
specs[("plant","tabletop","{}")]=("plant","tabletop",{})
FIXTURES.mkdir(parents=True,exist_ok=True)
begin=time.monotonic()
print(f"FIXTURES_START n={len(specs)}",flush=True)
for idx,(family,form,params) in enumerate(sorted(specs.values(),key=lambda t:(t[0],t[1],json.dumps(t[2],sort_keys=True)))):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    _root,record=registry.generate(family,form,params)
    metadata=record["metadata"]
    slim={"family":family,"form":form,"actual_params":record["actual_params"],
          "bbox_cm":record["bbox_cm"],
          "metadata":{k:metadata[k] for k in ("mount","support_surfaces","clearance_cm","role") if k in metadata}}
    tag=metadata_key(family,form,slim["actual_params"])
    dest=FIXTURES/(family+"_"+form+"_"+tag)
    dest.mkdir(parents=True,exist_ok=True)
    (dest/"item.json").write_text(json.dumps(slim,sort_keys=True,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"FIXTURE {idx+1}/{len(specs)} {family}/{form} {tag} elapsed_s={time.monotonic()-begin:.2f}",flush=True)
print(f"FIXTURES_DONE count={len(specs)} elapsed_s={time.monotonic()-begin:.2f}",flush=True)
