"""Low folding lounge floor chair: hinged reclining back, padded seat and fixed-width pivots."""
import math
from interior_engine.catalog.modeling import root,cube,soft,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def foldable(p):
 o=root("floor_chair_foldable");w=p["width"];d=p["depth"];b=p["back_height"];ang=math.radians(p["recline_deg"]);f=p["frame"];c=p["fabric"]
 cube(o,"low_floor_runners",(w-5,d,2.4),(0,0,1.2),f,2)
 soft(o,"seat_pad",(w,d-8,9),(0,2,6.8),c,2)
 base=-d/2+6;z0=8
 # Recline back is actual inclined set of curves plus a distinct cushioned panel.
 for side,s in (("left",-1),("right",1)):
  x=s*(w/2-3)
  line(o,"inclined_back_rail_"+side,[(x,base,z0),(x,base-b*math.sin(ang),z0+b*math.cos(ang))],16,f)
  cylinder(o,"hinge_pin_"+side,2.6,4.5,(x,base,z0),p["hardware"],24,.7)
 for i in range(3):
  u=(i+1)/4;xx=0
  yy=base-b*.80*u*math.sin(ang); zz=z0+b*.80*u*math.cos(ang)
  cube(o,"back_cushion_segment_%d"%i,(w-7,9,12),(xx,yy,zz),c,2.2)
 for side,s in (("left",-1),("right",1)):
  cube(o,"recline_stop_"+side,(5,7,4),(s*(w/2-4),base-3,4),f,1.0)
 set_dynamic(o,component_rules={"fixed_parts":["low_floor_runners","seat_pad"],"reposition_supports":["hinge_pin_left","hinge_pin_right"],"repeat_modules":["back_cushion_segment_%d"%i for i in range(3)],"material_slots":{"upholstery":"fabric","rails":"wood","hinges":"metal"},"anchor_rules":{"fold_joint_motion_not_browser_animated":True}})
 return o
def install(register):
 p={"width":number("width",63,53,74,"Floor-chair outside seat width"),"depth":number("depth",64,58,75,"Floor seat depth"),"back_height":number("back_height",70,58,85,"Back rest inclined length"),"recline_deg":number("recline_deg",23,12,34,"Recline from vertical in degrees (source unit overridden below)"),"frame":choice("oak",("oak","walnut","dark_wood"),"Wood side support"),"fabric":choice("linen_oat",("linen_oat","sofa_fabric","fabric_clay"),"Back/seat upholstery"),"hardware":choice("brass",("brass","stainless","metal_dark"),"Hinge pins")}
 p["recline_deg"]["unit"]="degrees"
 md={"bbox_cm":{"min":[-31.5,-55,0],"max":[31.5,35,74],"size":[63,90,74]},"mount":"floor","role":"seating","clearance_cm":{"front":65,"behind":45},"support_surfaces":[],"description":"Foldable Japanese floor chair geometry with supported angled back, separate padded regions and two physical hinge pins; static angle parameter, not animated mechanism."}
 register("floor_chair","foldable",foldable,p,md,[{"relation":"floor","description":"Allow open floor space behind adjustable back and front access."}],catalog_label_params=["width","recline_deg","fabric"])
