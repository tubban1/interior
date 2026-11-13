"""Freestanding suspended hammock chair with tripod support, hanging ropes and cloth sling."""
import math
from interior_engine.catalog.modeling import root,cylinder,line,soft
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def stand(p):
 o=root("hammock_chair_stand");w=p["width"];h=p["height"];leg=p["span"];m=p["frame"];fabric=p["fabric"]
 for i in range(3):
  a=math.tau*i/3
  x=leg/2*math.cos(a);y=leg/2*math.sin(a)
  line(o,"angled_tripod_leg_%d"%i,[(x,y,0),(x*.30,y*.30,h-18),(0,0,h-6)],34,m)
  cylinder(o,"floor_grip_%d"%i,3.5,2,(x,y,1),"metal_dark",24,.5)
 cylinder(o,"top_suspension_eye",4.5,4,(0,0,h-4),"stainless",24,.5)
 y=w*.13
 for i,x in enumerate((-w*.35,w*.35)):
  line(o,"suspension_rope_%d"%i,[(0,0,h-6),(x,-y,h*.55)],7,p["rope"])
 line(o,"wooden_spreader",[(-w*.44,-y,h*.55),(w*.44,-y,h*.55)],23,"walnut")
 soft(o,"curved_seat_sling",(w*.78,w*.7,14),(0,-w*.12,h*.37),fabric,round_cm=5)
 soft(o,"hammock_back_sling",(w*.70,12,h*.25),(0,w*.13,h*.48),fabric,round_cm=4)
 for side,x in (("left",-w*.34),("right",w*.34)):
  line(o,"side_fabric_tension_"+side,[(x,-w*.32,h*.34),(x,-y,h*.55)],4,p["rope"])
 set_dynamic(o,component_rules={"fixed_parts":["top_suspension_eye","wooden_spreader"],"repeat_modules":["angled_tripod_leg_%d"%i for i in range(3)],"material_slots":{"stand":"metal_or_wood","sling":"fabric","ropes":"rope"},"anchor_rules":{"occupant_load_test_required":True,"swivel_not_animated":True}})
 return o
def install(register):
 p={"width":number("width",95,80,118,"Hammock seat occupied width"),"height":number("height",192,170,215,"Tripod overall height"),"span":number("span",165,145,195,"Tripod ground footprint across"),"frame":choice("metal_dark",("metal_dark","stainless","brass"),"Standalone mast material"),"fabric":choice("sofa_fabric",("sofa_fabric","linen_oat","fabric_clay"),"Suspended sling"),"rope":choice("linen_oat",("linen_oat","fabric_ink"),"Rope approximation")}
 md={"bbox_cm":{"min":[-84,-84,0],"max":[84,84,192],"size":[168,168,192]},"mount":"floor","role":"seating","clearance_cm":{"perimeter":85},"support_surfaces":[],"description":"Independent three-leg hanging chair with ropes, spreader and curved upholstered sling. Structural safety load must be tested by real manufacturer."}
 register("hammock_chair","stand",stand,p,md,[{"relation":"floor","description":"Dedicated level space and large swing clearance; this 3D design is non-load-rated."}],catalog_label_params=["height","width","fabric"])
