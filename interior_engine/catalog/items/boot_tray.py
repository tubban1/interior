"""Pressed-metal boot drip tray with real perimeter lips, raised drainage ribs
and separate underside feet. No water-tightness certification.
"""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

TRAY=("metal_dark","metal_light","brass")
GRIP=("fabric_ink","dark_wood","metal_dark")

def metal(p):
    r=root("boot_tray_metal")
    w=float(p["width"]);d=float(p["depth"]);lip=float(p["lip_height"])
    edge=float(p["edge_thickness"]);pitch=float(p["rib_spacing"])
    body=p["body"];feet=p["feet"]
    # Bottom stamped sheet, four actual vertical perimeter walls, separate corner ribs.
    cube(r,"tray_bottom_sheet",(w,d,.45),(0,0,.325),body,bevel_mm=.6)
    for side,sgn in (("left",-1),("right",1)):
        cube(r,"upturned_wall_"+side,(edge,d,lip),(sgn*(w-edge)/2,0,lip/2),body,bevel_mm=.8)
    for side,sgn in (("front",-1),("back",1)):
        cube(r,"upturned_wall_"+side,(w-2*edge,edge,lip),(0,sgn*(d-edge)/2,lip/2),body,bevel_mm=.8)
    # Ribs stand above the tray sheet; water channels are actual gaps between meshes.
    n=max(2,int((w-2*edge-4)//pitch))
    actual_pitch=(w-2*edge-6)/(n-1)
    for i in range(n):
        x=-(w-2*edge-6)/2+i*actual_pitch
        cube(r,"drainage_rib_%02d"%i,(.65,d-2*edge-5,.65),(x,0,.97),body,bevel_mm=.4)
    for i,x in enumerate((-w*.37,w*.37)):
        for j,y in enumerate((-d*.33,d*.33)):
            cube(r,"underside_foot_%d_%d"%(i,j),(6,5,.55),(x,y,-.28),feet,bevel_mm=.8)
    set_dynamic(r,component_rules={
        "fixed_parts":["tray_bottom_sheet"],
        "stretch_zone":["tray_bottom_sheet","upturned_wall_left","upturned_wall_right",
                        "upturned_wall_front","upturned_wall_back"],
        "repeat_modules":["drainage_rib_%02d"%i for i in range(n)],
        "reposition_supports":["underside_foot_%d_%d"%(i,j) for i in range(2) for j in range(2)],
        "material_slots":{"pressed_tray":"metal","feet":"protective_surface"},
        "anchor_rules":{"floor_contact":[0,0,-.55],"drip_area":[0,0,.6],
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
    md={"bbox_cm":{"min":[-37.5,-21,-.55],"max":[37.5,21,3.8],"size":[75,42,4.35]},
        "mount":"floor","role":"storage",
        "clearance_cm":{"front":35,"side":10,"behind":5},
        "support_surfaces":[],
        "description":"Pressed-metal shallow boot drip tray with four separate raised lips, ridged base and anti-scratch feet; not tested watertight."}
    register("boot_tray","metal",metal,params,md,[
        {"relation":"floor","description":"Near doorway without blocking swing or accessible route."},
        {"relation":"under","description":"Use under wet boots; water resistance, capacity and slip risk need separate review."}],
        catalog_label_params=["width","depth","body"])
