"""Doorway floor mat with a real recessed pile field, raised border and
repeated transverse scraper ridges. This is not a flat recolored plane.
"""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

FIBERS=("linen_oat","fabric_clay","fabric_ink","sofa_fabric")
EDGES=("rubber_black","vinyl_charcoal","woven_binding_ink")

def door(p):
    r=root("floor_mat_door")
    w=float(p["width"]);d=float(p["depth"])
    border=float(p["border_width"]); pitch=float(p["ridge_pitch"])
    fabric=p["pile"]; edge=p["edge"]
    # Real low profile: backing, recessed field, four edge lips and repeated
    # scraper fibers are separate mesh parts with fixed thickness.
    cube(r,"non_slip_backing",(w,d,.45),(0,0,.225),"rubber_black",bevel_mm=1)
    # 2026-11-14 form QA r2: ribs read as painted lines (0.55 mm-wide relief 0.23 cm above the
    # field). The field now sits lower and each scraper rib is a broad rounded bar standing
    # 0.71 cm proud of it, so the ribbing casts real shadows; total height is unchanged (1.66).
    cube(r,"fiber_field",(w-2*border,d-2*border,.5),(0,0,.70),fabric,bevel_mm=.6)
    for name,side in (("left",-1),("right",1)):
        cube(r,"bound_edge_"+name,(border,d,1.5),(side*(w-border)/2,0,.75),edge,bevel_mm=1.2)
    for name,side in (("front",-1),("rear",1)):
        cube(r,"bound_edge_"+name,(w-2*border,border,1.5),(0,side*(d-border)/2,.75),edge,bevel_mm=1.2)
    count=max(3,int((d-2*border-3)/pitch))
    for i in range(count):
        y=-(d-2*border)/2+1.5+i*pitch
        cube(r,"scraper_ridge_%02d"%i,(w-2*border-3,pitch*.42,.76),(0,y,1.28),fabric,bevel_mm=2.5,segments=4)
    set_dynamic(r,component_rules={
        "fixed_parts":["non_slip_backing","bound_edge_left","bound_edge_right","bound_edge_front","bound_edge_rear"],
        "stretch_zone":["fiber_field","non_slip_backing","bound_edge_front","bound_edge_rear"],
        "repeat_modules":["scraper_ridge_%02d"%i for i in range(count)],
        "material_slots":{"pile":"fabric","binding":"rubber_vinyl_or_woven","backing":"rubber_black_visual_only_not_certified"},
        "anchor_rules":{"ground_contact":[0,0,0],"walkway_clearance_cm":60,
                        "slip_rating_requires_product_test":True}})
    return r

def install(register):
    p={"width":number("width",75,55,100,"Doorway mat length"),
       "depth":number("depth",45,35,65,"Doorway mat front-to-back depth"),
       "border_width":number("border_width",3.5,2.5,5,"Fixed edge binding strip width"),
       "ridge_pitch":number("ridge_pitch",3.4,2.5,5,"Actual scraper ridge repeat pitch"),
       "pile":choice("fabric_ink",FIBERS,"Woven/fiber field approximation"),
       "edge":choice("rubber_black",EDGES,"Flexible border binding material; backing remains rubber_black")}
    md={"bbox_cm":{"min":[-37.5,-22.5,0],"max":[37.5,22.5,1.66],"size":[75,45,1.66]},
        "mount":"floor","role":"decor","clearance_cm":{"front":0,"side":0,"behind":0},
        "support_surfaces":[],
        "description":"Thin entrance mat with physically distinct backing, inset fiber surface, border strips and repeated scraper ribs. Slip resistance not certified."}
    register("floor_mat","door",door,p,md,[
      {"relation":"floor","description":"Keep door sweep clearance and avoid tripping hazards; anti-slip requires verified product."},
      {"relation":"near","description":"Place near entry threshold but do not overlap door arc."}],
      catalog_label_params=["width","depth","pile"])
