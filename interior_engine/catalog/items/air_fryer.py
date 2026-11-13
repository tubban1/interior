"""Slot 63: removable-basket air fryer, distinct chassis and pull-out cooking drawer."""
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

def generate(p):
    w,d,h=p["width"],p["depth"],p["height"]
    o=root("air_fryer_basket")
    shell=p["finish"]
    cube(o,"outer_chassis",(w,d,h-2),(0,0,h/2+1),shell,bevel_mm=12)
    cube(o,"control_panel",(w*.72,1.2,h*.18),(0,-d/2-.3,h*.83),"glass_opal",bevel_mm=2)
    for i in range(3):
        cube(o,"control_key_%d"%i,(2.2,.8,1.3),((i-1)*w*.15,-d/2-1,h*.83),"brass",bevel_mm=.4)
    # Separate recessed drawer front, pull handle, vented basket, and raised grill.
    cube(o,"drawer_front",(w*.83,2.5,h*.52),(0,-d/2-1,h*.38),shell,bevel_mm=6)
    cube(o,"drawer_handle",(w*.48,3.6,2.8),(0,-d/2-4,h*.49),"metal_dark",bevel_mm=2)
    cube(o,"basket_floor",(w*.7,d*.63,1.8),(0,-d*.08,h*.19),"metal_dark",bevel_mm=1)
    for side,x in (("left",-w*.35),("right",w*.35)):
        cube(o,"basket_wall_"+side,(1.6,d*.63,h*.19),(x,-d*.08,h*.29),"metal_dark",bevel_mm=1)
    for side,y in (("front",-d*.395),("rear",d*.235)):
        cube(o,"basket_wall_"+side,(w*.7,1.6,h*.19),(0,y,h*.29),"metal_dark",bevel_mm=1)
    for i in range(6):
        cube(o,"grill_rib_%02d"%i,(w*.62,.65,.9),(0,-d*.33+i*d*.1,h*.23),"stainless",bevel_mm=.3)
    for i in range(7):
        cube(o,"rear_vent_%02d"%i,(w*.55,.7,.65),(0,d/2+.2,h*.55+i*h*.045),"metal_dark",bevel_mm=.2)
    for x in (-w*.36,w*.36):
        for y in (-d*.35,d*.35):
            cube(o,"rubber_foot_%s_%s"%(x,y),(3,3,2),(x,y,1),"metal_dark",bevel_mm=1)
    set_dynamic(o,component_rules={"topology":"countertop_appliance_removable_drawer_basket_grill_vent_control",
        "material_slots":{"chassis":shell,"basket":"metal_dark","grill":"stainless","panel":"glass_opal"},
        "movable_components":["drawer_front","drawer_handle","basket_floor"],"not_operational_appliance":True})
    return o

def install(register):
    w,d,h=30,35,34
    ps={"width":number("width",w,24,42,"Appliance width cm"),
        "depth":number("depth",d,28,48,"Appliance depth cm"),
        "height":number("height",h,28,45,"Appliance height cm"),
        "finish":choice("metal_dark",["metal_dark","lacquer_cream"],"Chassis PBR finish")}
    md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"surface","role":"kitchen_appliance",
        "clearance_cm":{"front":45,"side":10,"behind":15},"support_surfaces":[],
        "description":"Basket-style countertop air fryer with independent drawer, grill, controls and rear vents; illustrative, not electrically functional."}
    register("air_fryer","basket",generate,ps,md,
        [{"relation":"surface","description":"Place on stable countertop with manufacturer-specific ventilation clearance."}],
        catalog_label_params=["width","depth","height","finish"])
