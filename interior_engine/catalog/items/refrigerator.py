"""Freestanding double-zone fridge with separate freezer compartment, seals and vertical grips."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def freestanding(p):
 o=root("refrigerator_freestanding");w=p["width"];d=p["depth"];h=p["height"];body=p["body"];door=p["door"]
 cube(o,"insulated_carcass",(w,d,h-8),(0,0,(h+8)/2),body,1.8)
 cube(o,"lower_vent_plinth",(w-2,d-5,6),(0,0,3),p["trim"],.4)
 split=p["freezer_fraction"]
 bottom_h=(h-16)*split
 upper_h=(h-16)-bottom_h
 cube(o,"freezer_door",(w-2.5,2.6,bottom_h-2),(0,-d/2-1.3,8+bottom_h/2),door,1.1)
 cube(o,"fridge_door",(w-2.5,2.6,upper_h-2),(0,-d/2-1.3,8+bottom_h+upper_h/2),door,1.1)
 for name,z,L in (("freezer",8+bottom_h*.50,bottom_h*.45),("fridge",8+bottom_h+upper_h*.50,upper_h*.38)):
  cube(o,"front_handle_"+name,(2.0,3.2,L),(w*.32,-d/2-3.5,z),p["trim"],.8)
 for i in range(6):
  x=-w*.35+i*w*.14
  cube(o,"vent_louvre_%d"%i,(w*.105,1.2,.8),(x,-d/2-2,3),p["trim"],.3)
 set_dynamic(o,component_rules={"fixed_parts":["insulated_carcass","freezer_door","fridge_door"],"repeat_modules":["vent_louvre_%d"%i for i in range(6)],"material_slots":{"carcass":"metal","doors":"metal_or_lacquer","handles":"metal"},"anchor_rules":{"coolant_electrical_rating_unverified":True}})
 return o
def install(register):
 p={"width":number("width",65,56,80,"Full refrigerator width"),"depth":number("depth",66,59,76,"Appliance body depth"),"height":number("height",180,160,205,"Standing height"),"freezer_fraction":{"type":"number","default":.28,"minimum":.22,"maximum":.40,"description":"Freezer compartment share of visible body height","unit":"unitless"},"body":choice("stainless",("stainless","lacquer_cream","metal_dark"),"Insulated housing proxy"),"door":choice("lacquer_cream",("lacquer_cream","stainless","metal_dark"),"Door front material"),"trim":choice("stainless",("stainless","metal_dark"),"Handles and ventilation")}
 md={"bbox_cm":{"min":[-32.5,-35,0],"max":[32.5,35,180],"size":[65,70,180]},"mount":"floor","role":"appliances","clearance_cm":{"front":95,"behind":15,"side":8},"support_surfaces":[],"description":"Standalone double-zone refrigerator with distinct upper and freezer doors, seals, handles and toe ventilation. Cooling functions not simulated."}
 register("refrigerator","freestanding",freestanding,p,md,[{"relation":"floor","description":"Maintain rear ventilation and front door access; no actual refrigerant or power specification."}],catalog_label_params=["width","height","door"])
