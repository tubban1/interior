"""B2 isolated Blender lighting lab. Run once per space; fully resumable by image existence.

blender -b -t 1 --python tools/lighting_lab.py -- --space 01_l_living
All generated files remain inside output/task17. No dependency on task16.
"""
import sys, json, math, time, pathlib, argparse, traceback
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import bpy
from interior_engine.render.lighting import apply_preset, apply_camera
from interior_engine.materials import pbr

OUT=ROOT/"output"/"task19"
ASSETS=ROOT/"output"/"task17"
CASES=ROOT/"cases"/"spaces"
PRESETS=("morning","daylight","evening","night")
VIEWS=("corner_wide","eye_level","plan")

def log(message):
    stamp=time.strftime("%Y-%m-%d %H:%M:%S")
    with (OUT/"renders_progress.log").open("a",encoding="utf8") as f:
        f.write("[%s] %s\n"%(stamp,message))
    print("B2_LAB",message,flush=True)

def imports(glb):
    if not glb.exists():
        raise FileNotFoundError(str(glb))
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    added=list(set(bpy.data.objects)-before)
    return added

def rehydrate_glb_materials():
    """glTF drops Blender procedural textures. Restore by stable Interior names.

    This is for Blender-internal B2 light testing only; the exported GLB itself
    remains unmodified and needs separate texture baking for external viewers.
    """
    mapping={}
    mats=[m for m in bpy.data.materials if m.name.startswith("Interior/")]
    for mat in mats:
        key=mat.name[len("Interior/"):].split(".")[0]
        mapping[mat.as_pointer()]=key
        mat.name="B2_Imported_GLTF_"+key
    n=0
    for ob in bpy.data.objects:
        if ob.type!="MESH": continue
        for i,m in enumerate(ob.data.materials):
            if m and m.as_pointer() in mapping:
                try:
                    ob.data.materials[i]=pbr.create(mapping[m.as_pointer()])
                    n+=1
                except ValueError:
                    pass
    log("rehydrated %d glTF material slots (not baked into GLB)"%n)

def place(family,form,xyz,label):
    folders=sorted((ASSETS/"items").glob(family+"_"+form+"_*/item.glb"))
    if not folders:
        log("MISSING_GLTF %s/%s"%(family,form))
        return False
    arr=imports(folders[0])
    roots=[o for o in arr if o.parent is None or o.parent not in arr]
    for ob in roots:
        ob.location.x+=xyz[0]
        ob.location.y+=xyz[1]
        ob.location.z+=xyz[2]
        ob.name="LAB_"+label+"_"+ob.name[:45]
    return True

def context_from_space(data,params):
    pts=data["outline_cm"]
    xs=[float(p[0]) for p in pts];ys=[float(p[1]) for p in pts]
    mn=[min(xs),min(ys),0];mx=[max(xs),max(ys),float(params["ceiling"]["height_cm"])]
    windows=[]
    for wall in data["walls"]:
        a,b=wall["start_cm"],wall["end_cm"]
        dx=float(b[0])-float(a[0]);dy=float(b[1])-float(a[1])
        length=math.hypot(dx,dy)
        if length<1:continue
        n=[dy/length,-dx/length,0]
        for opening in wall["openings"]:
            if opening["type"] not in ("window","french_window"):continue
            mid=(float(opening["offset_cm"])+float(opening["width_cm"])*.5)/length
            p=[a[0]+dx*mid,a[1]+dy*mid,float(opening["sill_cm"])+float(opening["height_cm"])*.5]
            windows.append({"center_cm":p,"normal":n,
                            "width_cm":float(opening["width_cm"]),
                            "height_cm":float(opening["height_cm"])})
    compass={"north":0,"east":90,"south":180,"west":270}
    orient=params.get("context",{}).get("orientation","north")
    return {"bounds_cm":[mn,mx],"outline_cm":pts,"cutaway_preview":True,"windows":windows,
            "room_function":params.get("room_function"),
            "orientation_deg":compass.get(str(orient),0),
            "ceiling_height_cm":mx[2],"lamps":[]}

