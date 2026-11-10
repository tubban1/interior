"""A3 parametric room shell and stable zone decomposition. Public measurements: cm; Blender: m."""
import math
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from interior_engine.materials import pbr

CM=.01

def area2(poly):
    return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1])))/2

def outline(shell):
    w=float(shell["width"]); d=float(shell["depth"])
    x=w/2; y=d/2
    t=shell["type"]
    if t in ("rect","sloped_attic"):
        return [[-x,-y],[x,-y],[x,y],[-x,y]]
    if t=="L":
        aw=float(shell.get("arm_width",200)); ad=float(shell.get("arm_depth",180))
        if not 0<aw<w or ad<=0: raise ValueError("L arm_width must be less than main width; arm_depth positive")
        if shell.get("corner","right")=="left":
            return [[-x,-y],[x,-y],[x,y],[-x+aw,y],[-x+aw,y+ad],[-x,y+ad]]
        return [[-x,-y],[x,-y],[x,y+ad],[x-aw,y+ad],[x-aw,y],[-x,y]]
    if t=="bay":
        bw=float(shell.get("bay_width",200)); bd=float(shell.get("bay_depth",60))
        if bw>=w or bw<=0 or bd<=0: raise ValueError("Bay width must be positive and less than room width")
        # Three planar glazing faces: left angled, center, right angled.
        if shell.get("bay_side","north")!="north": raise ValueError("bay_side other than north is not yet implemented")
        shoulder=bw/2; face=bw*.68/2
        return [[-x,-y],[x,-y],[x,y],[shoulder,y],[face,y+bd],[-face,y+bd],[-shoulder,y],[-x,y]]
    if t=="polygon":
        edges=shell.get("vertices",[])
        if len(edges)<3: raise ValueError("polygon requires >=3 edge/turn definitions")
        point=[0.,0.]; direction=0.; pts=[]
        for e in edges:
            pts.append(point[:])
            length=float(e["edge_length_cm"])
            point=[point[0]+length*math.cos(math.radians(direction)),point[1]+length*math.sin(math.radians(direction))]
            direction+=float(e["turn_degrees"])
        if math.dist(point,pts[0])>0.05: raise ValueError("polygon is not closed; adjust edges/turns")
        if signed_area(pts)<0: pts.reverse()
        return pts
    raise ValueError("unsupported shell: "+t)

def signed_area(poly):
    return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1]))/2

def wall_dir(dx,dy):
    if abs(dx)<1e-8: return "east" if dy>0 else "west"
    if abs(dy)<1e-8: return "south" if dx>0 else "north"
    return ("south" if dx>0 else "north")+"_"+("east" if dy>0 else "west")

def roof_height(params,x,y):
    c=params["ceiling"]
    if c["type"]!="sloped": return float(c.get("height_cm",270))
    high=float(c.get("height_cm",270))
    low=float(c.get("low_height_cm",140))
    s=params["shell"]; w=float(s["width"]); d=float(s["depth"])
    side=c.get("slope_to","east")
    u={"east":(x+w/2)/w,"west":(w/2-x)/w,"north":(y+d/2)/d,"south":(d/2-y)/d}[side]
    return high+(low-high)*min(1,max(0,u))

def zones_for(params,polygon):
    s=params["shell"]; t=s["type"]; w=float(s["width"]);d=float(s["depth"])
    x=w/2;y=d/2
    z=[]
    def add(name,function,poly,notes):
        z.append({"id":"zone_%02d"%(len(z)+1),"function":function,
                  "polygon_cm":[[round(v,4) for v in p] for p in poly],
                  "bounds_cm":{"min_x":round(min(p[0] for p in poly),4),"max_x":round(max(p[0] for p in poly),4),
                               "min_y":round(min(p[1] for p in poly),4),"max_y":round(max(p[1] for p in poly),4)},
                  "area_m2":round(area2(poly)/1e4,4),"notes":notes})
    if t=="L":
        aw=float(s.get("arm_width",200));ad=float(s.get("arm_depth",180))
        add("main_living","living",[[-x,-y],[x,-y],[x,y],[-x,y]],"Main lounge")
        mn=(-x if s.get("corner","right")=="left" else x-aw)
        add("alcove","secondary",[[mn,y],[mn+aw,y],[mn+aw,y+ad],[mn,y+ad]],"L extension usable by A4")
    elif t=="bay":
        bw=float(s.get("bay_width",200)); bd=float(s.get("bay_depth",60)); b=bw/2; f=bw*.68/2
        add("bedroom","sleep",[[-x,-y],[x,-y],[x,y],[-x,y]],"Main sleeping area")
        add("bay_seating","reading",[[-b,y],[b,y],[f,y+bd],[-f,y+bd]],"Three-facet window alcove")
    elif t=="sloped_attic":
        add("tall_side","work",[[-x,-y],[0,-y],[0,y],[-x,y]],"Higher ceiling; place desk")
        add("low_side","lounging",[[0,-y],[x,-y],[x,y],[0,y]],"Low ceiling; place low sofa/cushions")
    elif t=="rect" and params.get("room_function")=="dining":
        add("dining","dining",[[-x,-y],[x-100,-y],[x-100,y],[-x,y]],"Long narrow dining zone")
        add("window_end","daylight",[[x-100,-y],[x,-y],[x,y],[x-100,y]],"Near east end glazing")
    else: add("main",params.get("room_function","multi_use"),polygon,"Unpartitioned main space")
    return z

