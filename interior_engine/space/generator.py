"""A3 parametric room shell and stable zone decomposition. Public measurements: cm; Blender: m."""
import math
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from interior_engine.materials import pbr

CM=.01

from interior_engine.space.layout import area2, outline, signed_area, wall_dir, roof_height, zones_for, validate, derive

def mesh_object(name,verts,faces,material):
    m=bpy.data.meshes.new(name+"_mesh")
    m.from_pydata([(v[0]*CM,v[1]*CM,v[2]*CM) for v in verts],[],faces);m.update()
    ob=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(ob)
    if material:m.materials.append(material)
    return ob

def prism_append(verts,faces,start,end,z0,z1,width=8):
    dx=end[0]-start[0];dy=end[1]-start[1];ln=math.hypot(dx,dy)
    if ln<1e-5 or z1-z0<1e-4:return
    # thickness on right of CCW edge -> exterior
    px=dy/ln*width;py=-dx/ln*width
    pts=[(start[0],start[1],z0),(end[0],end[1],z0),(end[0],end[1],z1),(start[0],start[1],z1),
         (start[0]+px,start[1]+py,z0),(end[0]+px,end[1]+py,z0),
         (end[0]+px,end[1]+py,z1),(start[0]+px,start[1]+py,z1)]
    base=len(verts);verts.extend(pts)
    for f in ((0,1,2,3),(5,4,7,6),(4,0,3,7),(1,5,6,2),(4,5,1,0),(3,2,6,7)):
        faces.append(tuple(base+i for i in f))

def wedge_append(verts,faces,start,end,z0,top_start,top_end,width=8):
    """Closed wall prism with roof-following top; allows different heights at each endpoint."""
    dx=end[0]-start[0];dy=end[1]-start[1];ln=math.hypot(dx,dy)
    if ln<1e-5 or min(top_start,top_end)<=z0:return
    px=dy/ln*width;py=-dx/ln*width
    pts=[(start[0],start[1],z0),(end[0],end[1],z0),
         (end[0],end[1],top_end),(start[0],start[1],top_start),
         (start[0]+px,start[1]+py,z0),(end[0]+px,end[1]+py,z0),
         (end[0]+px,end[1]+py,top_end),(start[0]+px,start[1]+py,top_start)]
    base=len(verts);verts.extend(pts)
    for f in ((0,1,2,3),(5,4,7,6),(4,0,3,7),(1,5,6,2),(4,5,1,0),(3,2,6,7)):
        faces.append(tuple(base+i for i in f))

def create_wall(w,params,mat):
    a=w["start_cm"];b=w["end_cm"];length=w["length_cm"]
    cuts={0,length}
    for o in w["openings"]:cuts.update((max(0,min(length,float(o["offset_cm"]))),max(0,min(length,float(o["offset_cm"])+float(o["width_cm"])))))
    cuts=sorted(cuts)
    vertices=[];faces=[]
    for left,right in zip(cuts,cuts[1:]):
        if right-left<.01:continue
        def at(dist):
            u=dist/length;return [a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u]
        p=at(left);q=at(right); mid=(left+right)/2
        opening=next((o for o in w["openings"] if float(o["offset_cm"])+.001<=mid<=float(o["offset_cm"])+float(o["width_cm"])-.001),None)
        # Precisely follow the sloped roof at BOTH endpoints: min() created gable gaps.
        high_start=roof_height(params,*p);high_end=roof_height(params,*q)
        if opening:
            sill=float(opening["sill_cm"]);top=sill+float(opening["height_cm"])
            if sill>0:prism_append(vertices,faces,p,q,0,sill)
            wedge_append(vertices,faces,p,q,top,high_start,high_end)
        else:wedge_append(vertices,faces,p,q,0,high_start,high_end)
    return mesh_object(w["id"],vertices,faces,mat)

def polygon_slab(name,poly,mat,height=None,thick=5,params=None):
    # Triangulate concave outlines using Blender's native deterministic tessellator.
    if height is None: height=lambda x,y:0
    n=len(poly);verts=[]
    for x,y in poly: verts.append((x,y,height(x,y)-thick))
    for x,y in poly: verts.append((x,y,height(x,y)))
    tris=tessellate_polygon([[Vector((x,y,0)) for x,y in poly]])
    index={(float(x),float(y)):i for i,(x,y) in enumerate(poly)}
    faces=[]
    for tri in tris:
        ids=[int(v) if isinstance(v,int) else index[(float(v.x),float(v.y))] for v in tri]
        faces.append(tuple(i+n for i in ids))
        faces.append(tuple(reversed(ids)))
    for i in range(n):
        j=(i+1)%n;faces.append((i,j,j+n,i+n))
    return mesh_object(name,verts,faces,mat)

