"""Independent S1 parametric form monitor/curved, Windows slots 121-130.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to _win_batch_121_130).
The panel is one continuous swept arc (64 segments, ~1500R-style curvature) instead of stepped
flat slabs: thin black bezel shell, inset matte display surface with a wider bottom chin, a
deeper curved rear housing, VESA tilt hinge, tapered neck with cable cut-out and a rounded
base plate (base top in the selected finish).
"""
import math
import bmesh
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items._casework import set_dynamic

FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")

def _fix_normals(ob):
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    return ob

def _arc_slab(o,part,cy,r0,r1,half,z0,z1,mat,n=64,bevel=1.5):
    """Solid slab between radii r0<r1 about centre (0,cy), polar angle -half..half from +Y,
    from z0 to z1 (cm). One continuous mesh: no steps along the curve."""
    V=[];F=[]
    for i in range(n+1):
        a=-half+2*half*i/n;s,c=math.sin(a),math.cos(a)
        for r,z in ((r0,z0),(r1,z0),(r1,z1),(r0,z1)):
            V.append((r*s,cy+r*c,z))
    for i in range(n):
        a,b=4*i,4*(i+1)
        for k in range(4):
            F.append((a+k,a+(k+1)%4,b+(k+1)%4,b+k))
    F.append((0,1,2,3));e=4*n;F.append((e+3,e+2,e+1,e))
    ob=mesh_object(o,part,V,F,[mat],smooth=True,bevel_mm=bevel)
    return _fix_normals(ob)

def generate(p):
    w,d,h,base_m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    o=root("monitor_curved")
    chord=w-1.0
    sag=min(d*.27,w*.075)
    R=(chord*chord/4+sag*sag)/(2*sag)
    half=math.asin(chord/2/R)
    yfront=-d/2+sag             # front surface at the centre line
    cy=yfront-R                 # centre of curvature sits in front of the screen (viewer side)
    pz0,pz1=h*.24,h-.3          # panel bottom / top
    t=1.1                       # bezel shell thickness
    # Black bezel shell (full panel).
    _arc_slab(o,"bezel_shell",cy,R,R+t,half,pz0,pz1,"rubber_black",bevel=2.0)
    # Inset display surface, 0.6 mm proud of the bezel, narrow side/top bezels and a bottom chin.
    bz=.75;chin=2.2
    hd=half-bz/R
    _arc_slab(o,"display_surface",cy,R-.06,R+.05,hd,pz0+chin,pz1-bz,"vinyl_charcoal",bevel=0)
    # Curved rear housing: deeper in the middle third (electronics), stepped by a soft taper.
    hh=half*.62
    # 2026-11-18 r11 machine gate: an angle-limited bevel wider than half an arc segment collapses
    # the end-cap corners into zero-area faces (8 degenerate + 3 opposed on the VESA cover, whose
    # 64 segments were 2.7 mm wide under a 3 mm bevel). Segment counts are now chosen so every
    # segment is >= 3x the bevel width (housing 32 x 16 mm vs 4 mm, cover 10 x 17 mm vs 2.5 mm).
    _arc_slab(o,"rear_housing",cy,R+t-.05,R+t+2.2,hh,pz0+2.5,pz1-4.0,"metal_dark",n=32,bevel=4.0)
    _arc_slab(o,"rear_housing_cover",cy,R+t+2.1,R+t+3.0,half*.20,pz0+8.0,pz1-12.0,"metal_dark",n=10,bevel=2.5)
    yback=yfront+t+3.0          # back of the VESA cover at the centre line
    # Tilt hinge + neck.
    hz=pz0+(pz1-pz0)*.42
    hinge=cylinder(o,"tilt_hinge",1.5,7.5,(0,yback+1.2,hz),"metal_dark",vertices=32,bevel_mm=.8)
    hinge.rotation_euler[1]=math.pi/2
    cube(o,"hinge_bracket",(6.5,1.6,6.0),(0,yback+.5,hz),"metal_dark",bevel_mm=1.5)
    nz0,nz1=1.6,hz+3.0
    ny=yback+2.4
    neck=cube(o,"neck",(5.4,2.2,nz1-nz0),(0,ny,(nz0+nz1)/2),"metal_dark",bevel_mm=6.0)
    cube(o,"neck_cable_cutout",(2.4,.15,4.0),(0,ny+1.12,nz0+(nz1-nz0)*.35),"rubber_black",bevel_mm=.5)
    # Base: rounded plate with a finish-coloured top inlay, centred under the panel's centre of mass.
    bd=min(d*.78,d/2+ny+3)      # base front never passes the panel's front edges (bbox front)
    bcy=ny+3-bd/2
    cube(o,"base_plate",(w*.30,bd,1.2),(0,bcy,.6),"metal_dark",bevel_mm=6.0)
    cube(o,"base_top_inlay",(w*.30-1.6,bd-1.6,.5),(0,bcy,1.35),base_m,bevel_mm=4.0)
    cube(o,"neck_foot",(7.0,4.0,.8),(0,ny,1.9),"metal_dark",bevel_mm=2.0)
    set_dynamic(o,component_rules={"topology":"single continuous curved panel (bezel shell, inset display, rear housing), tilt hinge, neck and base",
        "curvature_radius_cm":round(R,1),"material_slots":{"base_top":base_m,"bezel":"rubber_black","display":"vinyl_charcoal","housing":"metal_dark"}},
        support_surfaces=[])
    return o

def install(register):
    w,d,h=82,24,52
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for monitor/curved; reference asset only, no safety certification."}
    register("monitor","curved",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
