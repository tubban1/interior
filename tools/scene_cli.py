"""A4 scene CLI: blender -b -t 1 --python tools/scene_cli.py -- --input cases/scenes/01_l_living_tea.json --dest output/task16/scenes."""
import sys,json,pathlib,argparse,time,traceback
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import bpy
from interior_engine.scene.source import load_scene,record_cache
from interior_engine.space.generator import generate as generate_space
from interior_engine.catalog import registry
from interior_engine.solver.relations import resolve
from interior_engine.validate.scene_checks import validate
from interior_engine.export.scene_glb import export_scene
from interior_engine.scene.preview import render_scene

def run():
    argv=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    parser=argparse.ArgumentParser()
    parser.add_argument("--input",required=True)
    parser.add_argument("--dest",default="output/task16/scenes")
    args=parser.parse_args(argv)
    scene,space_params,layout=load_scene(args.input)
    name=scene["id"]
    if not name or not all(c.isalnum() or c in "_-" for c in name):raise ValueError("Unsafe scene id")
    dest=pathlib.Path(args.dest)
    if not dest.is_absolute():dest=ROOT/dest
    folder=dest/name;folder.mkdir(parents=True,exist_ok=True)
    begin=time.monotonic()
    if not layout["validation"]["ok"]:
        raise ValueError("Invalid space: "+json.dumps(layout["validation"]["errors"]))
    space=generate_space(space_params)
    roots={};models={}
    for item in sorted(scene["items"],key=lambda i:i["id"]):
        iid=item["id"]
        spec=registry.get(item["family"],item["form"])
        root,metadata=registry.generate(item["family"],item["form"],item.get("params",{}),instance_id=iid)
        roots[iid]=root
        models[iid]={"bbox_cm":metadata["bbox_cm"],"metadata":metadata["metadata"],
                     "actual_params":metadata["actual_params"],"family":item["family"],"form":item["form"]}
        # Cache by normalized parameters to support subsequent bpy-free consistency checks.
        record_cache(metadata,ROOT/"output"/"task16"/"items")
    solved=resolve(scene,layout,models)
    checks=validate(scene,layout,solved,models)
    for item in solved["items"]:
        root=roots[item["id"]]
        root.location=tuple(v/100 for v in item["position_cm"])
        root.rotation_euler[2]=item["rotation_deg"]*3.141592653589793/180
    bpy.context.view_layer.update()
    exported=export_scene(folder,scene,layout,solved,checks,roots)
    result={"id":name,"validation_ok":checks["ok"],"errors":checks["errors"],
            "warnings":checks["warnings"],"elapsed_s":round(time.monotonic()-begin,3),
            "destination":str(folder)}
    if exported:
        result.update(render_scene(folder,scene,layout,solved))
        result["elapsed_s"]=round(time.monotonic()-begin,3)
    print("INTERIOR_SCENE_RESULT",json.dumps(result,sort_keys=True,ensure_ascii=False),flush=True)
    if not exported:raise SystemExit(2)

if __name__=="__main__":
    try:run()
    except Exception:
        traceback.print_exc()
        raise
