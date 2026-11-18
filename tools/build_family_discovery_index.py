#!/usr/bin/env python3
"""Deterministic compile of the 2973 residential Family candidates plus the commercial extension."""
from __future__ import annotations
import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
EXTENSION=ROOT/"catalog/commercial_inventory_extension.v1.json"
def build(index_path:Path=ROOT/"catalog/home_inventory_open_world.v4.json")->dict:
    data=json.loads(index_path.read_text(encoding="utf8"))
    categories={c["id"]:c.get("label_zh","") for c in data["categories"]}
    families=[]
    seen=set()
    extension=json.loads(EXTENSION.read_text(encoding="utf8"))
    if extension.get("schema_version")!=1:raise ValueError("Invalid commercial extension")
    for f in data["families"]+extension["families"]:
        fid=f["family_id"]
        if fid in seen:raise ValueError("Duplicate Family: "+fid)
        seen.add(fid)
        if f["category"] not in categories:raise ValueError("Unknown category: "+f["category"])
        families.append({"family":fid,"category":f["category"],
                         "category_zh":categories[f["category"]],
                         "name_zh":f.get("name_zh") or "",
                         "name_en":f.get("name_en") or fid.replace("_"," "),
                         "candidate_forms":sorted(set(f.get("forms") or []))})
    return {"schema_version":1,"source":"catalog/home_inventory_open_world.v4.json",
            "extension_source":"catalog/commercial_inventory_extension.v1.json",
            "category_count":len(categories),
            "families":sorted(families,key=lambda x:x["family"])}
def main()->int:
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,default=ROOT/"cloud/family_discovery_index.v1.json")
    p.add_argument("--verify",action="store_true")
    a=p.parse_args()
    payload=json.dumps(build(),ensure_ascii=False,sort_keys=True,indent=2)+"\n"
    if a.verify:
        if not a.out.is_file() or a.out.read_text(encoding="utf8")!=payload:raise ValueError("Family index stale")
    else:
        a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(payload,encoding="utf8")
    print(json.dumps({"families":len(build()["families"]),"bytes":len(payload.encode()),"verified":a.verify}))
    return 0
if __name__=="__main__":raise SystemExit(main())
