"""Click-clack two-seat sleeper: two articulating cushion sections and real hinges."""
import math
from interior_engine.catalog.modeling import root,cube,soft,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def clickclack(p):
 o=root("sofa_bed_clickclack");w=p["width"];d=p["depth"];seat=p["seat_height"];angle=math.radians(p["back_angle"]);f=p["frame"];c=p["fabric"]
 cube(o,"box_chassis",(w-10,d-14,14),(0,0,seat-13),f,2)
 soft(o,"front_sleep_seat",(w-8,d*.51,13),(0,-d*.20,seat+2),c,3)
 rear_h=d*.68
 # segmented articulated tilted back; webbing/hinge remain rigid.
 y0=d*.14;z0=seat+4
 back_y=y0+rear_h*.50*math.sin(angle)
 back_z=z0+rear_h*.50*math.cos(angle)
 panel=soft(o,"click_clack_back",(w-8,rear_h,12),(0,back_y,back_z),c,3)
 panel.rotation_euler[0]=angle
 for side,s in (("left",-1),("right",1)):
  x=s*(w/2-6)
  cylinder(o,"hinge_axle_"+side,3.5,5,(x,y0,z0),p["hinge"],24,.5)
  cube(o,"hinge_stop_"+side,(6,7,6),(x,y0,seat-2),f,.8)
 for i,x in enumerate((-w*.31,w*.31)):
  for j,y in enumerate((-d*.35,d*.35)):
   cube(o,"leg_%d_%d"%(i,j),(4.5,4.5,seat-20),(x,y,(seat-20)/2),f,1.4)
 for x,side in ((-w/2+3,"left"),(w/2-3,"right")):
  soft(o,"soft_side_arm_"+side,(6,d-15,19),(x,-2,seat+10),c,3)
 set_dynamic(o,support_surfaces=[{"name":"seat","kind":"seat","surface_height_cm":seat+8,"size_cm":[w-18,d*.47],"center_cm":[0,-d*.20,seat+8],"max_load_kg":170}],component_rules={"fixed_parts":["box_chassis","front_sleep_seat","click_clack_back"],"reposition_supports":["hinge_axle_left","hinge_axle_right"],"material_slots":{"upholstery":"fabric","chassis":"wood","hinges":"metal"},"anchor_rules":{"folding_mechanism_not_certified":True}})
 return o
def install(register):
 p={"width":number("width",185,155,215,"Full sofa-bed outside width"),"depth":number("depth",94,85,108,"Seat and back assembly depth"),"seat_height":number("seat_height",43,40,49,"Sofa seat deck height"),"back_angle":number("back_angle",17,5,45,"Static back recline from vertical"),"frame":choice("walnut",("walnut","oak","dark_wood"),"Box chassis"),"fabric":choice("sofa_fabric",("sofa_fabric","linen_oat","fabric_clay"),"Independent soft modules"),"hinge":choice("metal_dark",("metal_dark","stainless"),"Clickclack hinge metal")}
 p["back_angle"]["unit"]="degrees"
 md={"bbox_cm":{"min":[-92.5,-48,0],"max":[92.5,80,110],"size":[185,128,110]},"mount":"floor","role":"sleeping","clearance_cm":{"front":110,"behind":75,"side":50},"support_surfaces":[],"description":"Reclining sofa bed with two independent upholstered modules, frame, real side hinge pins and soft arms. Geometry illustrates click-clack folding positions."}
 register("sofa_bed","clickclack",clickclack,p,md,[{"relation":"floor","description":"Requires substantial front and rear clearance when converted for sleeping."}],catalog_label_params=["width","back_angle","fabric"])
