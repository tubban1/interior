"""Free-standing floor coat tree: radial hooks, central mast, weighted stepped base.
Distinct geometry from shelving or seating. Coordinates and authored dimensions in cm.
"""
import math
from interior_engine.catalog.modeling import root,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

SHAFT_MATS=("walnut","oak","dark_wood","brass","metal_dark")
HOOK_MATS=("brass","metal_dark","walnut","oak")

def floor(p):
    r=root("coat_rack_floor")
    h=float(p["height"]); base_d=float(p["base_diameter"]); arm_r=float(p["hook_reach"])
    count=int(p["hook_count"]); shaft=p["shaft"];hooks=p["hooks"]
    # Flat contact base and separate weighted collar. Mast radius is fixed, not scaled.
    cylinder(r,"ground_contact_base",base_d/2,3.8,(0,0,1.9),shaft,vertices=64,bevel_mm=3)
    cylinder(r,"base_stepped_collar",base_d*.27,5.0,(0,0,6.3),shaft,vertices=48,bevel_mm=3)
    # 2026-11-12 task23 P2 (QA: mast bottom z=10 floated 1.2 cm above the collar top z=8.8):
    # the mast is socketed 1 cm into the collar and ends inside the finial.
    collar_top=6.3+2.5;mast_z0=collar_top-1.0;mast_z1=h-1.0
    cylinder(r,"central_mast",2.8,mast_z1-mast_z0,(0,0,(mast_z0+mast_z1)/2),shaft,vertices=32,bevel_mm=2)
    cylinder(r,"top_finial",4.2,4.0,(0,0,h-2),hooks,vertices=32,bevel_mm=3)
    # Actual radial hooks, staggered on two tiers, each ending in a turned-up tip.
    # Fixed 2.0cm metal tubing; geometry and placement regenerate for hook_count.
    for i in range(count):
        theta=2*math.pi*i/count
        c,s=math.cos(theta),math.sin(theta)
        z=h-15 if i%2==0 else h-28
        p0=(2.3*c,2.3*s,z)
        p1=(arm_r*.75*c,arm_r*.75*s,z+2.0)
        p2=(arm_r*c,arm_r*s,z+6.0)
        line(r,"hanger_arm_%02d"%i,[p0,p1,p2],9.5,hooks)
        # terminal hook knob physically visible, not just a line endpoint
        cylinder(r,"hook_tip_%02d"%i,1.4,2.6,(arm_r*c,arm_r*s,z+6.0),hooks,vertices=20,bevel_mm=1)
    set_dynamic(r,component_rules={
        "fixed_parts":["ground_contact_base","base_stepped_collar","central_mast","top_finial"],
        "repeat_modules":["hanger_arm_%02d"%i for i in range(count)],
        "reposition_supports":["hanger_arm_%02d"%i for i in range(count)],
        "regenerated_parts":["hanger_arm_%02d"%i for i in range(count)],
        "material_slots":{"mast":"wood_or_metal","hooks":"wood_or_metal","base":"wood_or_metal"},
        "anchor_rules":{"floor_contact":[0,0,0],"hanger_axis":[0,0,h-20],
                        "wall_clearance_cm":max(25,arm_r+12)}})
    return r

def install(register):
    params={
        "height":number("height",175,155,190,"Overall coat rack height"),
        "base_diameter":number("base_diameter",42,36,50,"Base contact footprint diameter"),
        "hook_reach":number("hook_reach",24,19,30,"Radial hook endpoint reach from central axis"),
        "hook_count":{"type":"integer","default":6,"minimum":4,"maximum":8,
                      "description":"Distinct coat hooks in two staggered tiers","unit":"count"},
        "shaft":choice("walnut",SHAFT_MATS,"Structural mast and weighted-base cladding"),
        "hooks":choice("metal_dark",HOOK_MATS,"Independent metal/wood hook finish")}
    md={"bbox_cm":{"min":[-24,-24,0],"max":[24,24,175],"size":[48,48,175]},
        "mount":"floor","role":"storage",
        "clearance_cm":{"front":45,"side":35,"behind":30},
        "support_surfaces":[],
        "description":"Radial floor coat tree with six actual hooked arms on two tiers, stable wide stepped base, independent mast and hook material slots. Anti-tip and load ratings require review."}
    register("coat_rack","floor",floor,params,md,[
        {"relation":"floor","description":"Standalone level floor contact; avoid doorway swing and walking routes."},
        {"relation":"beside","description":"Keep sufficient clearance for coats extending beyond the hook tips."}],
        catalog_label_params=["height","hook_count","shaft"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_wall_hooks(params):
    return _group05_create(346, params)
