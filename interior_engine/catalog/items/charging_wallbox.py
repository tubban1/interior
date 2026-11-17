"""Freestanding EV charger pedestal with control face, physical cable loop and plug cradle."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line,soft
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items.carafe import _catmull
def pedestal(p):
 o=root("charging_wallbox_pedestal");h=p["height"];post=p["post_width"];body=p["housing"]
 cube(o,"ground_plate",(post+18,post+22,3.5),(0,0,1.75),"metal_dark",1.4)
 cube(o,"pedestal_shaft",(post,post,h-21),(0,0,(h-21)/2+3.5),p["post"],1.5)
 # 2026-11-17 repair (box only overlapped the post by 2 cm): the housing now sits ON the post.
 # The shaft runs up inside the housing (its rear face flush with the post back), a collar
 # closes the joint and the front fascia carries a bevelled display, holster and cable.
 by=-post/2-3.5;bf=by-10  # housing centre / front face
 cube(o,"wallbox_carcass",(32,20+post-6,43),(0,by+(post-6)/2,h-25),body,6)
 cube(o,"shaft_collar",(post+5,post+5,4),(0,0,h-48),p["post"],1.2)
 cube(o,"front_fascia_frame",(26,1.2,30),(0,bf-.5,h-21),"metal_dark",3)
 cube(o,"touch_display_black",(20,1.0,13),(0,bf-1.4,h-17),"metal_dark",1)
 cube(o,"status_display",(14,.6,3),(0,bf-2.0,h-12.5),"glass_opal",.3)
 for i in range(3):
  cylinder(o,"status_led_%d"%i,.6,.6,(-4+i*4,bf-1.9,h-29),"glass_opal",16,.1).rotation_euler[0]=math.pi/2
 # Holster on the right flank: the plug docks into it, the cable leaves the housing underside.
 cube(o,"plug_holster",(5,9,12),(16+2.5,by,h-30),"metal_dark",1.5)
 cube(o,"electric_vehicle_plug",(4.4,6.4,14),(16+2.6,by,h-27),p["hardware"],2)
 path=[(10,by,h-46.5),(11,by-1,h-62),(16,by-2,h-80),(24,by-2,h-82),(28,by-1,h-68),(25,by,h-48),(19,by,h-37)]
 line(o,"hanging_charge_cable",_catmull(path,8),9,"cable_dark")  # smooth drooping loop
 for i,x in enumerate((-post/2-7,post/2+7)):
  cylinder(o,"anchor_bolt_%d"%i,1.6,1,(x,0,3.9),"stainless",20,.2)
 set_dynamic(o,component_rules={"fixed_parts":["ground_plate","pedestal_shaft","shaft_collar","wallbox_carcass"],"regenerated_parts":["hanging_charge_cable"],"material_slots":{"housing":"painted_metal","pedestal":"metal","cable":"black_polymer_proxy"},"anchor_rules":{"electric_vehicle_equipment_unverified":True,"plug_not_operable":True}})
 return o
def install(register):
 p={"height":number("height",145,125,173,"Total charging pedestal equipment height"),"post_width":number("post_width",13,10,18,"Structural post width"),"housing":choice("lacquer_cream",("lacquer_cream","metal_dark","lacquer_sage"),"Wallbox outer body"),"post":choice("metal_dark",("metal_dark","stainless"),"Pedestal pole"),"hardware":choice("stainless",("stainless","metal_dark"),"Fixing/plug housing")}
 md={"bbox_cm":{"min":[-16,-18,0],"max":[30,18,145],"size":[46,36,145]},"mount":"floor","role":"infrastructure","clearance_cm":{"front":90,"side":65},"support_surfaces":[],"description":"Standalone non-functional EV wallbox display with cable loop, plug cradle and anchored metal pole. No electrical or charging claims."}
 register("charging_wallbox","pedestal",pedestal,p,md,[{"relation":"floor","description":"Vehicle charging spaces require certified electrical equipment and accessible mounting clearances."}],catalog_label_params=["height","housing","post_width"])
