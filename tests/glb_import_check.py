"""Real Blender importer verification for task01 independent GLBs."""
import bpy,pathlib,json
BASE=pathlib.Path(__file__).resolve().parents[1]
out=BASE/"output"/"task01"
forms=[("table","round"),("table","rect"),("table","drop_leaf"),("chair","dining_wood"),("chair","upholstered"),("sofa","two_seat"),("sofa","three_seat"),("sofa","L_corner")]
result=[]
for f,form in forms:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    files=list((out/"determinism"/"run_01").glob(f+"_"+form+"_*/item.glb"))
    row={"family":f,"form":form}
    try:
        if len(files)!=1:raise RuntimeError("not exactly one glb")
        bpy.ops.import_scene.gltf(filepath=str(files[0]))
        objects=[o.name for o in bpy.data.objects]
        row.update({"status":"PASS" if any(o.name==f+"_"+form for o in bpy.data.objects) and any(o.type=="MESH" for o in bpy.data.objects) else "FAIL","object_count":len(objects),"objects":objects})
    except Exception as e:row.update({"status":"FAIL","error":str(e)})
    result.append(row)
    print("IMPORT",f,form,row["status"])
(out/"glb_import.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
