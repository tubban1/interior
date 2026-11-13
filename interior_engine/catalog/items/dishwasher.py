"""Freestanding dishwasher facade with actual plinth, independent front door and control strip."""
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def freestanding(p):
 o=root("dishwasher_freestanding");w=p["width"];d=p["depth"];h=p["height"];body=p["body"]
 cube(o,"sealed_carcass",(w,d-2,h-8),(0,0,(h+8)/2),body,1)
 cube(o,"black_recessed_toe",(w-4,d-4,7),(0,-1,3.5),"metal_dark",.4)
 cube(o,"front_hinged_door",(w-2,2.6,h-17),(0,-d/2-1.3,(h+8)/2),p["front"],1.2)
 cube(o,"control_banner",(w-2,2.8,8.2),(0,-d/2-1.5,h-6),p["control"],.6)
 cube(o,"integral_door_handle",(w*.48,2.0,1.4),(0,-d/2-3.1,h-16),"stainless",.4)
 for j in range(5):
  x=-w*.30+j*w*.15
  cylinder(o,"program_indicator_%d"%j,1.2,.8,(x,-d/2-3.3,h-6),"glass_opal",20,.2)
 for s,x in ((-1,-w/2+6),(1,w/2-6)):
  cube(o,"leveling_foot_"+str(s),(4.5,4.5,2.5),(x,d/2-8,1.25),"metal_dark",.5)
 set_dynamic(o,component_rules={"fixed_parts":["sealed_carcass","front_hinged_door","control_banner"],"repeat_modules":["program_indicator_%d"%j for j in range(5)],"material_slots":{"carcass":"metal","door":"metal_or_lacquer","controls":"metal"},"anchor_rules":{"electrical_plumbing_certification":False}})
 return o
def install(register):
 p={"width":number("width",60,45,65,"Appliance outside width"),"depth":number("depth",60,55,69,"Freestanding washer depth"),"height":number("height",85,80,91,"Standard workingtop height"),"body":choice("stainless",("stainless","metal_dark","lacquer_cream"),"Carcass"),"front":choice("stainless",("stainless","lacquer_cream","metal_dark"),"Door front"),"control":choice("metal_dark",("metal_dark","stainless"),"Control panel strip")}
 md={"bbox_cm":{"min":[-30,-32,0],"max":[30,32,85],"size":[60,64,85]},"mount":"floor","role":"appliances","clearance_cm":{"front":85,"behind":10},"support_surfaces":[],"description":"Freestanding dishwasher with actual door panel, control strip and vented kick plate. Plumbing and electrical systems illustrative only."}
 register("dishwasher","freestanding",freestanding,p,md,[{"relation":"floor","description":"Keep front door swing and hose/access gap; no real plumbing connections."}],catalog_label_params=["width","height","front"])