def validate(params,walls):
    problems=[]; lookup={w["id"]:w for w in walls}
    def error(code,msg,fix,ref=None):
        problems.append({"code":code,"message":msg,"suggestion":fix,"reference":ref})
    for i,o in enumerate(params.get("openings",[])):
        wall=lookup.get(o["wall"])
        if not wall:
            error("UNKNOWN_WALL","Opening wall missing","Choose one of "+",".join(lookup),i);continue
        off=float(o["offset_cm"]); wid=float(o["width_cm"]); h=float(o["height_cm"]);sill=float(o.get("sill_cm",0))
        if off<0 or wid<=0 or off+wid>wall["length_cm"]+.0001:
            error("OPENING_OUTSIDE_WALL","Opening does not fit "+wall["id"],
                  "Set offset_cm + width_cm <= "+str(wall["length_cm"]),i)
        t=off/max(1e-6,wall["length_cm"])
        mid=(off+wid/2)/max(1e-6,wall["length_cm"])
        start=wall["start_cm"];end=wall["end_cm"]
        for frac in (t,mid,min(1,(off+wid)/max(1e-6,wall["length_cm"]))):
            px=start[0]+(end[0]-start[0])*frac; py=start[1]+(end[1]-start[1])*frac
            if sill+h>roof_height(params,px,py)+.01:
                error("OPENING_TOO_TALL","Opening exceeds local roof","Reduce opening height/sill, or move toward high roof",i);break
        if o["type"]=="door" and sill!=0: error("DOOR_SILL","Door sill should be zero","Set sill_cm to 0",i)
    by_wall={}
    for i,o in enumerate(params.get("openings",[])):by_wall.setdefault(o["wall"],[]).append((float(o["offset_cm"]),float(o["offset_cm"])+float(o["width_cm"]),i))
    for wall, segs in by_wall.items():
        segs.sort()
        for a,b in zip(segs,segs[1:]):
            if b[0]<a[1]-.001: error("OPENINGS_OVERLAP","Openings overlap on "+wall,"Move or narrow openings",b[2])
    for i,f in enumerate(params.get("features",[])):
        if f.get("wall") not in lookup:error("UNKNOWN_FEATURE_WALL","Feature wall missing","Choose an existing wall",i)
        elif float(f.get("offset_cm",0))+float(f.get("width_cm",0))>lookup[f["wall"]]["length_cm"]+.01:
            error("FEATURE_OUTSIDE_WALL","Feature extends beyond wall","Reduce width or offset",i)
        for st,ed,oi in by_wall.get(f.get("wall"),[]):
            if f.get("type") in ("column","radiator") and max(st,float(f.get("offset_cm",0)))<min(ed,float(f.get("offset_cm",0))+float(f.get("width_cm",0))):
                # Windows above radiator may be valid; only door collisions are hard errors.
                if params["openings"][oi]["type"]=="door":
                    error("DOOR_FEATURE_COLLISION","Fixture overlaps door","Move fixture or door",i)
    return {"ok":not problems,"errors":problems,"warnings":[],"wall_count":len(walls)}

def derive(params):
    polygon=outline(params["shell"])
    walls=[]
    for i,(a,b) in enumerate(zip(polygon,polygon[1:]+polygon[:1])):
        dx=b[0]-a[0];dy=b[1]-a[1];length=math.hypot(dx,dy)
        wid="wall_"+chr(65+i) if i<26 else "wall_"+str(i+1)
        attached=[{"index":j,"type":o["type"],"offset_cm":o["offset_cm"],"width_cm":o["width_cm"],
                   "height_cm":o["height_cm"],"sill_cm":o.get("sill_cm",0)}
                  for j,o in enumerate(params.get("openings",[])) if o["wall"]==wid]
        walls.append({"id":wid,"start_cm":[round(c,4) for c in a],"end_cm":[round(c,4) for c in b],
                      "length_cm":round(length,4),"orientation":wall_dir(dx,dy),
                      "angle_deg":round((math.degrees(math.atan2(dy,dx))+180)%360,4),
                      "openings":attached})
    zs=zones_for(params,polygon)
    floor_area=round(area2(polygon)/1e4,4)
    col_area=sum(float(f.get("width_cm",0))*float(f.get("depth_cm",0))/1e4 for f in params.get("features",[]) if f["type"] in ("column","built_in"))
    return {"id":params.get("id","space"),"parameters":params,"outline_cm":polygon,"walls":walls,"zones":zs,
            "floor_area_m2":floor_area,"usable_floor_area_m2":round(max(0,floor_area-col_area),4),
            "validation":validate(params,walls)}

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
