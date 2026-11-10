"""Interior A3 space CLI: blender -b -t 1 --python tools/space_cli.py -- --input cases/spaces/01_l_living.json
Default output/spaces/<id>, override with --dest; full shell in GLB, preview helpers excluded.
"""
import sys,math,json,argparse,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from interior_engine.space.generator import generate,roof_height,mesh_object
from interior_engine.materials import pbr

DEST=ROOT/"output"/"spaces"
RES_X,RES_Y=1152,768

def viewport_material(name,color):
    m=bpy.data.materials.get("A3Preview/"+name)
    if m is None:m=bpy.data.materials.new("A3Preview/"+name)
    m.diffuse_color=tuple(color)+(1.0,)
    return m

def camera(name,position,target,scale,top=False):
    c=bpy.data.cameras.new(name)
    ob=bpy.data.objects.new(name,c)
    bpy.context.collection.objects.link(ob)
    ob.location=position
    if top:ob.rotation_euler=(0,0,0)  # top down, geographic +Y is image up
    else:ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
    c.type="ORTHO";c.ortho_scale=scale
    bpy.context.scene.camera=ob
    return ob

def text_label(name,txt,xyz,size,mat):
    curve=bpy.data.curves.new(name,"FONT")
    curve.body=txt;curve.align_x="CENTER";curve.align_y="CENTER"
    curve.size=size;curve.extrude=0.0003
    ob=bpy.data.objects.new(name,curve)
    bpy.context.collection.objects.link(ob)
    ob.location=xyz
    curve.materials.append(mat)
    return ob

def set_workbench(background,plan=False):
    s=bpy.context.scene
    s.render.engine="BLENDER_WORKBENCH"
    s.render.resolution_x=RES_X;s.render.resolution_y=RES_Y
    s.render.resolution_percentage=100
    s.render.image_settings.file_format="PNG"
    s.render.film_transparent=False
    sh=s.display.shading
    sh.light="STUDIO";sh.color_type="MATERIAL"
    # Studio rig supplies the key and ambient fill in Workbench (actual Area lights are ignored).
    sh.background_type="VIEWPORT"
    sh.background_color=background
    sh.show_shadows=False
    sh.show_cavity=not plan
    if not plan:sh.cavity_type="WORLD"
    try:
        if any(l.name=="paint.sl" for l in bpy.context.preferences.studio_lights):
            sh.studio_light="paint.sl"
    except Exception:pass
    s.view_settings.view_transform="Standard"
    s.view_settings.look="Medium High Contrast" if not plan else "Medium High Contrast"
    s.view_settings.exposure=0
    s.view_settings.gamma=1

def render(path):
    bpy.context.scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)

def zone_fill(z,idx):
    palette=[("sage",(0.70,0.83,0.70)),("sand",(0.92,0.76,0.60)),
             ("blue",(0.67,0.83,0.89)),("clay",(0.91,0.70,0.68)),
             ("lavender",(0.82,0.75,0.87))]
    label,color=palette[idx%len(palette)]
    points=z["polygon_cm"]
    v=[Vector((float(x),float(y),0)) for x,y in points]
    triangles=tessellate_polygon([v])
    faces=[]
    for tri in triangles:
        faces.append(tuple(int(i) if isinstance(i,int) else v.index(i) for i in tri))
    verts=[(p.x,p.y,2.5) for p in v]
    return mesh_object("preview_zone_"+z["id"],verts,faces,viewport_material(label,color))

def boundary_edges(z,idx):
    pts=z["polygon_cm"]
    vertices=[];faces=[]
    for a,b in zip(pts,pts[1:]+pts[:1]):
        dx=b[0]-a[0];dy=b[1]-a[1]
        dist=math.hypot(dx,dy)
        if dist<0.001:continue
        nx=-dy/dist*2;ny=dx/dist*2
        first=len(vertices)
        vertices.extend([(a[0]+nx,a[1]+ny,3.3),(b[0]+nx,b[1]+ny,3.3),
                         (b[0]-nx,b[1]-ny,3.3),(a[0]-nx,a[1]-ny,3.3)])
        faces.append((first,first+1,first+2,first+3))
    return mesh_object("preview_boundary_"+z["id"],vertices,faces,
                       viewport_material("zone_outline",(0.21,0.28,0.29)))

