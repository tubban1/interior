"""S1 new distinct Form: tool_chest/roller; Windows candidate S3 implementation.

2026-11-14 form-QA r2: standalone generator (no longer forwards to _win_night_20261113).
A rolling steel cabinet in ONE body finish (drawer fronts match the carcass): rolled-edge side
panels with pressed recess panels and vent louvres, a top with a raised lip around a ribbed
rubber mat, five drawers with dark reveal gaps, full-width brushed pulls and label holders, a key
lock, a kick plate, a side push handle on standoffs and four real swivel casters (mounting plate,
swivel housing, two-plate fork, rubber wheel on an axle; two with a brake pedal).
Front = -Y. Deterministic.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._festive import rounded_box
from interior_engine.catalog.items import _win_night_20261113 as base

BASE=14.0   # caster height under the carcass floor


def _caster(o,tag,x,y,brake):
    zr=BASE                                   # underside of the carcass
    wr=5.0;ww=3.0
    cube(o,"caster_plate_"+tag,(9.0,9.0,.6),(x,y,zr-.3),"metal_dark",bevel_mm=1.5)
    cylinder(o,"caster_swivel_"+tag,2.6,1.4,(x,y,zr-.6-.7),"stainless",32,1.5)
    cylinder(o,"caster_kingpin_"+tag,.9,.8,(x,y,zr-2.0-.4),"stainless",16,.5)
    # fork: crown plate + two side plates, trailing the swivel axis by 1.5 cm
    yo=y+1.5
    cube(o,"caster_fork_crown_"+tag,(ww+1.6,5.0,.5),(x,yo-.8,zr-2.65),"stainless",bevel_mm=1.0)
    for s in (-1,1):
        cube(o,"caster_fork_plate_%s_%s"%(tag,"l" if s<0 else "r"),(.35,3.2,zr-2.9-wr+.8),
             (x+s*(ww/2+.45),yo,(zr-2.9+wr-.8)/2),"stainless",bevel_mm=.6)
    wh=cylinder(o,"caster_wheel_"+tag,wr,ww,(x,yo,wr),"rubber_black",40,4.0)
    wh.rotation_euler[1]=math.pi/2
    hub=cylinder(o,"caster_hub_"+tag,1.6,ww+.3,(x,yo,wr),"stainless",24,.8)
    hub.rotation_euler[1]=math.pi/2
    ax=cylinder(o,"caster_axle_"+tag,.45,ww+1.8,(x,yo,wr),"stainless",12,.3)
    ax.rotation_euler[1]=math.pi/2
    if brake:
        # brake pedal hinged on the front edge of the fork crown, above the wheel
        cube(o,"caster_brake_pedal_"+tag,(ww+1.2,2.4,.5),(x,yo-4.4,zr-2.65),"rubber_black",bevel_mm=1.0)


def roller(p):
    o=root("tool_chest_roller");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    shell=h-BASE
    t=1.2                                     # sheet thickness incl. rolled edge
    yf=-d/2+1.0                               # front plane of the carcass sides
    # side panels with rolled front / back edges and a pressed recess panel
    for s in (-1,1):
        tag="l" if s<0 else "r"
        rounded_box(o,"side_panel_"+tag,(t*2,d-2.0,shell-1.6),(s*(w/2-t),0,BASE+(shell-1.6)/2),m,radius=.9)
        rounded_box(o,"side_pressed_panel_"+tag,(.5,d-12.0,shell-16.0),(s*(w/2-.2),1.0,BASE+shell/2-1.0),m,radius=.5)
        for k in range(6):
            cube(o,"side_vent_louvre_%s_%d"%(tag,k),(.6,9.0,.7),(s*(w/2+.05),d*.12,BASE+shell-14.0-k*1.6),"metal_dark",bevel_mm=.3)
    rounded_box(o,"back_panel",(w-2*t*2+.4,t,shell-1.6),(0,d/2-1.0-t/2,BASE+(shell-1.6)/2),m,radius=.4)
    rounded_box(o,"carcass_floor",(w-.8,d-2.0,1.6),(0,0,BASE+.8),m,radius=.5)
    # top: raised lip frame around a ribbed rubber mat
    zt=h-1.6
    rounded_box(o,"top_tray",(w,d,1.0),(0,0,zt+.5),m,radius=.4)
    lip=1.6
    for s in (-1,1):
        rounded_box(o,"top_lip_side_%s"%("l" if s<0 else "r"),(lip,d,1.6),(s*(w/2-lip/2),0,h-.8),m,radius=.5)
        rounded_box(o,"top_lip_fb_%s"%("f" if s<0 else "b"),(w-2*lip+.2,lip,1.6),(0,s*(d/2-lip/2),h-.8),m,radius=.5)
    cube(o,"top_rubber_mat",(w-2*lip+.2,d-2*lip+.2,.4),(0,0,zt+1.2),"rubber_black",bevel_mm=.5)
    nrib=int((d-2*lip)/1.6)
    for k in range(nrib):
        y=-(d/2-lip)+.8+k*(d-2*lip-1.6)/max(1,nrib-1)
        cube(o,"top_mat_rib_%02d"%k,(w-2*lip-1.0,.45,.2),(0,y,zt+1.5),"rubber_black",bevel_mm=.2)
    # drawer stack: five fronts in the body finish, dark reveal panel behind the gaps
    zk0=BASE+5.0                              # kick plate height
    zd0,zd1=zk0,zt-1.0
    cube(o,"drawer_reveal_back",(w-2*t*2,.6,zd1-zd0),(0,yf+1.4,(zd0+zd1)/2),"rubber_black",bevel_mm=0)
    cube(o,"kick_plate",(w-2*t*2+.2,1.2,5.0),(0,yf+.3,BASE+2.5),"metal_dark",bevel_mm=1.0)
    heights=[.15,.17,.19,.22,.27]             # shallow drawers on top, deep at the bottom
    tot=zd1-zd0;gap=.45
    z=zd1
    for i,fr in enumerate(heights):
        hh=tot*fr
        zc=z-hh/2
        rounded_box(o,"drawer_front_%d"%i,(w-2*t*2-.9,1.4,hh-gap),(0,yf,zc),m,radius=.45)
        # full-width extruded pull along the top edge of each drawer
        line(o,"drawer_pull_%d"%i,[(-(w/2-t*2-3.0),yf-1.4,zc+hh/2-2.0),((w/2-t*2-3.0),yf-1.4,zc+hh/2-2.0)],5.0,"stainless")
        for sx in (-1,1):
            cube(o,"drawer_pull_bracket_%d_%s"%(i,"l" if sx<0 else "r"),(1.2,1.4,1.0),
                 (sx*(w/2-t*2-3.6),yf-.95,zc+hh/2-2.0),"stainless",bevel_mm=.4)
        cube(o,"drawer_label_holder_%d"%i,(7.0,.3,2.0),(-(w/2-t*2-8.0),yf-.8,zc-.6),"stainless",bevel_mm=.3)
        z-=hh
    k=cylinder(o,"key_lock",1.0,.8,((w/2-t*2-4.0),yf-.9,zd1-2.0),"stainless",24,.6);k.rotation_euler[0]=math.pi/2
    # side push handle on two standoffs (attached to the right side panel)
    hx=w/2+3.6;hz=h-10.0
    for y in (-13.0,13.0):
        line(o,"handle_standoff_%s"%("f" if y<0 else "b"),[(w/2-.2,y,hz),(hx,y,hz)],6.0,"stainless")
    line(o,"side_handle",[(hx,-14.5,hz),(hx,14.5,hz)],8.0,"stainless")
    for i,x in enumerate((-w/2+7,w/2-7)):
        for j,y in enumerate((-d/2+7,d/2-8.5)):
            _caster(o,"%d_%d"%(i,j),x,y,brake=(j==0))
    base.support(o,w-5,d-5,h,load=50)
    return o


def generate(p):
    return roller(p)

def install(register):
    spec=base.SPECS["tool_chest"]
    _,w,d,h,role,mount=spec
    from interior_engine.catalog.registry import number,choice
    ps={"width":number("width",w,round(w*.78,1),round(w*1.28,1),"Overall assembled outside width in cm"),"depth":number("depth",d,round(d*.78,1),round(d*1.25,1),"Outside front-to-back depth in cm"),"height":number("height",h,round(h*.80,1),round(h*1.20,1),"Overall model height in cm"),"finish":choice("metal_dark",base.MATS,"Main PBR finish")}
    md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":mount,"role":role,"clearance_cm":{"front":40,"side":10,"behind":5},"support_surfaces":[],"description":"Parametric distinct tool_chest/roller topology; illustrative geometry, not structural or electrical certification."}
    register("tool_chest","roller",generate,ps,md,[{"relation":"floor" if mount=="floor" else "wall","description":"Keep access space and verify real installation dimensions."}],catalog_label_params=["width","depth","height","finish"])
