"""Verify A6 by actually reimporting the MCP GLB in Blender -b -t 1."""
import bpy,sys,json,pathlib,argparse
argv=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
a=argparse.ArgumentParser();a.add_argument("--glb",required=True);a.add_argument("--scene-json",required=True);a.add_argument("--result",required=True)
arg=a.parse_args(argv)
original=json.loads(pathlib.Path(arg.scene_json).read_text(encoding="utf-8"))
expected=[x["id"] for x in original["solved_items"]]
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(pathlib.Path(arg.glb).resolve()))
names={o.name:o for o in bpy.data.objects}
missing=[x for x in expected if x not in names]
record={"ok":not missing and len(expected)==len(set(expected)),"expected":expected,"missing":missing,
        "imported_count":len(names),"object_names":sorted(names),
        "independent_roots":{x:{"type":names[x].type,"children":len(names[x].children),
                                 "parent":names[x].parent.name if names[x].parent else None}
                             for x in expected if x in names}}
out=pathlib.Path(arg.result);out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(record,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
print("A6_REIMPORT_RESULT",json.dumps({"ok":record["ok"],"expected_count":len(expected),"missing":missing,"imported_count":len(names)}),flush=True)
if not record["ok"]:raise SystemExit(1)
