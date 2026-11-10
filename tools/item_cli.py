"""Run with Blender -b --python tools/item_cli.py -- --family table --form round --params '{}'.
Alternatively --request '{"family":"table","form":"round","params":{}}' or --request-file file.
"""
import pathlib,sys,argparse,json,hashlib
BASE=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE))
import bpy
from interior_engine.catalog import registry
from interior_engine.catalog.modeling import select_only
from interior_engine.render.studio import setup_item,render

def serial(obj):return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False)
def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    parser=argparse.ArgumentParser()
    for s in ("family","form","params","request","request-file","dest"):parser.add_argument("--"+s)
    a=parser.parse_args(args)
    raw=json.loads(pathlib.Path(a.request_file).read_text(encoding="utf8")) if a.request_file else json.loads(a.request) if a.request else {"family":a.family,"form":a.form,"params":json.loads(a.params or "{}")}
    family,form,p=raw["family"],raw["form"],raw.get("params",{})
    actual,notes=registry.normalize(registry.get(family,form),p)
    tag=hashlib.sha256(serial({"family":family,"form":form,"params":actual}).encode()).hexdigest()[:16]
    folder=(pathlib.Path(a.dest).resolve() if a.dest else BASE/"output"/"items")/(family+"_"+form+"_"+tag)
    folder.mkdir(parents=True,exist_ok=True)
    ob,record=registry.generate(family,form,p)
    record["item_id"]=folder.name;record["input_params"]=p
    (folder/"item.json").write_text(json.dumps(record,sort_keys=True,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    select_only(ob)
    bpy.ops.export_scene.gltf(filepath=str(folder/"item.glb"),export_format="GLB",use_selection=True,export_extras=True,export_apply=True,export_texcoords=False)
    bpy.ops.object.select_all(action="DESELECT")
    setup_item(record["bbox_cm"])
    render(folder/"preview.png")
    print("INTERIOR_ITEM_RESULT",serial({"directory":str(folder),"clamps":notes,"bounds_cm":record["bbox_cm"]}))
if __name__=="__main__":main()
