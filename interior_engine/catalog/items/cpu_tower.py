"""Independent S1 parametric form cpu_tower/full, Windows slots 111-120.

2026-11-14 form QA round 2: standalone generator (no longer forwards to the shared batch
builder). The previous build was a plain box with three horizontal half-discs sticking out of
the front, a flat grey side window and a loose bar on the back. Now: a dark steel chassis on
four rubber feet; a flush front panel in the requested finish (oak by default) with a framed
vent of vertical slats over a dark mesh and a top I/O strip (power button, two USB ports, audio
jack); a tempered-glass left side panel set into the frame with visible internals behind it
(motherboard tray, GPU with two fans, tower CPU cooler, RAM, PSU shroud); a top mesh vent; and a
rear face with I/O shield, exhaust fan grille, expansion slot covers and PSU fan grille, all
flush on the rear plate. Front faces -Y. All parts inside the declared bbox. Visual reference only.
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items import _win_batch_111_120 as base
from interior_engine.catalog.items._win_batch_64_73 import torus

STEEL="metal_dark"


def _box(o,n,size,center,mat,bev=1.0):
    return cube(o,n,size,center,mat,bevel_mm=bev)


def _cyl_y(o,n,r,t,c,mat,verts=40):
    ob=cylinder(o,n,r,t,c,mat,vertices=verts,bevel_mm=.5)
    ob.rotation_euler[0]=math.pi/2
    return ob


def _cyl_x(o,n,r,t,c,mat,verts=40):
    ob=cylinder(o,n,r,t,c,mat,vertices=verts,bevel_mm=.5)
    ob.rotation_euler[1]=math.pi/2
    return ob


def _ring_y(o,n,r,t,c,mat):
    ob=torus(o,n,r,t,c,mat,axis="y")
    return ob


def _ring_x(o,n,r,t,c,mat):
    ob=torus(o,n,r,t,c,mat)
    ob.rotation_euler[1]=math.pi/2
    return ob


def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("cpu_tower_full")
    ft=1.5
    for sx in (-1,1):
        for sy in (-1,1):
            _box(o,"rubber_foot_%s_%s"%("l" if sx<0 else "r","f" if sy<0 else "b"),(3.0,5.0,ft+.2),(sx*(w/2-2.5),sy*(d/2-5.0),(ft+.2)/2),"rubber_black",.8)
    z0=ft;H=h-ft;zc=z0+H/2
    fp=1.4                              # front panel thickness
    yfp=-d/2+.3                         # front panel face (buttons proud to -d/2)
    yc0=yfp+fp                          # chassis front (behind panel)
    yr=d/2-.3                           # rear plate face (ports proud to d/2)
    cl=yr-yc0;cyc=(yc0+yr)/2
    # chassis: right solid section (motherboard tray side), top plate, PSU shroud, rear plate
    xm=-w/2+w*.48                       # motherboard tray plane
    _box(o,"chassis_right_section",(w/2-xm,cl,H),((xm+w/2)/2,cyc,zc),STEEL)
    _box(o,"chassis_top_plate",(xm+w/2+.2,cl,1.0),((-w/2+xm)/2+.1,cyc,h-.5),STEEL)
    psu_h=H*.20
    _box(o,"psu_shroud",(xm+w/2+.2,cl,psu_h),((-w/2+xm)/2+.1,cyc,z0+psu_h/2),STEEL)
    _box(o,"rear_plate_left",(xm+w/2+.2,1.0,H),((-w/2+xm)/2+.1,yr-.5,zc),STEEL)
    # tempered glass side window filling the opening
    gz0=z0+psu_h;gz1=h-1.0
    _box(o,"glass_side_panel",(.4,cl-1.0,gz1-gz0),(-w/2+.2,cyc-.5,(gz0+gz1)/2),"glass",.5)
    # internals visible through the glass
    cav_w=xm+w/2-.4
    _box(o,"motherboard",(.3,cl*.62,(gz1-gz0)*.78),(xm-.15,yr-1.0-cl*.31,gz1-1.0-(gz1-gz0)*.39),"vinyl_charcoal",.3)
    gpu_len=min(cl*.72,cl-4.0);gpu_t=min(cav_w*.55,4.2)
    gz=gz0+(gz1-gz0)*.30
    _box(o,"gpu_shroud",(gpu_t,gpu_len,(gz1-gz0)*.13),(xm-.3-gpu_t/2,yr-1.0-gpu_len/2,gz),"metal_light",.8)
    for k in range(2):
        yy=yr-1.0-gpu_len*(.28+.44*k)
        _ring_x(o,"gpu_fan_ring_%d"%k,min(4.0,(gz1-gz0)*.055),.25,(xm-.3-gpu_t-.05,yy,gz),"cable_dark")
        _cyl_x(o,"gpu_fan_hub_%d"%k,1.0,.3,(xm-.3-gpu_t-.05,yy,gz),"cable_dark",24)
    cool_z=gz1-1.0-(gz1-gz0)*.28
    cool_y=yr-1.0-cl*.40
    _box(o,"cpu_cooler_fins",(cav_w*.55,6.0,9.0),(xm-.3-cav_w*.275,cool_y,cool_z),"stainless",.5)
    _box(o,"cpu_cooler_fan",(cav_w*.55,2.4,9.4),(xm-.3-cav_w*.275,cool_y-4.2,cool_z),"cable_dark",.8)
    for k in range(2):
        _box(o,"ram_stick_%d"%k,(cav_w*.35,.6,8.0),(xm-.3-cav_w*.175,cool_y-7.5-k*1.2,cool_z),"cable_dark",.3)
    shield_w=cav_w*.38
    shield_x=xm-shield_w/2-.2
    er=max(2.0,min(5.0,(cav_w-shield_w)/2-.5))
    ex=(-w/2+.4+xm-shield_w-.2)/2
    _ring_y(o,"rear_exhaust_fan_inner",er,.5,(ex,yr-1.3,cool_z),"cable_dark")
    # flush front panel: frame + vertical slats over dark mesh + top I/O strip
    io_h=min(5.0,H*.10)
    vz0=z0+3.0;vz1=h-io_h-1.5
    fpy=yfp+fp/2
    _box(o,"front_panel_top_rail",(w,fp,h-vz1),(0,fpy,(vz1+h)/2),m,1.5)
    _box(o,"front_panel_bottom_rail",(w,fp,vz0-z0),(0,fpy,(z0+vz0)/2),m,1.5)
    for s in (-1,1):
        _box(o,"front_panel_stile_%s"%("l" if s<0 else "r"),(2.0,fp,vz1-vz0+.2),(s*(w/2-1.0),fpy,(vz0+vz1)/2),m,1.5)
    _box(o,"front_vent_mesh",(w-4.0+.2,.4,vz1-vz0+.2),(0,yfp+fp-.2,(vz0+vz1)/2),"cable_dark",.3)
    ns=max(5,int((w-4.0)/1.8))
    pitch=(w-4.0)/ns
    for i in range(ns):
        _box(o,"front_slat_%02d"%i,(pitch*.55,fp-.2,vz1-vz0),(-w/2+2.0+pitch*(i+.5),yfp+(fp-.2)/2,(vz0+vz1)/2),m,.6)
    ioz=h-io_h/2-.5
    _cyl_y(o,"power_button",min(1.0,io_h*.25),.3,(w*.28,yfp-.15,ioz),"stainless",32)
    _ring_y(o,"power_button_ring",min(1.25,io_h*.30),.08,(w*.28,yfp-.04,ioz),"glass_opal")
    for k in range(2):
        _box(o,"front_usb_%d"%k,(1.3,.25,.5),(-w*.30+k*1.8,yfp-.12,ioz),"cable_dark",0)
    _cyl_y(o,"audio_jack",.3,.2,(w*.02,yfp-.1,ioz),"cable_dark",16)
    # top mesh vent
    _box(o,"top_vent_mesh",(w*.62,cl*.55,.2),(0,cyc+cl*.08,h-.1),"cable_dark",.3)
    # rear: I/O shield, exhaust grille, slot covers, PSU grille (proud by <=0.3 cm)
    ry=yr+.12
    _box(o,"rear_io_shield",(shield_w,.25,H*.26),(shield_x,ry,h-2.5-H*.13),"metal_light",.3)
    for k in range(6):
        _box(o,"rear_usb_%d"%k,(min(1.3,shield_w*.36),.25,.5),(shield_x+(k%2-.5)*shield_w*.46,ry+.05,h-4.0-(k//2)*2.0),"cable_dark",0)
    _ring_y(o,"rear_exhaust_grille",er,.25,(ex,yr+.04,cool_z),"metal_light")
    _cyl_y(o,"rear_exhaust_hub",er*.32,.25,(ex,ry,cool_z),"cable_dark",24)
    for k in range(7):
        _box(o,"expansion_slot_cover_%d"%k,(cav_w*.8,.25,1.1),((-w/2+.4+xm)/2,ry,z0+psu_h+3.0+k*1.6),"metal_light",.2)
    pr=min(4.0,psu_h*.38)
    _ring_y(o,"psu_fan_grille",pr,.25,(-w*.18,yr+.04,z0+psu_h/2),"metal_light")
    _box(o,"psu_power_inlet",(2.8,.3,1.8),(w*.26,ry,z0+psu_h/2),"cable_dark",.3)
    set_dynamic(o,component_rules={"topology":"full tower: steel chassis on feet, slatted front panel with top I/O, glass side with visible internals, top vent, rear I/O and grilles",
                                   "material_slots":{"front_panel":m,"chassis":STEEL,"window":"glass"}},support_surfaces=[])
    return o


def install(register):
    w,d,h=23,49,52
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for cpu_tower/full; reference asset only, no safety certification."}
    register("cpu_tower","full",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
