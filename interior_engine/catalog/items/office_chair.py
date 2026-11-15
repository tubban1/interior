"""Ergonomic swivel chair: true five-star caster base, separate lumbar/back, arm supports."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line,soft
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def ergonomic(p):
 o=root("office_chair_ergonomic");w=p["width"];seat=p["seat_height"];back=p["back_height"];m=p["frame"];cloth=p["fabric"]
 cylinder(o,"swivel_column",4.2,seat-14,(0,0,(seat-14)/2+9),m,32,.6)
 # Explicit nested gas-lift spindle bridges the column to the under-seat mount:
 # the old column ended at seat-5cm and the cushion began at seat-3cm,
 # leaving a visible structural gap.
 cylinder(o,"pneumatic_upper_spindle",3.1,9.0,(0,0,seat-4.5),m,32,.5)
 cube(o,"seat_tilt_mount_plate",(19,17,3),(0,2,seat-2.5),m,.5)
 for i in range(5):
  a=math.tau*i/5;x=33*math.cos(a);y=33*math.sin(a)
  line(o,"five_star_spoke_%d"%i,[(0,0,9),(x,y,7)],22,m)
  caster=cylinder(o,"roller_caster_%d"%i,3.2,2.7,(x,y,3.4),"metal_dark",24,.5)
  caster.rotation_euler[0]=math.pi/2
  cube(o,"wheel_fork_%d"%i,(4,4,2.2),(x,y,7),m,.5)
 soft(o,"ergonomic_seat_pad",(w,52,10),(0,5,seat+2),cloth,3.3)
 soft(o,"curved_thoracic_back",(w-8,10,back*.72),(0,26,seat+back*.40),cloth,4)
 soft(o,"lumbar_support_separate",(w*.58,12,16),(0,19,seat+22),p["lumbar"],3)
 for x,side in ((-w/2+4,"left"),(w/2-4,"right")):
  cube(o,"arm_post_"+side,(4,5,24),(x,4,seat+15),m,1)
  soft(o,"padded_arm_rest_"+side,(6,27,4),(x,4,seat+29),cloth,1.4)
  line(o,"back_brace_"+side,[(x,22,seat+9),(x*.85,29,seat+back*.76)],14,m)
 # Horizontal control lever emerges from the under-seat mounting plate.
 line(o,"height_adjust_lever",[(w*.12,-3,seat-2),(w*.27,-7,seat-4)],6.5,"metal_dark")
 set_dynamic(o,support_surfaces=[{"name":"seat","kind":"seat","surface_height_cm":seat+7,"size_cm":[w-6,47],"center_cm":[0,5,seat+7],"max_load_kg":0}],component_rules={"fixed_parts":["swivel_column","pneumatic_upper_spindle","seat_tilt_mount_plate","ergonomic_seat_pad","curved_thoracic_back"],"repeat_modules":["five_star_spoke_%d"%i for i in range(5)],"material_slots":{"base":"metal","upholstery":"fabric","lumbar":"fabric"},"anchor_rules":{"ergonomic_standard_certification":False,"recline_animation_not_supported":True}})
 return o
def install(register):
 p={"width":number("width",60,53,70,"Office chair seat width"),"seat_height":number("seat_height",48,42,58,"Office seat above floor"),"back_height":number("back_height",69,60,87,"Ergonomic backrest rise"),"frame":choice("metal_dark",("metal_dark","stainless","brass"),"Five-star frame and arm supports"),"fabric":choice("sofa_fabric",("sofa_fabric","linen_oat","fabric_ink"),"Seat and mesh-like back"),"lumbar":choice("linen_oat",("linen_oat","fabric_clay"),"Lumbar pad contrast")}
 md={"bbox_cm":{"min":[-30,-33.385,0.2],"max":[36.2,33.385,100.682],"size":[66.2,66.77,100.482]},"mount":"floor","role":"workstations","clearance_cm":{"front":75,"side":55},"support_surfaces":[],"description":"Fully modeled ergonomic office chair with five-star caster foundation, reclining back proxy, adjustable-height pneumatic column, armrests and lumbar zone. Ergonomic safety ratings unverified."}
 register("office_chair","ergonomic",ergonomic,p,md,[{"relation":"floor","description":"Swivel desk chair needs leg clearance and independent load/roll test."}],catalog_label_params=["seat_height","back_height","fabric"])
