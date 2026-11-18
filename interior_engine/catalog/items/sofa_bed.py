"""Click-clack two-seat sleeper in sofa position: a wooden box chassis on four square legs, a
tufted seat mattress lying on the chassis, a tufted back mattress whose lower end is seated in
the chassis at the hinge line and reclines at back_angle, and two upholstered arms bolted to
the chassis ends. Folding the back flat (back_angle -> 90) gives the bed.

2026-11-18 repair r11 (review: back tilted and hovering above the seat on tiny hinge blocks;
arms floating as separate panels with gaps; flat untextured slabs; thin stick legs; arms not
connected): the back now starts inside the chassis directly behind the seat and leans back
from there, with hinge axles between back and arms; the arms are full-height upholstered blocks
overlapping the chassis ends; seat and back carry button tufting and a sewn border welt in a
Form-local coarser-weave version of the chosen fabric; the legs are square tapered-look posts.
"""
import math
from interior_engine.catalog.modeling import root,cube,soft,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items.tableware import material_variant

Q=math.pi/2
BUTTON={"sofa_fabric":("#56664E","#879579"),"linen_oat":("#917D66","#B8A68B"),"fabric_clay":("#834A39","#AA785E")}


def _weave(c):
 """Coarser, deeper upholstery weave (thread pitch x1.6, bump x1.5) so it reads at sofa scale."""
 import bpy
 key="sofa_bed_%s_weave_r11"%c
 fresh=bpy.data.materials.get("Interior/"+key) is None
 m=material_variant(c,key)
 if fresh:
  for n in m.node_tree.nodes:
   if n.type=="TEX_WAVE":n.inputs["Scale"].default_value*=.62
   if n.type=="BUMP":n.inputs["Strength"].default_value=min(1.0,n.inputs["Strength"].default_value*1.5)
 return key


def _btn(c):
 key="sofa_bed_%s_button_r11"%c
 material_variant(c,key,ramp=BUTTON.get(c,BUTTON["sofa_fabric"]))
 return key


def clickclack(p):
 o=root("sofa_bed_clickclack");w=p["width"];d=p["depth"];seat=p["seat_height"];a=math.radians(p["back_angle"]);f=p["frame"];c=p["fabric"]
 fab=_weave(c);btn=_btn(c)
 sa,ca=math.sin(a),math.cos(a)
 at=12.0;xi=w/2-at                      # arm thickness, inner face of the arms
 zc0,zc1=16.0,seat-12.0                 # chassis bottom / top
 sd=d*.62;yf=-d/2;sr=yf+sd              # seat depth, front, rear
 yr=sr+16.0                             # chassis rear
 # ---- legs and box chassis (its ends run 1 cm into the arms)
 for i,x in enumerate((-(xi-4),xi-4)):
  for j,y in enumerate((yf+8,sr+12)):
   cube(o,"leg_%d_%d"%(i,j),(5.5,5.5,zc0+.5),(x,y,(zc0+.5)/2),f,3)
 cube(o,"box_chassis",(2*xi+2,yr-(yf+2),zc1-zc0),(0,(yf+2+yr)/2,(zc0+zc1)/2),f,4)
 # ---- seat mattress resting on (1 cm into) the chassis
 sw=2*xi-1;zs0=zc1-1
 soft(o,"front_sleep_seat",(sw,sd,seat-zs0),(0,yf+sd/2,(zs0+seat)/2),fab,3.5)
 # ---- back mattress: lower front edge seated in the chassis just behind the seat
 t=13.0;L=d*.64;by,bz=sr-3,zc1-2
 cy=by+t/2*ca+L/2*sa;cz=bz-t/2*sa+L/2*ca
 back=soft(o,"click_clack_back",(sw,t,L),(0,cy,cz),fab,3.5);back.rotation_euler[0]=-a
 def on_back(lx,ly,lz):return (lx,cy+ly*ca+lz*sa,cz-ly*sa+lz*ca)
 # ---- hinge axles in the gap between back and arms, on the chassis top
 for side,s in (("left",-1),("right",1)):
  h=cylinder(o,"hinge_axle_"+side,2.0,1.0,(s*(xi-.25),by+t/2*ca,zc1),p["hinge"],32,1.5)
  h.rotation_euler[1]=Q
 # ---- upholstered arms bolted to the chassis ends
 ya0,ya1=yf+1,yr+3
 for x,side in ((-(w/2-at/2),"left"),(w/2-at/2,"right")):
  soft(o,"soft_side_arm_"+side,(at,ya1-ya0,seat+17-zc0),(x,(ya0+ya1)/2,(zc0+seat+17)/2),fab,4)
 # ---- tufting buttons and border welts
 cols=[(k-3)*sw/7.4 for k in range(7)]
 for r,y in enumerate((yf+sd*.32,yf+sd*.70)):
  for k,x in enumerate(cols):
   cylinder(o,"seat_tuft_%d_%d"%(r,k),1.0,.8,(x,y,seat-.25),btn,24,1.5)
 for r,lz in enumerate((-L*.10,L*.22)):
  for k,x in enumerate(cols):
   b=cylinder(o,"back_tuft_%d_%d"%(r,k),1.0,.8,on_back(x,-t/2+.25,lz),btn,24,1.5)
   b.rotation_euler[0]=Q-a
 zw=(zs0+seat)/2
 line(o,"seat_border_welt",[(-sw/2+4,yf-.15,zw),(sw/2-4,yf-.15,zw)],4,btn)
 line(o,"back_border_welt",[on_back(-sw/2+4,-t/2-.15,L/2-7),on_back(sw/2-4,-t/2-.15,L/2-7)],4,btn)
 set_dynamic(o,support_surfaces=[{"name":"seat","kind":"seat","surface_height_cm":seat,"size_cm":[sw-8,sd-8],"center_cm":[0,yf+sd/2-2,seat],"max_load_kg":170}],component_rules={"fixed_parts":["box_chassis","front_sleep_seat","click_clack_back"],"reposition_supports":["hinge_axle_left","hinge_axle_right"],"material_slots":{"upholstery":"fabric","chassis":"wood","hinges":"metal"},"anchor_rules":{"folding_mechanism_not_certified":True}})
 return o
def install(register):
 p={"width":number("width",185,155,215,"Full sofa-bed outside width"),"depth":number("depth",94,85,108,"Seat and back assembly depth"),"seat_height":number("seat_height",43,40,49,"Sofa seat deck height"),"back_angle":number("back_angle",17,5,45,"Static back recline from vertical"),"frame":choice("walnut",("walnut","oak","dark_wood"),"Box chassis"),"fabric":choice("sofa_fabric",("sofa_fabric","linen_oat","fabric_clay"),"Independent soft modules"),"hinge":choice("metal_dark",("metal_dark","stainless"),"Clickclack hinge metal")}
 p["back_angle"]["unit"]="degrees"
 # bbox measured analytically at the defaults: seat front welt y=-47.55, back top rounded corner
 # (3.5 cm roundover) at y=37.43 / z=85.66, arms at x=+-92.5.
 md={"bbox_cm":{"min":[-92.5,-47.55,0],"max":[92.5,37.43,85.66],"size":[185,84.98,85.66]},"mount":"floor","role":"sleeping","clearance_cm":{"front":110,"behind":75,"side":50},"support_surfaces":[],"description":"Reclining sofa bed with two independent upholstered modules, frame, real side hinge pins and soft arms. Geometry illustrates click-clack folding positions."}
 register("sofa_bed","clickclack",clickclack,p,md,[{"relation":"floor","description":"Requires substantial front and rear clearance when converted for sleeping."}],catalog_label_params=["width","back_angle","fabric"])