def centroid(poly):
    twice=0;cx=0;cy=0
    for a,b in zip(poly,poly[1:]+poly[:1]):
        q=a[0]*b[1]-b[0]*a[1]
        twice+=q;cx+=(a[0]+b[0])*q;cy+=(a[1]+b[1])*q
    if abs(twice)<1e-6:
        return (sum(p[0] for p in poly)/len(poly),sum(p[1] for p in poly)/len(poly))
    return (cx/(3*twice),cy/(3*twice))

def bounds_and_scale(data):
    coords=data["outline_cm"]
    minx=min(p[0] for p in coords);maxx=max(p[0] for p in coords)
    miny=min(p[1] for p in coords);maxy=max(p[1] for p in coords)
    center=((minx+maxx)/200,(miny+maxy)/200)
    width=(maxx-minx)/100;height=(maxy-miny)/100
    # Ortho scale is horizontal camera width with 1152x768 render:
    # reserve ~25% breathing room for external wall IDs and both zone labels.
    fit=max(width*1.36,height*(RES_X/RES_Y)*1.36,5.3)
    return center,fit

def roof_cutaway(params):
    """Preview-only rear half of a real planar sloped roof. The full roof remains in the GLB."""
    s=params["shell"]
    half_w=float(s["width"])/2;half_d=float(s["depth"])/2
    y0=half_d-min(160,float(s["depth"])*.55)
    y1=half_d-6
    points=[(-half_w,y0),(half_w,y0),(half_w,y1),(-half_w,y1)]
    bottom=[(x,y,roof_height(params,x,y)-8) for x,y in points]
    top=[(x,y,roof_height(params,x,y)) for x,y in points]
    all_v=bottom+top
    fs=[(4,5,6,7),(3,2,1,0)]
    for i in range(4):
        j=(i+1)%4;fs.append((i,j,j+4,i+4))
    obj=mesh_object("preview_sloped_roof_section",all_v,fs,pbr.create("wall_paint"))
    # Ridge/eave profile from left high side to right low side, with a thin timber fascia.
    front=[(-half_w,y0),(half_w,y0)]
    strip_verts=[];strip_faces=[]
    for a,b in [(front[0],front[1])]:
        height_a=roof_height(params,*a);height_b=roof_height(params,*b)
        strip_verts.extend([(a[0],a[1],height_a-9),(b[0],b[1],height_b-9),
                            (b[0],b[1],height_b-3),(a[0],a[1],height_a-3)])
        strip_faces.append((0,1,2,3))
    mesh_object("preview_sloped_roof_fascia",strip_verts,strip_faces,pbr.create("oak"))
    return obj

