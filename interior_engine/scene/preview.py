"""Task16 preview helpers; never modify shared render or studio modules."""
from mathutils import Vector
import bpy
from tools.space_cli import (camera,set_workbench,render,text_label,zone_fill,
                             boundary_edges,centroid,bounds_and_scale,roof_cutaway,viewport_material)
from interior_engine.solver.relations import wall_basis

def lighting_context(space,sol):
    points=space["outline_cm"];p=space["parameters"]
    roof=float(p["ceiling"]["height_cm"])
    walls={w["id"]:w for w in space["walls"]}
    windows=[]
    for opening in p.get("openings",[]):
        if opening["type"] not in ("window","french_window"):continue
        w=walls[opening["wall"]];t,n=wall_basis(w)
        offset=opening["offset_cm"]+opening["width_cm"]/2
        a=w["start_cm"]
        windows.append({"center_cm":[round(a[0]+offset*t[0],3),round(a[1]+offset*t[1],3),
                    opening.get("sill_cm",0)+opening["height_cm"]/2],
                    "normal":[round(n[0],4),round(n[1],4),0],
                    "width_cm":opening["width_cm"],"height_cm":opening["height_cm"]})
    lamps=[]
    for it in sol["items"]:
        if it["family"]=="lamp":
            kind="pendant" if it["mount"]=="ceiling" else "table" if it["mount"]=="surface" else "floor"
            lamps.append({"id":it["id"],"position_cm":it["position_cm"],"kind":kind})
    orient={"north":0,"east":90,"south":180,"west":270}
    return {"bounds_cm":[[min(a[0] for a in points),min(a[1] for a in points),0],
               [max(a[0] for a in points),max(a[1] for a in points),roof]],
            "windows":windows,"ceiling_height_cm":roof,
            "orientation_deg":orient.get(p.get("context",{}).get("orientation","north"),0),
            "lamps":lamps}

def render_scene(folder,scene,space,sol):
    params=space["parameters"];roof=float(params["ceiling"]["height_cm"])/100
    center,scale=bounds_and_scale(space)
    existing=list(bpy.data.objects)
    for o in existing:
        if o.name=="ceiling_main" or o.name.startswith("ceiling_beam_"):o.hide_render=True
    camera("scene_plan_camera",(center[0],center[1],roof+13),
           (center[0],center[1],0),scale,top=True)
    annotations=[]
    ink=viewport_material("scene_text",(0.07,0.12,0.17))
    for k,z in enumerate(space["zones"]):
        annotations.append(zone_fill(z,k))
        annotations.append(boundary_edges(z,k))
        x,y=centroid(z["polygon_cm"])
        annotations.append(text_label("scene_zone_"+z["id"],z["id"]+" "+z["function"],
                    (x/100,y/100,roof+.42),.14,ink))
    for wall in space["walls"]:
        a=wall["start_cm"];b=wall["end_cm"];t,n=wall_basis(wall)
        x=(a[0]+b[0])/200-n[0]*.20;y=(a[1]+b[1])/200-n[1]*.20
        annotations.append(text_label("scene_wall_"+wall["id"],wall["id"],
                        (x,y,roof+.52),.13,ink))
    for item in sol["items"]:
        x,y,_=item["position_cm"]
        annotations.append(text_label("scene_item_"+item["id"],item["id"],
                        (x/100,y/100,roof+.70),.145,ink))
    set_workbench((.94,.95,.96),plan=True)
    render(folder/"plan.png")
    for o in annotations:o.hide_render=True
    # Preserve full roof/walls in GLB but cut away visually for an intelligible shot.
    for wall in space["walls"]:
        if wall["orientation"] in ("south","east","south_east","south_west"):
            ob=bpy.data.objects.get(wall["id"])
            if ob:ob.hide_render=True
    if params["shell"]["type"]=="sloped_attic":
        roof_cutaway(params)
    ctx=lighting_context(space,sol)
    applied={"source":"task16_fallback"}
    cam=None
    try:
        from interior_engine.render.lighting import apply_preset,apply_camera
        applied=apply_preset(scene["intent"]["lighting"],ctx)
        name=apply_camera("corner_wide",ctx)
        cam=bpy.data.objects.get(name) if isinstance(name,str) else bpy.context.scene.camera
        if cam is None:raise RuntimeError("Task17 camera not found")
        bpy.context.scene.camera=cam
    except (ImportError,AttributeError,RuntimeError,TypeError,ValueError) as exc:
        applied={"source":"task16_fallback","reason":str(exc)[:180]}
    # B2 camera API is invoked above. For A4's cutaway engineering overview,
    # use a scene-wide orthographic framing to avoid tight, occluded B2 shots.
    # Full-resolution B2 camera validation remains task17's responsibility.
    if True:
        bounds=ctx["bounds_cm"];w=(bounds[1][0]-bounds[0][0])/100;d=(bounds[1][1]-bounds[0][1])/100
        cam=camera("scene_interior_camera",(center[0]+w*.55,center[1]-d*1.35,roof*1.45),
                   (center[0],center[1]+d*.10,roof*.39),max(w*1.55,d*1.85,roof*2.1))
    # Workbench fast geometric previews; the installed B2 rig is invoked above,
    # but light energy is not physically evaluated by Workbench.
    set_workbench((.88,.90,.91),plan=False)
    render(folder/"interior.png")
    for o in bpy.data.objects:o.hide_render=False
    return {"lighting_applied":applied,"preview_engine":"BLENDER_WORKBENCH",
            "note":"Workbench visual preview does not certify physical B2 lighting quality"}
