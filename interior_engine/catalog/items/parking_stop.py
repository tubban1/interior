"""Parking curb block with concrete-like trapezoid profile and reflector recess proxy."""
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import prism,set_dynamic
def concrete(p):
 o=root("parking_stop_concrete");w=p["width"];d=p["depth"];h=p["height"];mat=p["body"]
 profile=[(-d/2,0),(d/2,0),(d/2-3,h),(-d/2+3,h)]
 prism(o,"wedge_curb",profile,-w/2,w/2,mat,2.0)
 for x,n in ((-w*.31,"left"),(w*.31,"right")):
  cube(o,"reflector_"+n,(w*.15,d-6,.35),(x,0,h+.1),p["reflective"],.3)
  cylinder(o,"bolt_cap_"+n,2.2,.65,(x,0,h+.45),"metal_dark",24,.3)
 for x,n in ((-w/2+4,"left"),(w/2-4,"right")):
  cube(o,"anti_chip_end_"+n,(1.2,d-6,h-3),(x,0,(h+1)/2),mat,1.5)
 set_dynamic(o,component_rules={"fixed_parts":["wedge_curb","reflector_left","reflector_right"],"material_slots":{"curb":"stone_proxy","reflectors":"high_visibility_proxy","fasteners":"metal"},"anchor_rules":{"floor_contact":[0,0,0],"certified_vehicle_rating":False}})
 return o
def install(register):
 p={"width":number("width",172,150,190,"Park stop curb span"),"depth":number("depth",17,14,21,"Front-to-back tire stop depth"),"height":number("height",12,10,14,"Tire barrier rise"),"body":choice("travertine",("travertine","ceramic_charcoal"),"Illustrative concrete-look material, not load certified"),"reflective":choice("fabric_ochre",("fabric_ochre","cotton_white"),"Illustrative reflector colour")}
 md={"bbox_cm":{"min":[-86,-8.5,0],"max":[86,8.5,12],"size":[172,17,12]},"mount":"floor","role":"parking","clearance_cm":{"front":40,"behind":15},"support_surfaces":[],"description":"Physically trapezoidal wheel stop with two coloured reflector panels and fixing heads. Not certified for vehicle impacts."}
 register("parking_stop","concrete",concrete,p,md,[{"relation":"floor","description":"Place in private parking bay subject to verified tyre clearance, ground fastenings and local code."}],catalog_label_params=["width","height","body"])
