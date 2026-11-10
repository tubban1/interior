"""Export actual registry specs in Blender, no geometry or rendering."""
import bpy,pathlib,sys,json
BASE=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE))
from interior_engine.catalog import registry
target=BASE/"output"/"task11";target.mkdir(parents=True,exist_ok=True)
specs=registry.list_items()
(target/"specs.json").write_text(json.dumps(specs,indent=2,sort_keys=True,ensure_ascii=False,default=str),encoding="utf-8")
print("TASK11_SPECS",len(set(x["family"] for x in specs)),len(specs))