def make_previews(data,folder):
    params=data["parameters"];shell=params["shell"]
    width=float(shell["width"])/100;depth=float(shell["depth"])/100
    roof=float(params["ceiling"]["height_cm"])/100
    original_roof=bpy.data.objects.get("ceiling_main")
    if original_roof:original_roof.hide_render=True
    # Overhead roof beams are architectural 3D objects, but should not obscure zone labels.
    plan_hidden=[ob for ob in bpy.data.objects if ob.name.startswith('ceiling_beam_')]
    for ob in plan_hidden:ob.hide_render=True
    plan_only=[]
    center,scale=bounds_and_scale(data)
    # Camera straight down; centering by entire nonrectangular outer contour avoids crop.
    top_cam=camera("preview_camera_plan",
                  (center[0],center[1],roof+13),
                  (center[0],center[1],0),scale,top=True)
    ink=viewport_material("ink",(0.095,0.14,0.15))
    for idx,z in enumerate(data["zones"]):
        plan_only.append(zone_fill(z,idx))
        plan_only.append(boundary_edges(z,idx))
        x,y=centroid(z["polygon_cm"]);x/=100;y/=100
        plan_only.append(text_label("preview_label_"+z["id"],z["id"],(x,y+.125,roof+.36),.17,ink))
        plan_only.append(text_label("preview_function_"+z["id"],z["function"],(x,y-.125,roof+.36),.15,ink))
    for wa in data["walls"]:
        a=wa["start_cm"];b=wa["end_cm"]
        x=(a[0]+b[0])/200;y=(a[1]+b[1])/200
        dx=b[0]-a[0];dy=b[1]-a[1]
        ln=math.hypot(dx,dy)
        if ln>0:
            x+=.18*dy/ln;y-=.18*dx/ln
        plan_only.append(text_label("preview_wall_label_"+wa["id"],
                                    wa["id"],(x,y,roof+.4),.14,ink))
    set_workbench((.94,.95,.96),plan=True)
    render(folder/"plan.png")
    for ob in plan_hidden:ob.hide_render=False
    for ob in plan_only:ob.hide_render=True
    top_cam.hide_render=True
    # Cutaway interior: keep the real exported roof but temporarily hide for camera;
    # show only the rear roof segment for attic, exposing clearly the eastward slope.
    if shell["type"]=="sloped_attic":
        roof_cutaway(params)
    for wall in data["walls"]:
        if wall["orientation"] in ("south","east","south_east","south_west"):
            ob=bpy.data.objects.get(wall["id"])
            if ob:ob.hide_render=True
    # Aiming at the room centre from outside the cut edge avoids obstructed shots.
    icam=camera("preview_camera_interior",
                (center[0]+width*.55,center[1]-depth*1.45,roof*1.55),
                (center[0],center[1]+depth*.05,roof*.43),
                max(width*1.6,depth*1.8,roof*2.05))
    set_workbench((.88,.90,.91),plan=False)
    render(folder/"interior.png")
    for ob in bpy.data.objects:ob.hide_render=False

def main():
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    pa=argparse.ArgumentParser()
    pa.add_argument("--input",required=True,help="Relative to the repo or absolute JSON path")
    pa.add_argument("--dest",help="Root output folder; defaults to output/spaces")
    opts=pa.parse_args(args)
    source=pathlib.Path(opts.input)
    if not source.is_absolute():source=ROOT/source
    params=json.loads(source.read_text(encoding="utf-8-sig"))
    sid=params.get("id","")
    if not isinstance(sid,str) or not sid or any(c not in
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in sid):
        raise ValueError("unsafe space id")
    target=pathlib.Path(opts.dest).resolve() if opts.dest else DEST
    folder=target/sid;folder.mkdir(parents=True,exist_ok=True)
    data=generate(params)
    (folder/"space.json").write_text(json.dumps(data,sort_keys=True,
        ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if not data["validation"]["ok"]:
        print("SPACE_VALIDATION_ERROR",json.dumps(data["validation"],sort_keys=True))
        raise SystemExit(2)
    # Save the actual complete space before creating plan/roof preview helpers.
    bpy.ops.object.select_all(action="DESELECT")
    for ob in bpy.data.objects:
        if ob.type=="MESH":ob.select_set(True)
    if bpy.context.selected_objects:
        bpy.context.view_layer.objects.active=bpy.context.selected_objects[0]
    bpy.ops.export_scene.gltf(filepath=str(folder/"space.glb"),export_format="GLB",
        use_selection=True,export_extras=True,export_apply=True,export_texcoords=False)
    bpy.ops.object.select_all(action="DESELECT")
    make_previews(data,folder)
    print("INTERIOR_SPACE_RESULT",json.dumps({"id":sid,"output":str(folder),
        "walls":len(data["walls"]),"zones":len(data["zones"]),
        "floor_area_m2":data["floor_area_m2"]},sort_keys=True))

if __name__=="__main__":main()
