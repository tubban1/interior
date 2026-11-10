"""Task11: one isolated Blender process per form/run, no preview for repeat runs."""
import argparse, hashlib, json, pathlib, sys
BASE=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE))
import bpy
from interior_engine.catalog import registry
from interior_engine.catalog.modeling import select_only

def serial(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False)
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--family",required=True);p.add_argument("--form",required=True);p.add_argument("--dest",required=True)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    spec=registry.get(a.family,a.form);actual,_=registry.normalize(spec,{})
    tag=hashlib.sha256(serial({"family":a.family,"form":a.form,"params":actual}).encode()).hexdigest()[:16]
    folder=pathlib.Path(a.dest).resolve()/(a.family+"_"+a.form+"_"+tag);folder.mkdir(parents=True,exist_ok=True)
    ob,record=registry.generate(a.family,a.form,{})
    record["item_id"]=folder.name;record["input_params"]={}
    (folder/"item.json").write_text(json.dumps(record,sort_keys=True,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    select_only(ob)
    bpy.ops.export_scene.gltf(filepath=str(folder/"item.glb"),export_format="GLB",use_selection=True,export_extras=True,export_apply=True,export_texcoords=False)
    print("TASK11_ONCE",serial({"family":a.family,"form":a.form,"dest":str(folder)}))
if __name__=="__main__":main()
