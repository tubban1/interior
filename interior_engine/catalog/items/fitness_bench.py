"""Adjustable exercise bench with back and seat pads on real steel braces and pivot axes."""
import math
from interior_engine.catalog.modeling import root,cube,soft,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def adjustable(p):
 o=root("fitness_bench_adjustable");l=p["length"];w=p["width"];h=p["height"];angle=math.radians(p["recline_deg"]);f=p["metal"];cloth=p["padding"]
 for y,n in ((-l*.34,"front"),(l*.34,"rear")):
  cube(o,"standing_foot_"+n,(w+20,8,5),(0,y,2.5),f,1.2)
 cube(o,"main_lengthwise_frame",(8,l-20,7),(0,0,h-11),f,1.4)
 for sy,y in ((-1,-l*.30),(1,l*.30)):
  cube(o,"vertical_support_"+str(sy),(6,6,h-11),(0,y,(h-11)/2+5),f,1)
 soft(o,"flat_fitness_seat",(w,l*.32,9),(0,l*.29,h-4.5),cloth,3)
 back=soft(o,"inclined_long_back",(w,l*.63,9),(0,-l*.16,h+12),cloth,3)
 back.rotation_euler[0]=angle
 for s,side in ((-1,"left"),(1,"right")):
  x=s*(w/2-2)
  cylinder(o,"recline_hinge_"+side,2.5,5,(x,0,h-8),"stainless",24,.5)
  line(o,"back_angle_brace_"+side,[(x,-l*.23,h-13),(x,-l*.48,h+16)],17,f)
 for i in range(3):
  y=-l*.36+i*l*.20
  cube(o,"ladder_adjustment_stop_%d"%i,(10,3.5,3),(0,y,h-18),f,.5)
 set_dynamic(o,support_surfaces=[{"name":"weight_bench","kind":"seat","surface_height_cm":h,"size_cm":[w-5,l-15],"center_cm":[0,0,h],"max_load_kg":0}],component_rules={"fixed_parts":["main_lengthwise_frame","flat_fitness_seat","inclined_long_back"],"repeat_modules":["ladder_adjustment_stop_%d"%i for i in range(3)],"material_slots":{"chassis":"metal","pads":"fabric"},"anchor_rules":{"fitness_load_safety_certification":False}})
 return o
def install(register):
 p={"length":number("length",128,112,150,"Full exercise bench length"),"width":number("width",34,30,43,"Workout pad width"),"height":number("height",46,42,54,"Seat working height"),"recline_deg":number("recline_deg",22,0,55,"Back rest angle setting"),"metal":choice("metal_dark",("metal_dark","stainless"),"Structural tube finish"),"padding":choice("fabric_ink",("fabric_ink","fabric_clay","sofa_fabric"),"Separate fitness cushion")}
 p["recline_deg"]["unit"]="degrees"
 md={"bbox_cm":{"min":[-27,-64,0],"max":[27,64,86],"size":[54,128,86]},"mount":"floor","role":"workstations","clearance_cm":{"front":90,"behind":75,"side":70},"support_surfaces":[],"description":"Fixed geometry adjustable back workout bench with reclining upholstery, chassis, pivots and ladder adjustment stops. Gym loading must be independently certified."}
 register("fitness_bench","adjustable",adjustable,p,md,[{"relation":"floor","description":"Exercise requires unoccupied surrounding space and engineer-approved equipment rating."}],catalog_label_params=["length","recline_deg","padding"])
