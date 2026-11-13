"""Freestanding EV charger pedestal with control face, physical cable loop and plug cradle."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line,soft
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def pedestal(p):
 o=root("charging_wallbox_pedestal");h=p["height"];post=p["post_width"];body=p["housing"]
 cube(o,"ground_plate",(post+18,post+22,3.5),(0,0,1.75),"metal_dark",1.4)
 cube(o,"pedestal_shaft",(post,post,h-21),(0,0,(h-21)/2+3.5),p["post"],1.5)
 cube(o,"wallbox_carcass",(32,20,43),(0,-post/2-8,h-25),body,2)
 cube(o,"touch_display_black",(20,1.8,13),(0,-post/2-18.8,h-17),"metal_dark",.5)
 cube(o,"status_display",(15,1.9,3.4),(0,-post/2-20,h-14),"glass_opal",.3)
 cylinder(o,"cable_hook",4.0,3,(post/2+2,-post/2-8,h-44),p["hardware"],24,.5)
 path=[(post/2+3,-post/2-12,h-45),(post/2+17,-post/2-13,h-50),(post/2+18,-post/2-13,h-75),(post/2+6,-post/2-12,h-82),(post/2+5,-post/2-12,h-48)]
 line(o,"hanging_charge_cable",path,12,"cable_dark")
 cube(o,"electric_vehicle_plug",(5,7,15),(post/2+5,-post/2-15,h-43),p["hardware"],2)
 for i,x in enumerate((-post/2-7,post/2+7)):
  cylinder(o,"anchor_bolt_%d"%i,1.6,1,(x,0,3.9),"stainless",20,.2)
 set_dynamic(o,component_rules={"fixed_parts":["ground_plate","pedestal_shaft","wallbox_carcass"],"regenerated_parts":["hanging_charge_cable"],"material_slots":{"housing":"painted_metal","pedestal":"metal","cable":"black_polymer_proxy"},"anchor_rules":{"electric_vehicle_equipment_unverified":True,"plug_not_operable":True}})
 return o
def install(register):
 p={"height":number("height",145,125,173,"Total charging pedestal equipment height"),"post_width":number("post_width",13,10,18,"Structural post width"),"housing":choice("lacquer_cream",("lacquer_cream","metal_dark","lacquer_sage"),"Wallbox outer body"),"post":choice("metal_dark",("metal_dark","stainless"),"Pedestal pole"),"hardware":choice("stainless",("stainless","metal_dark"),"Fixing/plug housing")}
 md={"bbox_cm":{"min":[-20,-30,0],"max":[30,30,145],"size":[50,60,145]},"mount":"floor","role":"infrastructure","clearance_cm":{"front":90,"side":65},"support_surfaces":[],"description":"Standalone non-functional EV wallbox display with cable loop, plug cradle and anchored metal pole. No electrical or charging claims."}
 register("charging_wallbox","pedestal",pedestal,p,md,[{"relation":"floor","description":"Vehicle charging spaces require certified electrical equipment and accessible mounting clearances."}],catalog_label_params=["height","housing","post_width"])
