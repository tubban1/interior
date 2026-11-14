"""S1 slot 83: tv/wall_mount, true distinct topology and authorized PBR slots.

2026-11-14 form-QA r2: standalone generator (no longer forwards to _win_batch_74_83).
Front (screen) = -Y, wall = +Y (y = +depth/2). A thin panel with chamfered, rounded edges and
ONE continuous dark bezel frame (mitred, flush, same finish all round - no separate light top
strip), a slightly recessed screen, a thicker rear electronics hump with side ports and a
power inlet, and a real wall mount: VESA plate screwed to the hump, two vertical hanger arms
hooked over a horizontal wall rail fixed to the wall with a backing plate and bolts. Every part
touches the next; the wall-side faces are at y = +depth/2.
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._festive import rounded_box
from interior_engine.catalog.items import _win_batch_74_83 as base


def wall_mount(p):
    o=root("tv_wall_mount");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    yf=-d/2                                    # screen front plane
    tp=max(2.0,d*.22)                          # panel thickness at the edge
    th=max(2.4,d*.26)                          # rear hump depth
    tv=.5                                      # VESA plate
    ta=max(1.4,d*.17)                          # hanger arms (stand-off)
    tr=d-(tp+th+tv+ta)                         # wall rail + backing plate
    y1=yf+tp;y2=y1+th;y3=y2+tv;y4=y3+ta;y5=d/2
    z0=0.0;zc=h/2
    # panel body (rounded, chamfer-like 6 mm edge radius) in the body finish
    rounded_box(o,"panel_body",(w,tp,h),(0,yf+tp/2,zc),m,radius=.6)
    # continuous bezel: four mitred-looking strips in the same dark finish, flush on the front
    bz=1.1;bt=.35
    rounded_box(o,"bezel_top",(w-.4,bt,bz),(0,yf-bt/2+.05,h-.2-bz/2),"metal_dark",radius=.12)
    rounded_box(o,"bezel_bottom",(w-.4,bt,bz+.6),(0,yf-bt/2+.05,.2+(bz+.6)/2),"metal_dark",radius=.12)
    for s in (-1,1):
        rounded_box(o,"bezel_side_%s"%("l" if s<0 else "r"),(bz,bt,h-.4),(s*(w/2-.2-bz/2),yf-bt/2+.05,zc),"metal_dark",radius=.12)
    # recessed active screen inside the bezel
    cube(o,"front_active_display",(w-.4-2*bz,.12,h-.4-2*bz-.6),(0,yf-.02,zc+.3),"display_gloss_black",bevel_mm=0)
    # small status LED / logo-free sensor bar under the screen
    cube(o,"ir_sensor_window",(3.0,.12,.35),(0,yf-.32,.2+(bz+.6)/2),"cable_dark",bevel_mm=0)
    # rear electronics hump with tapered (chamfered) sides
    hw,hh=w*.62,h*.62;hz=h*.46
    rounded_box(o,"rear_hump",(hw,th+.2,hh),(0,y1+th/2-.1,hz),m,radius=min(1.2,th*.45))
    rounded_box(o,"rear_hump_step",(hw+6.0,th*.45,hh+6.0),(0,y1+th*.225-.05,hz),m,radius=min(.8,th*.2))
    # side ports and power inlet on the hump
    for k in range(3):
        cube(o,"hdmi_port_%d"%k,(.35,1.1,.55),(hw/2+.1,y1+th*.5,hz-hh*.15+k*1.6),"cable_dark",bevel_mm=0)
    cube(o,"usb_port",(.35,.9,.35),(hw/2+.1,y1+th*.5,hz-hh*.15+5.2),"cable_dark",bevel_mm=0)
    cube(o,"power_inlet",(2.4,.4,1.4),(-hw*.30,y2+.1,hz-hh*.38),"cable_dark",bevel_mm=.3)
    # rear vent slots on the hump
    for s in (-1,1):
        for k in range(9):
            cube(o,"rear_vent_%s_%d"%("l" if s<0 else "r",k),(hw*.12,.25,.35),(s*(hw/2-7.0),y2+.03,hz+hh*.30-k*1.1),"cable_dark",bevel_mm=0)
    # VESA plate screwed to the hump (4 bolts) - centred on the hump
    vs=min(40.0,hw*.55,hh*.75)
    cube(o,"vesa_plate",(vs+4.0,tv,vs+4.0),(0,y2+tv/2,hz),"metal_dark",bevel_mm=1.0)
    for sx in (-1,1):
        for sz in (-1,1):
            b=cylinder(o,"vesa_bolt_%s_%s"%(sx,sz),.6,tv+.3,(sx*vs/2,y2+tv/2,hz+sz*vs/2),"stainless",16,.3)
            b.rotation_euler[0]=math.pi/2
    # two vertical hanger arms bolted to the plate, hooked over the wall rail
    zr=hz+vs/2-1.0                             # wall rail height
    ah=vs+4.0
    for s in (-1,1):
        tag="l" if s<0 else "r"
        x=s*vs*.42
        cube(o,"hanger_arm_"+tag,(3.0,ta,ah),(x,y3+ta/2,hz),"metal_dark",bevel_mm=1.2)
        cube(o,"hanger_hook_"+tag,(3.0,tr*.55+.2,1.2),(x,y4+tr*.275-.1,zr+2.7),"metal_dark",bevel_mm=.8)
        cube(o,"safety_lock_"+tag,(1.0,tr*.55,.8),(x,y4+tr*.275,zr-2.6),"stainless",bevel_mm=.3)
    # wall rail (horizontal) on a backing plate against the wall, with wall bolts
    rw=min(w*.6,vs*2.2)
    cube(o,"wall_rail",(rw,tr*.55,4.4),(0,y4+tr*.275,zr),"metal_dark",bevel_mm=1.0)
    cube(o,"wall_backing_plate",(rw*.55,tr*.45,9.0),(0,y5-tr*.225,zr),"metal_dark",bevel_mm=1.0)
    for sx in (-1,1):
        for sz in (-1,1):
            b=cylinder(o,"wall_bolt_%s_%s"%(sx,sz),.55,.4,(sx*rw*.10,y4+tr*.55-.2,zr+sz*3.3),"stainless",16,.2)
            b.rotation_euler[0]=math.pi/2
    set_dynamic(o,support_surfaces=[],
                component_rules={"wall_mount":"VESA plate + 2 hanger arms on a wall rail","screen":"recessed active area inside a continuous bezel","no_live_media":True})
    return o


def generate(p):
    return wall_mount(p)

def install(register):
    w,d,h=125,10,75
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Physical front-to-rear depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Physical overall height (cm)"),
        "finish":choice("metal_dark",base.MATS,"Native PBR finish for exterior body")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"wall","role":"media_smart_home","clearance_cm":{"front":42,"side":10,"behind":15},
        "support_surfaces":[],"description":"tv/wall_mount: independent physical subassemblies including functional geometry, true part names and assembly constraints. Illustrative only, no operating or safety certification."}
    register("tv","wall_mount",generate,params,metadata,
        [{"relation":"wall","description":"Position and clearances must follow installation constraints; decorative model not a safety-certified device."}],
        catalog_label_params=["width","depth","height","finish"])
