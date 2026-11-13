"""Freestanding range oven with enamel cooktop burners, glass oven front and real knob row."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def freestanding(p):
 o=root("oven_freestanding");w=p["width"];d=p["depth"];h=p["height"];c=p["body"]
 cube(o,"range_carcase",(w,d-3,h-12),(0,0,(h+12)/2),c,1.2)
 cube(o,"dark_kick_plinth",(w-5,d-4,9),(0,0,4.5),"metal_dark",.4)
 cube(o,"top_hob_surface",(w,d,2.7),(0,0,h-1.35),p["cooktop"],1.1)
 for j,(x,y) in enumerate(((-w*.25,-d*.22),(w*.25,-d*.22),(-w*.25,d*.21),(w*.25,d*.21))):
  cylinder(o,"burner_grate_%d"%j,w*.11,1.2,(x,y,h+.35),"metal_dark",32,.2)
  cylinder(o,"burner_inner_%d"%j,w*.055,.8,(x,y,h+1.25),"stainless",24,.1)
 cube(o,"oven_door_frame",(w-4,2,h*.59),(0,-d/2-1,h*.46),c,1.5)
 cube(o,"oven_glass_window",(w*.68,1.1,h*.34),(0,-d/2-2.2,h*.47),p["glass"],.4)
 cube(o,"oven_handle",(w*.60,2.0,2.6),(0,-d/2-3.5,h*.76),"stainless",.4)
 for i in range(5):
  x=-w*.3+i*w*.15
  cylinder(o,"knob_%d"%i,2.3,1.4,(x,-d/2-2,h*.88),"stainless",24,.3)
 set_dynamic(o,component_rules={"fixed_parts":["range_carcase","top_hob_surface","oven_door_frame","oven_glass_window"],"repeat_modules":["burner_grate_%d"%j for j in range(4)],"material_slots":{"body":"metal","hob":"ceramic","window":"glass"},"anchor_rules":{"gas_and_electrical_certification":False,"heat_clearance_unverified":True}})
 return o
def install(register):
 p={"width":number("width",60,54,90,"Freestanding oven range width"),"depth":number("depth",60,55,73,"Freestanding cooker depth"),"height":number("height",86,80,92,"Cooktop above floor"),"body":choice("lacquer_cream",("lacquer_cream","stainless","metal_dark"),"Oven exterior"),"cooktop":choice("ceramic_charcoal",("ceramic_charcoal","stainless"),"Range top approximation"),"glass":choice("glass",("glass","ceramic_charcoal"),"Oven door heat-resistant proxy")}
 md={"bbox_cm":{"min":[-30,-32,0],"max":[30,32,87],"size":[60,64,87]},"mount":"floor","role":"appliances","clearance_cm":{"front":90,"side":45,"behind":20},"support_surfaces":[],"description":"Free-standing cooker with real four raised burner disks, knob row and windowed oven door; not a functioning or certified heat device."}
 register("oven","freestanding",freestanding,p,md,[{"relation":"floor","description":"Maintain cooker-specific heat and electrical clearance; installation requires a professional."}],catalog_label_params=["width","height","body"])
