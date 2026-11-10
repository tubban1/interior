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
    parser.add_argument("--cache-dir",default=None,
                        help="Item metadata cache directory; defaults to output/cache/items")
    parser.add_argument("--quality",choices=("preview","eevee"),default="preview")
    parser.add_argument("--no-render",action="store_true",help="Export scene files without running any render")
    parser.add_argument("--preset",choices=("morning","daylight","evening","night"))
    parser.add_argument("--views",default="plan,interior",help="Comma-separated plan,interior,eye_level")
    args=parser.parse_args(argv)
    views=tuple(x.strip() for x in args.views.split(",") if x.strip())
    if not views or len(set(views))!=len(views) or any(v not in ("plan","interior","eye_level") for v in views):
        parser.error("--views must be unique plan,interior,eye_level values")
    scene,space_params,layout=load_scene(args.input)
    name=scene["id"]
    if not name or not all(c.isalnum() or c in "_-" for c in name):raise ValueError("Unsafe scene id")
    dest=pathlib.Path(args.dest)
    if not dest.is_absolute():dest=ROOT/dest
    # Default beside the containing scene-output directory; CLI output unchanged.
    # No hard-coded task16 cache fallback: custom --dest never writes into task16.
    cache_dir=pathlib.Path(args.cache_dir) if args.cache_dir is not None else ROOT/"output"/"cache"/"items"
    if not cache_dir.is_absolute():cache_dir=ROOT/cache_dir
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
        # Cache by normalized parameters, independently of output quality and model export.
        record_cache(metadata,cache_dir)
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
    if exported and not args.no_render:
        if args.quality=="preview":
            result.update(render_scene(folder,scene,layout,solved))
        else:
            result.update(render_scene(folder,scene,layout,solved,quality="eevee",
                                       preset=args.preset,views=views))
        result["elapsed_s"]=round(time.monotonic()-begin,3)
    print("INTERIOR_SCENE_RESULT",json.dumps(result,sort_keys=True,ensure_ascii=False),flush=True)
    if not exported:raise SystemExit(2)

if __name__=="__main__":
    try:run()
    except Exception:
        traceback.print_exc()
        raise
