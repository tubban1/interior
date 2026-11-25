"""Pressed-metal boot drip tray with real perimeter lips, raised drainage ribs
and separate underside feet. No water-tightness certification.
"""
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

TRAY=("metal_dark","metal_light","brass")
GRIP=("fabric_ink","dark_wood","metal_dark")

def metal(p):
    r=root("boot_tray_metal")
    w=float(p["width"]);d=float(p["depth"]);lip=float(p["lip_height"])
    edge=float(p["edge_thickness"]);pitch=float(p["rib_spacing"])
    body=p["body"];feet=p["feet"]
    # 2026-11-14 form QA r2: the whole tray now stands ON its feet (feet 0..F, sheet and walls
    # above), so nothing is below z=0; overall height stays F+lip_height (= declared 4.35 cm).
    F=.55
    # Bottom stamped sheet, four actual vertical perimeter walls, separate corner ribs.
    cube(r,"tray_bottom_sheet",(w,d,.45),(0,0,F+.225),body,bevel_mm=.6)
    for side,sgn in (("left",-1),("right",1)):
        cube(r,"upturned_wall_"+side,(edge,d,lip),(sgn*(w-edge)/2,0,F+lip/2),body,bevel_mm=.8)
    for side,sgn in (("front",-1),("back",1)):
        cube(r,"upturned_wall_"+side,(w-2*edge,edge,lip),(0,sgn*(d-edge)/2,F+lip/2),body,bevel_mm=.8)
    # Rolled (hemmed) top edge of the pressed walls: one closed round loop, flush with the
    # outer wall faces, so the rim reads as folded sheet metal rather than a flat board edge.
    rr=edge/2;zr=F+lip-rr;xr=w/2-rr;yr=d/2-rr
    line(r,"rolled_top_rim",[(-xr,-yr,zr),(xr,-yr,zr),(xr,yr,zr),(-xr,yr,zr),(-xr,-yr,zr)],rr*10,body)
    # Pressed drainage ridges: half-round beads (radius 5 mm) sunk 1.5 mm into the sheet so
    # they rise ~3.5 mm with a rounded crown that reads in 3/4 views (no longer hairlines).
    n=max(2,int((w-2*edge-4)//pitch))
    actual_pitch=(w-2*edge-6)/(n-1)
    zs=F+.45;half=(d-2*edge-5)/2;rb=.5
    for i in range(n):
        x=-(w-2*edge-6)/2+i*actual_pitch
        line(r,"drainage_rib_%02d"%i,[(x,-half,zs+rb-.65),(x,half,zs+rb-.65)],rb*10,body)
    for i,x in enumerate((-w*.37,w*.37)):
        for j,y in enumerate((-d*.33,d*.33)):
            cube(r,"underside_foot_%d_%d"%(i,j),(6,5,F),(x,y,F/2),feet,bevel_mm=.8)
    set_dynamic(r,component_rules={
        "fixed_parts":["tray_bottom_sheet"],
        "stretch_zone":["tray_bottom_sheet","upturned_wall_left","upturned_wall_right",
                        "upturned_wall_front","upturned_wall_back"],
        "repeat_modules":["drainage_rib_%02d"%i for i in range(n)],
        "reposition_supports":["underside_foot_%d_%d"%(i,j) for i in range(2) for j in range(2)],
        "material_slots":{"pressed_tray":"metal","feet":"protective_surface"},
        "anchor_rules":{"floor_contact":[0,0,0],"drip_area":[0,0,1.15],
                        "drainage_outlet":None,"waterproofing_unverified":True}})
    return r

def install(register):
    params={
        "width":number("width",75,55,110,"Outside horizontal dimension"),
        "depth":number("depth",42,32,65,"Outside front-back dimension"),
        "lip_height":number("lip_height",3.8,2.5,6,"Perimeter vertical wall height"),
        "edge_thickness":number("edge_thickness",.7,.5,1.2,"Wall gauge as a visual folded edge"),
        "rib_spacing":number("rib_spacing",7,5,12,"Centre distance between raised drainage ribs"),
        "body":choice("metal_dark",TRAY,"Pressed tray material"),
        "feet":choice("fabric_ink",GRIP,"Floor protective pads")}
    md={"bbox_cm":{"min":[-37.5,-21,0],"max":[37.5,21,4.35],"size":[75,42,4.35]},
        "mount":"floor","role":"storage",
        "clearance_cm":{"front":35,"side":10,"behind":5},
        "support_surfaces":[],
        "description":"Pressed-metal shallow boot drip tray with four separate raised lips, ridged base and anti-scratch feet; not tested watertight."}
    register("boot_tray","metal",metal,params,md,[
        {"relation":"floor","description":"Near doorway without blocking swing or accessible route."},
        {"relation":"under","description":"Use under wet boots; water resistance, capacity and slip risk need separate review."}],
        catalog_label_params=["width","depth","body"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_rubber(params):
    return _group05_create(343, params)
