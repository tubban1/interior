"""S1 slot 77: toaster/four_slot, true distinct topology and authorized PBR slots.

2026-11-14 form-QA r2: standalone generator (no longer forwards to _win_batch_74_83).
- Body: one hollow shell swept around a rounded rectangle (3.2 cm corner radius) with a rolled
  top lip - no sharp-edged box.
- Four bread slots are real openings in a top plate; each slot shows a dark liner, a dark cavity
  floor and two guard wires inside, so the slots read as recessed holes, not raised bars.
- Controls: a rounded carriage lever in a dark slot track on each end, a round browning knob with
  an indicator and a round cancel button on the front; a flush crumb tray with a pull lip at the
  front bottom; four rubber feet. Slot axis = X, front = -Y.
Deterministic, original geometry.
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._casework import set_dynamic,boxes
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items._festive import rounded_box
from interior_engine.catalog.items._tabletop import contour,contour_lathe
from interior_engine.catalog.items import _win_batch_74_83 as base

FOOT=.5      # rubber feet height (cm)
LIP=2.8      # shell wall + lip inset (cm)


def _shell(o,w,d,h,mat):
    rc=3.2
    outline,_=contour(w,d,rc,.7)
    z0=FOOT
    H=h-z0
    sec=[(-LIP+.2,0),(-.9,0),(-.25,.25),(0,1.0),(0,H-2.4),(-.12,H-1.4),(-.45,H-.65),(-.95,H-.18),(-1.6,H),
         (-2.25,H-.15),(-2.65,H-.6),(-LIP,H-1.3),(-LIP,H-7.0)]
    V,F,FM=[],[],[]
    contour_lathe(V,F,FM,0,outline,sec,z0=z0,cap_first=True,cap_last=True,ngon=True)
    ob=mesh_object(o,"body_shell",V,F,[mat],FM)
    ob.data.set_sharp_from_angle(angle=math.radians(50))
    return ob,z0+H-7.0


def four_slot(p):
    o=root("toaster_four_slot");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    _,zfloor=_shell(o,w,d,h,m)
    iw,idp=w-2*LIP,d-2*LIP                    # opening inside the lip
    ztp=h-.55;tp=.7                           # top plate (just below the rolled lip)
    sl=min(w*.64,iw-3.0);sw=3.3               # slot length (X) and width (Y)
    ys=[-d*.30,-d*.105,d*.105,d*.30]
    # top plate with four real slot openings: bands between / around the slots
    bands=[]
    edges=[-idp/2]+[e for y in ys for e in (y-sw/2,y+sw/2)]+[idp/2]
    for a,b in zip(edges[0::2],edges[1::2]):
        if b-a>.05:bands.append(((iw+.4,b-a,tp),(0,(a+b)/2,ztp)))
    for s in (-1,1):
        bands.append((((iw-sl)/2+.2,idp+.4,tp),(s*(sl/2+(iw-sl)/4),0,ztp)))
    boxes(o,"slot_top_plate",bands,m,bevel_mm=1.0)
    # dark slot liners (walls + ends) and the dark cavity floor below the plate
    liner=[];zl0=zfloor;zl1=ztp-tp/2;lh=zl1-zl0
    for y in ys:
        for s in (-1,1):
            liner.append(((sl,.25,lh),(0,y+s*(sw/2+.125),zl0+lh/2)))
            liner.append(((.25,sw+.5,lh),(s*(sl/2+.125),y,zl0+lh/2)))
    boxes(o,"slot_liners",liner,"cable_dark",bevel_mm=0)
    cube(o,"cavity_floor",(iw-.2,idp-.2,.3),(0,0,zfloor+.15),"cable_dark",bevel_mm=0)
    # guard wires inside each slot (bread guides), visible through the opening
    wires=[]
    for y in ys:
        for s in (-1,1):
            wires.append(((sl-.4,.18,.18),(0,y+s*(sw/2-.25),ztp-2.6)))
            for k in range(5):
                x=-sl/2+sl*(k+.5)/5
                wires.append(((.18,.18,lh-1.2),(x,y+s*(sw/2-.25),zl0+.6+(lh-1.2)/2)))
    boxes(o,"guard_wires",wires,"stainless",bevel_mm=0)
    # carriage levers on both ends: dark track + rounded lever grip
    for s in (-1,1):
        tag="r" if s>0 else "l"
        rounded_box(o,"lever_track_"+tag,(.3,1.2,h*.46),(s*(w/2+.1),-d*.18,h*.48),"cable_dark",radius=.12)
        rounded_box(o,"lever_grip_"+tag,(2.0,3.6,1.5),(s*(w/2+1.05),-d*.18,h*.66),"rubber_black",radius=.6)
    # browning knob and cancel button on the front face (round)
    yf=-d/2
    kx=w*.24;kz=h*.38
    k=cylinder(o,"browning_knob",1.35,1.1,(kx,yf-.5,kz),"rubber_black",48,1.5);k.rotation_euler[0]=math.pi/2
    k=cylinder(o,"browning_dial_ring",1.9,.25,(kx,yf-.05,kz),"stainless",48,.5);k.rotation_euler[0]=math.pi/2
    cube(o,"knob_indicator",(.22,.25,.9),(kx,yf-1.12,kz+.6),"stainless",bevel_mm=.3)
    k=cylinder(o,"cancel_button",.75,.6,(-kx,yf-.25,kz),"stainless",32,1.0);k.rotation_euler[0]=math.pi/2
    # flush crumb tray at the front bottom (inside the shell, only its face and pull lip show)
    cube(o,"crumb_tray_face",(w*.62,.35,1.5),(0,yf+.05,FOOT+1.45),m,bevel_mm=.8)
    cube(o,"crumb_tray_pull",(5.0,.6,.45),(0,yf-.3,FOOT+1.1),"cable_dark",bevel_mm=.5)
    for sx in (-1,1):
        for sy in (-1,1):
            cylinder(o,"rubber_foot_%s_%s"%(sx,sy),.9,FOOT,(sx*(w/2-3.2),sy*(d/2-3.2),FOOT/2),"rubber_black",24,.5)
    set_dynamic(o,support_surfaces=[],
                component_rules={"slots":4,"openings":"4 recessed slot openings with dark liners","removable":"flush crumb tray","electrical":"illustrative only"})
    return o


def generate(p):
    return four_slot(p)

def install(register):
    w,d,h=29,27,22
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Physical front-to-rear depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Physical overall height (cm)"),
        "finish":choice("stainless",base.MATS,"Native PBR finish for exterior body")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"surface","role":"appliances","clearance_cm":{"front":42,"side":10,"behind":15},
        "support_surfaces":[],"description":"toaster/four_slot: independent physical subassemblies including functional geometry, true part names and assembly constraints. Illustrative only, no operating or safety certification."}
    register("toaster","four_slot",generate,params,metadata,
        [{"relation":"surface","description":"Position and clearances must follow installation constraints; decorative model not a safety-certified device."}],
        catalog_label_params=["width","depth","height","finish"])