def furniture(key,ctx):
    (minx,miny,_),(maxx,maxy,_)=ctx["bounds_cm"]
    # pct is within world-axis room bounding box. Placement is manually curated,
    # not task16 solver output; L-space footprint is approximated for benchmark only.
    def at(x,y,z=0):
        return ((minx+(maxx-minx)*x)/100,
                (miny+(maxy-miny)*y)/100,z)
    def add(f,fm,x,y,z=0):
        return place(f,fm,at(x,y,z),f+"_"+fm)
    dims=((maxx-minx)/100,(maxy-miny)/100)
    if key=="01_l_living":
        add("sofa","L_corner",.45,.65)
        add("coffee_table","round",.52,.37)
        add("rug","rect",.33,.34)
        add("plant","floor_pot",.83,.70)
        add("lamp","floor_arc",.78,.75)
        add("side_table","round_pedestal",.23,.50)
        lamp=at(.75,.75,1.6);ctx["lamps"].append({"id":"floor_living","position_cm":[v*100 for v in lamp],"kind":"floor"})
    elif key=="02_bay_bedroom":
        add("bed","platform",.27,.30)
        add("cabinet","nightstand",.72,.35)
        add("armchair","lounge",.45,.73)
        add("side_table","round_pedestal",.64,.74)
        add("lamp","table_ceramic",.73,.37,.48)
        lamp=at(.73,.37,1.05);ctx["lamps"].append({"id":"table_bed","position_cm":[v*100 for v in lamp],"kind":"table"})
    elif key=="03_sloped_attic":
        add("desk","simple",.20,.37)
        add("chair","dining_wood",.35,.20)
        add("shelf","bookcase",.24,.72)
        add("sofa","two_seat",.68,.61)
        add("lamp","table_ceramic",.26,.39,.75)
        lamp=at(.26,.39,1.25);ctx["lamps"].append({"id":"table_study","position_cm":[v*100 for v in lamp],"kind":"table"})
    elif key=="04_narrow_dining":
        add("table","rect",.56,.35)
        for x,y in ((.36,.16),(.72,.16),(.36,.71),(.72,.71)):
            add("chair","dining_wood",x,y)
        add("plant","floor_pot",.86,.75)
        add("lamp","pendant_globe",.55,.46,(maxz(ctx)-.4))
        lamp=at(.55,.46,maxz(ctx)-.62)
        ctx["lamps"].append({"id":"pendant_dining","position_cm":[v*100 for v in lamp],"kind":"pendant"})
    # Always exercise glass refraction and actual room reflection.
    add("tableware","glass",.56,.42,.75 if key=="04_narrow_dining" else .50)
    add("mirror","round_wall",.12,.84,1.1)
    ctx["focal_cm"]=[(minx+maxx)/2,(miny+maxy)/2,115]
    log("furniture setup %s bbox=%s"%(key,str(dims)))

def maxz(ctx):
    return ctx["bounds_cm"][1][2] / 100.

def set_camera_visibility(view,data):
    roof=bpy.data.objects.get("ceiling_main")
    if roof:
        roof.hide_render=True
    for ob in bpy.data.objects:
        if ob.name.startswith("ceiling_beam_"):ob.hide_render=(view=="plan")
        if ob.name.startswith("wall_") or ob.name.startswith("feature_"):
            ob.hide_render=(view=="plan")
    if view=="plan":return
    camera=bpy.context.scene.camera
    # Deterministically remove only faces between exterior photo camera and
    # furniture. Far walls remain so spatial form and openings are visible.
    for wall in data["walls"]:
        a,b=wall["start_cm"],wall["end_cm"]
        dx=float(b[0])-float(a[0]);dy=float(b[1])-float(a[1])
        length=math.hypot(dx,dy)
        if length<.1:continue
        mx=(float(a[0])+float(b[0]))/200
        my=(float(a[1])+float(b[1]))/200
        nx,ny=dy/length,-dx/length
        facing=(camera.location.x-mx)*nx+(camera.location.y-my)*ny
        ob=bpy.data.objects.get(wall["id"])
        if ob and facing>.12:
            ob.hide_render=True

