"""Independent S1 parametric form dumbbell_rack/horizontal, Windows slots 111-120.

2026-11-14 form QA round 2: the rack was two thin dowel A-frames with bare rods threading flat
discs. It is now a welded three-tier horizontal rack: two trapezoid end frames of 5 cm square
section (finish) on floor feet with rubber pads, a top cross bar and a low floor stretcher; every
tier is a pair of tier arms bolted to the frames carrying a front and a rear steel saddle rail
with rubber pads. Fifteen hex dumbbells (rubber heads, knurled steel handles) lie front-to-back
with one head resting on each rail; divider pegs keep them apart. All in cm, deterministic.
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_111_120 as base
from interior_engine.catalog.items._casework import set_dynamic


def _beam(o,n,a,b,sec,mat,bevel=3):
    """Square-section member from a to b (a,b differ only in Y and Z here)."""
    a=Vector(a);b=Vector(b);v=b-a
    ob=cube(o,n,(sec[0],sec[1],v.length),tuple((a+b)/2),mat,bevel_mm=bevel)
    ob.rotation_euler[0]=-math.atan2(v.y,v.z)          # tilt local Z toward +/-Y
    return ob


def _cyl_y(o,n,r,length,c,mat,verts=48,bevel=1.5):
    ob=cylinder(o,n,r,length,c,mat,vertices=verts,bevel_mm=bevel)
    ob.rotation_euler[0]=math.pi/2
    return ob


def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("dumbbell_rack_horizontal")
    s=5.0                                   # frame section
    fx=w/2-s/2                              # end frame x
    pad=1.0;foot_h=4.0
    yb=d/2-s/2-1.0                          # leg foot |y|
    yt=d*.20                                # leg top |y|
    z0=foot_h;z1=h-s                        # leg span (top bar sits on the legs)
    def leg_y(z):return yb+(yt-yb)*(z-z0)/(z1-z0)
    for sx in (-1,1):
        x=sx*fx
        cube(o,"floor_foot_%d"%sx,(s+1,d-1,foot_h-pad),(x,0,pad+(foot_h-pad)/2),m,bevel_mm=4)
        for sy in (-1,1):
            cube(o,"rubber_pad_%d_%d"%(sx,sy),(s+1,6,pad),(x,sy*(d/2-3.5),pad/2),"rubber_black",bevel_mm=2)
            _beam(o,"frame_leg_%d_%d"%(sx,sy),(x,sy*yb,z0-.5),(x,sy*yt,z1+.5),(s,s),m)
        cube(o,"frame_top_bar_%d"%sx,(s,2*yt+s,s),(x,0,h-s/2),m,bevel_mm=4)
    cube(o,"floor_stretcher",(2*fx-s,s,s),(0,0,foot_h+s/2),m,bevel_mm=3)
    # tier: (height of rail top, dumbbell length, hex head radius, head width)
    tiers=((h*.24,38.0,6.5,9.0),(h*.52,33.0,5.5,7.5),(h*.80,27.0,4.5,6.0))
    n=5;span=2*fx-s-8;step=span/n
    for ti,(zr,L,hr,hwid) in enumerate(tiers):
        za=zr-4.0-s/2                       # tier arm centre (rail 4 cm tall sits on it)
        ly=leg_y(za)
        sep=L-hwid                          # head centre spacing = rail spacing
        sep=min(sep,2*ly-s-2)
        for sx in (-1,1):
            # tier arm welded between the two legs of the end frame, in the frame plane
            cube(o,"tier_arm_%d_%d"%(ti,sx),(s,2*ly,s),(sx*fx,0,za),m,bevel_mm=3)
        for sy in (-1,1):
            ry=sy*sep/2
            cube(o,"saddle_rail_%d_%d"%(ti,sy),(2*fx,5,4),(0,ry,zr-2),"metal_dark",bevel_mm=3)
            cube(o,"rail_rubber_pad_%d_%d"%(ti,sy),(2*fx-s-6,4.2,.6),(0,ry,zr+.3),"rubber_black",bevel_mm=1.5)
        zc=zr+.6+hr*math.cos(math.pi/6)    # hex head resting flat on the pad
        for i in range(n):
            x=-span/2+step*(i+.5)
            for sy in (-1,1):
                # Blender's cylinder starts its ring at local +Y (a vertex); after turning onto Y that
                # vertex points down, so spin 30 deg about the axis to put a flat of the hex on the pad.
                hc=_cyl_y(o,"dumbbell_head_%d_%d_%d"%(ti,i,sy),hr,hwid,(x,sy*sep/2,zc),"rubber_black",verts=6,bevel=4)
                hc.rotation_euler[1]=math.pi/6
                _cyl_y(o,"head_end_cap_%d_%d_%d"%(ti,i,sy),hr*.45,.4,(x,sy*(sep/2+hwid/2+.2),zc),"stainless",24,.8)
            _cyl_y(o,"dumbbell_handle_%d_%d"%(ti,i),1.6,sep-hwid+1.0,(x,0,zc),"stainless",32,1)
            if i<n-1:
                for sy in (-1,1):
                    cylinder(o,"divider_peg_%d_%d_%d"%(ti,i,sy),.8,3.0,(x+step/2,sy*sep/2,zr+.6+1.5),"metal_dark",vertices=16,bevel_mm=.8)
    set_dynamic(o,component_rules={"topology":"welded three-tier horizontal saddle rack with fifteen hex dumbbells lying front-to-back on paired rails",
                                   "material_slots":{"frame":m,"rails":"metal_dark","dumbbell_heads":"rubber_black","handles":"stainless"}},
                support_surfaces=[])
    return o


def install(register):
    w,d,h=120,55,105
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for dumbbell_rack/horizontal; reference asset only, no safety certification."}
    register("dumbbell_rack","horizontal",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