def add_feature(f,w,mat):
    length=w["length_cm"];off=float(f.get("offset_cm",0)); wid=float(f.get("width_cm",30))
    a=w["start_cm"];b=w["end_cm"];tx=(b[0]-a[0])/length;ty=(b[1]-a[1])/length
    # interior is left of edge
    nx=-ty;ny=tx;dep=float(f.get("depth_cm",30))
    p=[a[0]+tx*off,a[1]+ty*off];q=[p[0]+tx*wid,p[1]+ty*wid]
    height=float(f.get("height_cm",100))
    vs=[];fs=[]
    # A fixture is one named object.
    prism_append(vs,fs,[p[0]+nx*dep,p[1]+ny*dep],[q[0]+nx*dep,q[1]+ny*dep],0,height,dep)
    return mesh_object("feature_"+f["type"]+"_"+f.get("wall","none")+"_"+str(off).replace(".","_"),vs,fs,mat)

def make_glass(o,w,material,n):
    a=w["start_cm"];b=w["end_cm"];length=w["length_cm"];off=float(o["offset_cm"]);wid=float(o["width_cm"])
    t0=off/length;t1=(off+wid)/length
    p=[a[i]+(b[i]-a[i])*t0 for i in range(2)];q=[a[i]+(b[i]-a[i])*t1 for i in range(2)]
    z0=float(o.get("sill_cm",0));z1=z0+float(o["height_cm"])
    m=mesh_object("opening_%02d_glass"%n,[(p[0],p[1],z0),(q[0],q[1],z0),
                (q[0],q[1],z1),(p[0],p[1],z1)],[(0,1,2,3)],material)
    return m

def generate(space_params):
    """Generate Blender objects for a room and return stable structured A4 metadata."""
    data=derive(space_params)
    if not data["validation"]["ok"]:return data
    for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
    surfaces=space_params.get("surfaces",{})
    # Use only the existing shared pbr material library (never mutate it).
    def surf(key,default):
        palette={"oak":"oak","walnut":"walnut","plaster":"wall_paint","paint":"wall_paint",
                 "concrete":"travertine","tile":"travertine","linen":"linen"}
        return pbr.create(palette.get(surfaces.get(key,{}).get("material"),default))
    wall_mat=surf("wall","wall_paint");floor_mat=surf("floor","oak");ceil_mat=surf("ceiling","wall_paint")
    poly=data["outline_cm"]
    polygon_slab("floor_main",poly,floor_mat,thick=5)
    ceiling=polygon_slab("ceiling_main",poly,ceil_mat,height=lambda x,y:roof_height(space_params,x,y),thick=6)
    if space_params["ceiling"]["type"]=="beam":
        sh=space_params["shell"];cw=float(sh["width"]);height=float(space_params["ceiling"]["height_cm"])
        drop=float(space_params["ceiling"].get("beam_drop_cm",14));vs=[];fs=[]
        prism_append(vs,fs,[-cw/2,0],[cw/2,0],height-drop,height,18)
        mesh_object("ceiling_beam_01",vs,fs,pbr.create("oak"))
    for w in data["walls"]:create_wall(w,space_params,wall_mat)
    wl={w["id"]:w for w in data["walls"]}
    for i,o in enumerate(space_params.get("openings",[])):
        if o["type"] in ("window","french_window"):make_glass(o,wl[o["wall"]],pbr.create("glass"),i)
    for f in space_params.get("features",[]):
        add_feature(f,wl[f["wall"]],pbr.create("wall_paint"))
    # Expose safe A4 anchor hints without hardcoding model coordinates.
    data["anchors"]={"walls":[w["id"] for w in data["walls"]],
                     "zones":[z["id"] for z in data["zones"]],
                     "height_at_cm":"roof_height(params,x_cm,y_cm)",
                     "units":"centimetres"}
    return data
