#!/usr/bin/env python3
"""Run inside actual Blender -b -t 1 only: snapshot concrete runtime registry."""
import hashlib
import json
import pathlib
import subprocess
import sys
from datetime import datetime,timezone

ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from interior_engine.catalog.registry import list_items  # Blender bpy required
items=list_items()
rows=sorted(({"family":x["family"],"form":x["form"],
    "param_count":len(x["params"]),"params":x["params"],"generator":x["generator"]} for x in items),
    key=lambda x:(x["family"],x["form"]))
keys=[(x["family"],x["form"]) for x in rows]
if len(keys)!=len(set(keys)):
    raise RuntimeError("Runtime duplicate Registry keys")
commit=subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip()
result={"schema_version":1,"source_commit":commit,
        "blender_version":".".join(str(x) for x in __import__("bpy").app.version[:3]),
        "generated_at":datetime.now(timezone.utc).isoformat(),
        "form_count":len(rows),"family_count":len(set(x["family"] for x in rows)),
        "items_tree_oid":subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD:interior_engine/catalog/items"],text=True).strip(),
        "registry_blob_oid":subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD:interior_engine/catalog/registry.py"],text=True).strip(),
        "forms":rows}
out=pathlib.Path(sys.argv[-1]).resolve()
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
print("REGISTRY_PROBE_OK",out,len(rows),flush=True)
