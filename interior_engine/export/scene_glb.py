"""Scene export: independent catalog roots remain named after scene item IDs."""
import json,pathlib
import bpy
from interior_engine.validate.scene_checks import extents

def export_scene(folder,scene,space,sol,validation,model_roots):
    folder=pathlib.Path(folder);folder.mkdir(parents=True,exist_ok=True)
    doc={"version":"1.0","id":scene["id"],"space_id":space["id"],"space_ref":scene["space"],
         "intent":scene["intent"],"solved_items":sol["items"],"validation":validation,
         "space_summary":{"outline_cm":space["outline_cm"],"walls":space["walls"],"zones":space["zones"],
                          "floor_area_m2":space["floor_area_m2"]},"movements":sol.get("movements",[])}
    (folder/"scene.json").write_text(json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8")
    dims=[{"id":a["id"],"family":a["family"],"form":a["form"],"dimensions_cm":a["bbox_cm"]["size"],
           "bounds_world_cm":extents(a)} for a in sol["items"]]
    (folder/"dimensions.json").write_text(json.dumps(dims,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8")
    if not validation["ok"]:return False
    bpy.ops.object.select_all(action="DESELECT")
    for ob in sorted(bpy.data.objects,key=lambda x:x.name):
        if ob.type in ("MESH","EMPTY"):
            ob.select_set(True)
    if bpy.context.selected_objects:
        bpy.context.view_layer.objects.active=sorted(bpy.context.selected_objects,key=lambda x:x.name)[0]
    bpy.ops.export_scene.gltf(filepath=str(folder/"scene.glb"),export_format="GLB",
        use_selection=True,export_extras=True,export_apply=True,
        export_texcoords=False,export_materials="EXPORT",export_cameras=False,export_lights=False)
    bpy.ops.object.select_all(action="DESELECT")
    return True
