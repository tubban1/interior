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
            "windows":windows,"outline_cm":points,"ceiling_height_cm":roof,
            "orientation_deg":orient.get(p.get("context",{}).get("orientation","north"),0),
            "room_function":p.get("room_function"),
            "lamps":lamps}

def _render_workbench_scene(folder,scene,space,sol):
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

def render_scene(folder,scene,space,sol,quality="preview",preset=None,views=None):
    """Render the original Workbench contract, optionally replacing interior with B2 EEVEE.

    scene.glb, scene.json and dimensions.json have already been exported, so
    photographic helpers can never change the semantic scene artifacts.
    """
    if quality=="preview":
        return _render_workbench_scene(folder,scene,space,sol)
    if quality!="eevee":
        raise ValueError("quality must be preview or eevee")
    import time
    # Reuse unchanged plan/annotation logic and restore all hide_render states.
    _render_workbench_scene(folder,scene,space,sol)
    from interior_engine.render.lighting import apply_preset,apply_camera
    ctx=lighting_context(space,sol)
    ctx["photo_windows"]=True
    ctx["cutaway_preview"]=True
    ctx["outline_cm"]=space["outline_cm"]
    important=next((it for it in sol["items"] if it["family"]=="bed"),None)
    if important is None:
        important=next((it for it in sol["items"] if it["family"]=="table"),None)
    if important is None:
        important=next((it for it in sol["items"] if it["family"]=="sofa"),None)
    if important:
        ctx["focal_cm"]=important["position_cm"]
    chosen=preset or scene["intent"].get("lighting","daylight")
    settings=apply_preset(chosen,ctx)
    sc=bpy.context.scene
    sc.render.resolution_x=640
    sc.render.resolution_y=360
    sc.render.resolution_percentage=100
    eevee=getattr(sc,"eevee",None)
    if eevee and hasattr(eevee,"taa_render_samples"):
        eevee.taa_render_samples=48
    viewlist=views or ("plan","interior")
    rendered={}
    for view in viewlist:
        if view=="plan":
            continue  # Workbench plan already created and remains stable.
        camview="corner_wide" if view=="interior" else "eye_level"
        name=apply_camera(camview,ctx)
        cam=bpy.data.objects.get(name)
        if cam is None:raise RuntimeError("Missing photo camera "+name)
        bpy.context.scene.camera=cam
        if view=="interior" and any(it["family"]=="banquette" for it in sol["items"]):
            # Photograph the upholstered FRONT instead of its plain back.
            lo,hi=ctx["bounds_cm"]
            cam.location=((lo[0]-(hi[0]-lo[0])*.38)*.01,
                          (hi[1]+(hi[1]-lo[1])*.53)*.01,1.7)
            f=ctx.get("focal_cm",[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,100])
            cam.rotation_euler=(Vector((f[0]*.01,f[1]*.01,1.1))-cam.location).to_track_quat("-Z","Y").to_euler()
            cam.data.lens=30
        # Hide plan labels and only the walls between the camera and room.
        for obj in bpy.data.objects:
            if obj.name.startswith(("scene_zone_","scene_wall_","scene_item_",
                                    "preview_zone_","preview_boundary_")):
                obj.hide_render=True
            if obj.name=="ceiling_main" or obj.name.startswith("ceiling_beam_"):
                obj.hide_render=True
            if obj.name.startswith("wall_"):
                obj.hide_render=False
        for wall in space["walls"]:
            a,b=wall["start_cm"],wall["end_cm"]
            tx=(b[0]-a[0])/wall["length_cm"]
            ty=(b[1]-a[1])/wall["length_cm"]
            # Wall normal returned by wall_basis is inward; reverse for outward.
            n=(ty,-tx)
            mid=((a[0]+b[0])/200,(a[1]+b[1])/200)
            outward=(cam.location.x-mid[0])*n[0]+(cam.location.y-mid[1])*n[1]
            ob=bpy.data.objects.get(wall["id"])
            if ob and outward>0.12:ob.hide_render=True
        outname="interior.png" if view=="interior" else "eye_level.png"
        sc.render.filepath=str(folder/outname)
        started=time.perf_counter()
        bpy.ops.render.render(write_still=True)
        rendered[view]={"seconds":round(time.perf_counter()-started,3),
                        "camera":name,
                        "file":outname}
    for obj in bpy.data.objects:
        obj.hide_render=False
    return {"lighting_applied":settings,"preview_engine":"BLENDER_EEVEE",
            "quality":"eevee","preset":chosen,"renders":rendered,
            "note":"EEVEE photo preview; original scene export unchanged"}

