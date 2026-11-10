"""Scene source loader and measured-metadata cache. Pure Python; never import bpy."""
import json,hashlib,pathlib
from interior_engine.space.layout import derive

ROOT=pathlib.Path(__file__).resolve().parents[2]

def load_scene(path):
    src=pathlib.Path(path)
    if not src.is_absolute():src=ROOT/src
    scene=json.loads(src.read_text(encoding="utf-8-sig"))
    if isinstance(scene["space"],dict) and "ref" in scene["space"]:
        ref=scene["space"]["ref"].replace("\\","/")
        if not ref.startswith("cases/spaces/") or ".." in pathlib.PurePosixPath(ref).parts:
            raise ValueError("Space ref outside allowlisted cases/spaces")
        scene_space=json.loads((ROOT/ref).read_text(encoding="utf8"))
    else:scene_space=scene["space"]
    return scene,scene_space,derive(scene_space)

def metadata_key(family,form,params):
    raw=json.dumps({"family":family,"form":form,"params":params},sort_keys=True,separators=(",",":"),ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf8")).hexdigest()[:16]

def normalize_record(record):
    return {"bbox_cm":record["bbox_cm"],"metadata":record["metadata"],
            "actual_params":record.get("actual_params",{}),"family":record["family"],"form":record["form"]}

def cached_models(scene,cache_dirs=None):
    """Find exact metadata from Blender-generated item.json. Default task15 artifacts are read-only."""
    dirs=cache_dirs or [ROOT/"output"/"task16"/"items",ROOT/"output"/"task15"/"items"]
    files=[]
    for d in dirs:
        if d.is_dir():files.extend(sorted(d.glob("*/item.json")))
    catalog={}
    for f in files:
        j=json.loads(f.read_text(encoding="utf8"))
        key=(j["family"],j["form"],json.dumps(j.get("actual_params",{}),sort_keys=True))
        catalog[key]=normalize_record(j)
    result={};missing=[]
    for it in scene["items"]:
        matches=[(k,v) for k,v in catalog.items() if k[:2]==(it["family"],it["form"])]
        if not matches:
            missing.append(it["id"]);continue
        req=it.get("params",{})
        candidates=[v for k,v in matches if all(v["actual_params"].get(name)==value for name,value in req.items())]
        if not candidates:
            missing.append(it["id"]);continue
        result[it["id"]]=candidates[0]
    return result,missing

def record_cache(record,folder):
    item_dir=pathlib.Path(folder)/ (record["family"]+"_"+record["form"]+"_"+metadata_key(record["family"],record["form"],record["actual_params"]))
    item_dir.mkdir(parents=True,exist_ok=True)
    (item_dir/"item.json").write_text(json.dumps(record,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8")
    return item_dir
