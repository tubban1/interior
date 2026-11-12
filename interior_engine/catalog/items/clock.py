"""Desk analog clock: real radial bezel, separate dial, hands, feet and back housing.
Original local geometry. Display-only; no working timekeeping or electrical claims.
"""
import math
from interior_engine.catalog.modeling import root, cylinder, cube, line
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
    # Face centre at 11 cm above tabletop, with a shallow rear enclosure.
    center_z=rad+2.2
    disk("rear_metal_housing",rad,depth*.8,depth*.15,center_z,frame)
    disk("dial_surface",rad-1.15,.24,-depth*.32,center_z,dial)
    # Real ring: slender 96-segment radial torus made from a curve, not
    # a filled disc hiding the dial.
    pts=[((rad-.40)*math.cos(2*math.pi*i/96),
          -depth*.55,center_z+(rad-.40)*math.sin(2*math.pi*i/96)) for i in range(97)]
    line(r,"raised_bezel_ring",pts,3.8,frame)
    # Individually placed metallic indices on the front of the face.
    for i in range(marker_count):
        a=2*math.pi*i/marker_count
        rr=rad-2.25
        x=rr*math.sin(a);z=center_z+rr*math.cos(a)
        bar=cube(r,"hour_index_%02d"%i,(.25,.22,.85 if i%3==0 else .48),
                 (x,-depth*.58,z),hands,bevel_mm=.3)
        bar.rotation_euler[1]=a
    # Clock hands are separate physical parts, centered at hub and angled
    # within the clock face. Their tips never exceed the dial radius.
    def hand(name,length,angle,thick):
        x=length*math.sin(angle)/2
        z=center_z+length*math.cos(angle)/2
        ob=cube(r,name,(thick,.18,length),(x,-depth*.68,z),hands,bevel_mm=.25)
        ob.rotation_euler[1]=angle
    hand("hour_hand",rad*.42,-math.pi/3,.5)
    hand("minute_hand",rad*.69,math.pi*.28,.30)
    disk("center_pivot",.55,.45,-depth*.73,center_z,frame)
    # Stable desk contact: actual two feet and a rear kickstand.
    for s in (-1,1):
        cube(r,"desk_foot_"+("left" if s<0 else "right"),
             (2.8,depth+1,1.2),(s*rad*.55,0,.6),frame,bevel_mm=.9)
    cube(r,"rear_kickstand",(1.4,2.1,center_z*.75),(0,depth*.6,center_z*.4),frame,bevel_mm=.8)
    set_dynamic(r,component_rules={
      "fixed_parts":["center_pivot","rear_kickstand"],
      "repeat_modules":["hour_index_%02d"%i for i in range(marker_count)],
      "regenerated_parts":["raised_bezel_ring","dial_surface","rear_metal_housing"],
      "reposition_supports":["desk_foot_left","desk_foot_right"],
      "material_slots":{"main":"metal","cover":"paper_or_fabric_dial","accent":"metal_indices","hardware":"metal"},
      "anchor_rules":{"desk_contact":[0,0,0],"dial_center":[0,-depth*.55,center_z],
                      "back_access":[0,depth*.6,center_z*.5],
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