def main():
    arg=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    parser=argparse.ArgumentParser()
    parser.add_argument("--space",required=True)
    parser.add_argument("--no-raytrace",action="store_true")
    parser.add_argument("--presets",default="morning,daylight,evening,night")
    parser.add_argument("--views",default="corner_wide,eye_level,plan")
    parser.add_argument("--force",action="store_true")
    opts=parser.parse_args(arg)
    key=opts.space
    space_path=ASSETS/"spaces"/key
    data=json.loads((space_path/"space.json").read_text(encoding="utf8"))
    params=json.loads((CASES/(key+".json")).read_text(encoding="utf8"))
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    imports(space_path/"space.glb")
    ctx=context_from_space(data,params)
    ctx["photo_windows"]=True
    furniture(key,ctx)
    # Preserve the cutaway sloping roof outline as a real, visible architectural cue.
    if key=="03_sloped_attic":
        try:
            from tools.space_cli import roof_cutaway
            roof_cutaway(params)
        except Exception as err: log("ATTIC_CUTAWAY_FAILED "+repr(err))
    rehydrate_glb_materials()
    sc=bpy.context.scene
    sc.render.resolution_x=640
    sc.render.resolution_y=360
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format="PNG"
    sc.render.film_transparent=False
    results=[]
    for preset in [p for p in opts.presets.split(",") if p in PRESETS]:
        info=apply_preset(preset,ctx)
        if opts.no_raytrace and hasattr(sc.eevee,"use_raytracing"):
            sc.eevee.use_raytracing=False
            info["settings"]["raytracing"]=False
        for view in [v for v in opts.views.split(",") if v in VIEWS]:
            folder=OUT/"renders"/key
            folder.mkdir(parents=True,exist_ok=True)
            dest=folder/(preset+"_"+view+".png")
            # Existence AND image size are the restart/timeout recovery invariant.
            if not opts.force and dest.exists() and dest.stat().st_size>2000:
                log("SKIP_EXISTING "+str(dest.relative_to(OUT)))
                continue
            apply_camera(view,ctx)
            set_camera_visibility(view,data)
            sc.render.filepath=str(dest)
            log("BEGIN %s %s %s"%(key,preset,view))
            t0=time.perf_counter()
            try:
                bpy.ops.render.render(write_still=True)
                elapsed=time.perf_counter()-t0
                size=dest.stat().st_size if dest.exists() else 0
                record={"space":key,"preset":preset,"view":view,"seconds":round(elapsed,3),
                        "bytes":size,"path":str(dest.relative_to(OUT)).replace("\\","/"),
                        "settings":info["settings"]}
                with (OUT/"render_times.jsonl").open("a",encoding="utf8") as f:
                    f.write(json.dumps(record,sort_keys=True)+"\n")
                if size<=2000:raise RuntimeError("no valid image written")
                log("OK %s %s %s %.3fs %dB"%(key,preset,view,elapsed,size))
                results.append(record)
            except Exception as e:
                log("FAILED %s %s %s %s"%(key,preset,view,repr(e)))
                traceback.print_exc()
                raise
    (OUT/("lab_"+key+".json")).write_text(json.dumps(
        {"space":key,"rendered_this_pass":len(results),"raytrace_requested":not opts.no_raytrace,
         "windows":ctx["windows"],"lamps":ctx["lamps"],"rendered":results},
         ensure_ascii=False,sort_keys=True,indent=2),encoding="utf8")
    log("SPACE_DONE "+key)

if __name__=="__main__":
    main()
