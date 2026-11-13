"""Single chaise longue with a true reclined head section and upholstered seat bolsters."""
import math
from interior_engine.catalog.modeling import root,cube,soft,line,tapered_leg
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def single(p):
 o=root("chaise_longue_single");l=p["length"];w=p["width"];seat=p["seat_height"];back=p["back_height"];cloth=p["fabric"];f=p["frame"]
 cube(o,"long_underframe",(w-9,l-8,8),(0,0,seat-11),f,2)
 soft(o,"elongated_seat",(w,l*.69,11),(0,l*.13,seat+2),cloth,3.5)
 head_y=-l*.32
 pillow=soft(o,"inclined_headrest",(w-4,l*.38,12),(0,head_y,seat+back*.35),cloth,4)
 pillow.rotation_euler[0]=math.radians(p["incline"])
 for side,s in (("left",-1),("right",1)):
  x=s*(w/2-4)
  line(o,"head_support_rail_"+side,[(x,-l*.44,seat-11),(x,-l*.48,seat+back*.73)],19,f)
  soft(o,"upholstered_side_bolster_"+side,(8,l*.52,11),(x,l*.02,seat+9),cloth,3)
 for i,x in enumerate((-w/2+9,w/2-9)):
  for j,y in enumerate((-l/2+12,l/2-12)):
   tapered_leg(o,"chassis_leg_%d_%d"%(i,j),4.6,3.0,seat-13,(x,y,(seat-13)/2),f)
 set_dynamic(o,support_surfaces=[{"name":"seat","kind":"seat","surface_height_cm":seat+7,"size_cm":[w-11,l*.6],"center_cm":[0,l*.1,seat+7],"max_load_kg":120}],component_rules={"fixed_parts":["long_underframe","elongated_seat","inclined_headrest"],"reposition_supports":["chassis_leg_0_0","chassis_leg_0_1","chassis_leg_1_0","chassis_leg_1_1"],"material_slots":{"upholstery":"fabric","frame":"wood"},"anchor_rules":{"lounger_recline_not_animated":True}})
 return o
def install(register):
 p={"length":number("length",179,165,203,"Lounger head-to-foot length"),"width":number("width",73,64,88,"Seat outside width"),"seat_height":number("seat_height",43,38,48,"Main seating platform"),"back_height":number("back_height",64,50,78,"Reclining head support rise"),"incline":number("incline",22,12,38,"Back incline geometric setting"),"fabric":choice("linen_oat",("linen_oat","sofa_fabric","fabric_clay"),"Full upholstery"),"frame":choice("walnut",("walnut","oak","dark_wood"),"Visible chaise rails and legs")}
 p["incline"]["unit"]="degrees"
 md={"bbox_cm":{"min":[-36.5,-89.5,0],"max":[36.5,89.5,95],"size":[73,179,95]},"mount":"floor","role":"seating","clearance_cm":{"front":90,"behind":50,"side":40},"support_surfaces":[],"description":"Long upholstered chaise lounge with separately angled headrest, four real fixed-section legs and side bolsters."}
 register("chaise_longue","single",single,p,md,[{"relation":"floor","description":"Requires full-length lounge footprint and head clearance."}],catalog_label_params=["length","width","fabric"])
