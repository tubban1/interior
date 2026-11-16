"""Single chaise longue with a true reclined head section and upholstered seat bolsters."""
import math
from interior_engine.catalog.modeling import root,cube,soft,line,tapered_leg
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def single(p):
 o=root("chaise_longue_single");l=p["length"];w=p["width"];seat=p["seat_height"];back=p["back_height"];cloth=p["fabric"];f=p["frame"]
 angle=math.radians(p["incline"])
 head_run=max(l*.31,min(l*.45,back*.96))
 join_y=-l/2+head_run
 seat_run=l/2-join_y+1.1
 seat_center=l/2-seat_run/2
 cube(o,"long_underframe",(w-9,l-8,8),(0,0,seat-11),f,2)
 cube(o,"seat_deck",(w-7,seat_run-2,4),(0,seat_center,seat-5.25),f,1)
 soft(o,"elongated_seat",(w,seat_run,10),(0,seat_center,seat+1.3),cloth,3.2)
 pad_half=5
 projected=(head_run+1.8)-2*pad_half*math.sin(angle)
 pad_len=projected/math.cos(angle)
 centre_y=-l/2+head_run/2+.3
 centre_z=seat+1.3+pad_len*.5*math.sin(angle)
 pillow=soft(o,"inclined_headrest",(w-3,pad_len,2*pad_half),(0,centre_y,centre_z),cloth,3.2)
 pillow.rotation_euler[0]=-angle
 # The cradle follows the underside of the pad; the struts terminate in the cradle.
 normal_y,normal_z=math.sin(angle),math.cos(angle)
 cradle_y=centre_y-(pad_half+1.1)*normal_y
 cradle_z=centre_z-(pad_half+1.1)*normal_z
 cradle=cube(o,"inclined_upholstery_cradle",(w-10,pad_len*.91,3.4),(0,cradle_y,cradle_z),f,1.1)
 cradle.rotation_euler[0]=-angle
 for side,s in (("left",-1),("right",1)):
  x=s*(w/2-10)
  top_y=cradle_y-pad_len*.3*math.cos(angle)
  top_z=cradle_z+pad_len*.3*math.sin(angle)
  line(o,"head_support_rail_"+side,[(x,top_y+7,seat-10),(x,top_y,top_z)],17,f)
  soft(o,"upholstered_side_bolster_"+side,(7,seat_run*.70,8),(s*(w/2-4),seat_center,seat+6.7),cloth,2.5)
 for i,x in enumerate((-w/2+9,w/2-9)):
  for j,y in enumerate((-l/2+12,l/2-12)):
   tapered_leg(o,"chassis_leg_%d_%d"%(i,j),4.6,3.0,seat-13,(x,y,(seat-13)/2),f)
 set_dynamic(o,support_surfaces=[{"name":"seat","kind":"seat","surface_height_cm":seat+7,"size_cm":[w-11,l*.6],"center_cm":[0,l*.1,seat+7],"max_load_kg":120}],component_rules={"fixed_parts":["long_underframe","seat_deck","elongated_seat","inclined_headrest","inclined_upholstery_cradle"],"reposition_supports":["chassis_leg_0_0","chassis_leg_0_1","chassis_leg_1_0","chassis_leg_1_1"],"material_slots":{"upholstery":"fabric","frame":"wood"},"anchor_rules":{"lounger_recline_not_animated":True}})
 return o
def install(register):
 p={"length":number("length",179,165,203,"Lounger head-to-foot length"),"width":number("width",73,64,88,"Seat outside width"),"seat_height":number("seat_height",43,38,48,"Main seating platform"),"back_height":number("back_height",64,50,78,"Reclining head support rise"),"incline":number("incline",22,12,38,"Back incline geometric setting"),"fabric":choice("linen_oat",("linen_oat","sofa_fabric","fabric_clay"),"Full upholstery"),"frame":choice("walnut",("walnut","oak","dark_wood"),"Visible chaise rails and legs")}
 p["incline"]["unit"]="degrees"
 md={"bbox_cm":{"min":[-36.5,-89.5,0],"max":[36.5,89.5,95],"size":[73,179,95]},"mount":"floor","role":"seating","clearance_cm":{"front":90,"behind":50,"side":40},"support_surfaces":[],"description":"Long upholstered chaise lounge with separately angled headrest, four real fixed-section legs and side bolsters."}
 register("chaise_longue","single",single,p,md,[{"relation":"floor","description":"Requires full-length lounge footprint and head clearance."}],catalog_label_params=["length","width","fabric"])
