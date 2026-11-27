"""Desk analog clock: real radial bezel, separate dial, hands, feet and back housing.
Original local geometry. Display-only; no working timekeeping or electrical claims.
"""
import math
from interior_engine.catalog.modeling import root, cylinder, cube, line, tapered_leg
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic

FRAME=("brass","metal_dark","metal_light")
DIAL=("gift_cream","wall_paint","linen_oat")
HANDS=("metal_dark","brass","metal_light")


def desk(p):
    r=root("clock_desk")
    dia=float(p["diameter"]);depth=float(p["depth"])
    tilt=float(p["tilt_deg"]);marker_count=int(p["markers"])
    frame=p["frame"];dial=p["dial"];hands=p["hands"]
    rad=dia/2
    # Cylinder axes are Z in Blender. Rotate to face negative Y, keeping
    # a stable clock local XY dial convention: clock 12 is world +Z.
    def disk(part,radius,thickness,y,z,material):
        o=cylinder(r,part,radius,thickness,(0,y,z),material,vertices=96,bevel_mm=.6)
        o.rotation_euler[0]=math.pi/2
        return o
    # Face centre above tabletop, with a shallow rear enclosure.  All front
    # parts are stacked flush on the housing front face (yf) so nothing floats.
    center_z=rad+2.2
    yf=-depth*.35;yb=depth*.45
    disk("rear_metal_housing",rad,yb-yf,(yf+yb)/2,center_z,frame)
    disk("dial_surface",rad-1.15,.30,yf-.12,center_z,dial)
    # Real ring: slender 96-segment radial torus seated on (and partly sunk
    # into) the housing front rim, so there is no air gap between ring and case.
    ring_y=yf-.18
    pts=[((rad-.40)*math.cos(2*math.pi*i/96),
          ring_y,center_z+(rad-.40)*math.sin(2*math.pi*i/96)) for i in range(97)]
    line(r,"raised_bezel_ring",pts,3.8,frame)
    # Individually placed metallic indices printed/raised on the dial face.
    for i in range(marker_count):
        a=2*math.pi*i/marker_count
        rr=rad-2.25
        x=rr*math.sin(a);z=center_z+rr*math.cos(a)
        bar=cube(r,"hour_index_%02d"%i,(.25,.22,.85 if i%3==0 else .48),
                 (x,yf-.33,z),hands,bevel_mm=.3)
        bar.rotation_euler[1]=a
    # Clock hands are separate physical parts, centered at hub and angled
    # within the clock face. Their tips never exceed the dial radius.
    def hand(name,length,angle,thick,y):
        x=length*math.sin(angle)/2
        z=center_z+length*math.cos(angle)/2
        ob=cube(r,name,(thick,.18,length),(x,y,z),hands,bevel_mm=.25)
        ob.rotation_euler[1]=angle
    hand("hour_hand",rad*.42,-math.pi/3,.5,yf-.52)
    hand("minute_hand",rad*.69,math.pi*.28,.30,yf-.68)
    # Pivot spans from the dial through both hands.
    disk("center_pivot",.55,.75,yf-.55,center_z,frame)
    # Stable desk contact: two turned tapered feet whose tops sink into the
    # curved underside of the case (no loose blocks), plus a hinged, angled,
    # tapered rear kickstand.
    fx=rad*.42
    foot_top=center_z-math.sqrt(max(0.0,rad*rad-fx*fx))+.6
    for s in (-1,1):
        tapered_leg(r,"desk_foot_"+("left" if s<0 else "right"),
                    1.5,2.4,foot_top,(s*fx,(yf+yb)/2,foot_top/2),frame,vertices=24)
    hinge_z=center_z+rad*.2
    cylinder(r,"kickstand_hinge",.45,3.2,(0,yb+.35,hinge_z),frame,vertices=24,bevel_mm=.3).rotation_euler[1]=math.pi/2
    reach=depth*.45
    tilt_a=math.atan2(reach,hinge_z)
    bot_r=1.2
    foot_y=yb+.35+reach;foot_z=bot_r*math.sin(tilt_a)+.02
    length=math.hypot(foot_y-(yb+.35),hinge_z-foot_z)
    tilt_a=math.atan2(foot_y-(yb+.35),hinge_z-foot_z)
    ks=tapered_leg(r,"rear_kickstand",1.4,2*bot_r,length,
                   (0,(foot_y+yb+.35)/2,(foot_z+hinge_z)/2),frame,vertices=4)
    ks.rotation_mode='ZYX'
    ks.rotation_euler=(tilt_a,0,math.pi/4)
    set_dynamic(r,component_rules={
      "fixed_parts":["center_pivot","rear_kickstand","kickstand_hinge"],
      "repeat_modules":["hour_index_%02d"%i for i in range(marker_count)],
      "regenerated_parts":["raised_bezel_ring","dial_surface","rear_metal_housing"],
      "reposition_supports":["desk_foot_left","desk_foot_right"],
      "material_slots":{"main":"metal","cover":"paper_or_fabric_dial","accent":"metal_indices","hardware":"metal"},
      "anchor_rules":{"desk_contact":[0,0,0],"dial_center":[0,yf-.27,center_z],
                      "back_access":[0,yb,center_z*.5],
                      "timekeeping_functionality_verified":False,
                      "glass_cover_present":False}})
    return r


def install(register):
    p={
      "diameter":number("diameter",20,14,30,"Outside face diameter in centimetres"),
      "depth":number("depth",5,3.5,7,"Desk clock rear housing depth in centimetres"),
      "tilt_deg":{"type":"number","default":0,"minimum":0,"maximum":0,
                  "description":"Fixed vertical face; future adjustable tilt requires new geometry QA","unit":"degrees"},
      "markers":{"type":"integer","default":12,"minimum":12,"maximum":12,
                 "description":"Twelve independently modeled dial indices","unit":"count"},
      "frame":choice("brass",FRAME,"Bezel and rear housing finish"),
      "dial":choice("gift_cream",DIAL,"Opaque dial face material"),
      "hands":choice("metal_dark",HANDS,"Independent clock hands and markers")}
    md={"bbox_cm":{"min":[-10,-3.5,0],"max":[10,5,22.2],"size":[20,8.5,22.2]},
        "mount":"surface","role":"decor",
        "clearance_cm":{"front":5,"side":5,"behind":6},
        "support_surfaces":[],
        "description":"Analog desk clock with circular case, raised bezel, 12 radial hour indices, independent hands, rear kickstand and two tabletop feet; decorative static time only."}
    register("clock","desk",desk,p,md,[
      {"relation":"on","description":"Place on stable desk or shelf, with actual support feet on the surface."},
      {"relation":"near","description":"Leave rear access space and avoid collision with other desk accessories."}],
      catalog_label_params=["diameter","depth","frame"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_mantel(params):
    return _group05_create(479, params)
