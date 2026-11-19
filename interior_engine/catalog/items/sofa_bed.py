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
BUTTON={"sofa_fabric":("#4A5943","#76846A"),"linen_oat":("#857159","#AC9A7E"),"fabric_clay":("#77412F","#9E6C52")}
# lighter tone for the inset rear cover panel (the reclined back faces away from the key light)
REAR={"sofa_fabric":("#7D8E73","#BCC9AF"),"linen_oat":("#BCA98C","#E3D3B7"),"fabric_clay":("#AA6751","#D8A184")}


def _weave(c,ramp=None,tag="weave"):
 """r15: chunky upholstery weave that survives the 1024 px glTF bake and reads at catalog scale:
 thread pitch ~8 mm (x0.3 frequency), a heathered slub mottle (Noise ~10 cm with fine octaves)
 mixed into the colour-ramp factor, and a deep thread bump."""
 import bpy
 key="sofa_bed_%s_%s_r15"%(c,tag)
 fresh=bpy.data.materials.get("Interior/"+key) is None
 m=material_variant(c,key,ramp=ramp)
 if fresh:
  nt=m.node_tree;ns=nt.nodes;lk=nt.links
  for n in list(ns):
   if n.type=="TEX_WAVE":n.inputs["Scale"].default_value*=.3
   if n.type=="BUMP":
    n.inputs["Strength"].default_value=.9;n.inputs["Distance"].default_value*=3.0
  cr=next((n for n in ns if n.type=="VALTORGB"),None)
  geo=next((n for n in ns if n.type=="NEW_GEOMETRY"),None)
  if cr is not None and geo is not None and cr.inputs["Fac"].links:
   src=cr.inputs["Fac"].links[0].from_socket
   hn=ns.new("ShaderNodeTexNoise");hn.inputs["Scale"].default_value=16.0
   hn.inputs["Detail"].default_value=6.0;hn.inputs["Roughness"].default_value=.62
   lk.new(geo.outputs["Position"],hn.inputs["Vector"])
   m1=ns.new("ShaderNodeMath");m1.operation="MULTIPLY_ADD"
   lk.new(src,m1.inputs[0]);m1.inputs[1].default_value=.72;m1.inputs[2].default_value=-.11
   m2=ns.new("ShaderNodeMath");m2.operation="MULTIPLY_ADD"
   lk.new(hn.outputs["Fac"],m2.inputs[0]);m2.inputs[1].default_value=.42
   lk.new(m1.outputs[0],m2.inputs[2])
   lk.new(m2.outputs[0],cr.inputs["Fac"])
 return key


def _btn(c):
 key="sofa_bed_%s_button_r13"%c
 material_variant(c,key,ramp=BUTTON.get(c,BUTTON["sofa_fabric"]))
 return key


def clickclack(p):
 # 2026-11-19 repair r15 (review: flat pale-green cloth with no weave; painted-on flat button
 # dots; dark slits between arms and back, arms read as separate slabs; rear cover a flat sheet
 # stuck on with a seam; no seam or fold detail suggesting a click-clack mattress):
 # - chunky heathered weave material (pitch ~8 mm, slub mottle, deep bump) that survives the bake;
 # - seat and back are real channel-quilted mattresses: a base mattress plus six rounded quilt
 #   channels (seat channels run front to back, back channels run up the back and stop under a
 #   plain top roll), so the deep grooves and continuous channels read as a fold-flat click-clack;
 # - domed buttons sunk into the channel grooves where the fabric is pulled in;
 # - the hinge gap between module and arm closed from 3 cm to 1 cm (hinge plates/disc/bolt kept in
 #   it, the bolt entering the arm), sewn piping framing each arm front;
 # - the separate rear cover sheet is gone: the back mattress rear is plain taut cloth of the
 #   same weave, continuous over the roundovers (no stuck-on panel, no seam line).
 o=root("sofa_bed_clickclack");w=p["width"];d=p["depth"];seat=p["seat_height"];a=math.radians(p["back_angle"]);f=p["frame"];c=p["fabric"]
 fab=_weave(c);btn=_btn(c)
 sa,ca=math.sin(a),math.cos(a)
 at=12.0;xi=w/2-at;g=1.0                # arm thickness, inner face of the arms, hinge gap
 zc0,zc1=16.0,seat-16.0                 # chassis bottom / top
 sd=d*.62;yf=-d/2;sr=yf+sd              # seat depth, front, rear
 yr=sr+16.0                             # chassis rear
 # ---- legs and full-width box chassis
 for i,x in enumerate((-(w/2-7),0.0,w/2-7)):
  for j,y in enumerate((yf+8,sr+12)):
   cube(o,"leg_%d_%d"%(i,j),(5.5,5.5,zc0+.5),(x,y,(zc0+.5)/2),f,3)
 cube(o,"box_chassis",(w,yr-(yf+2),zc1-zc0),(0,(yf+2+yr)/2,(zc0+zc1)/2),f,4)
 # ---- seat mattress: base mattress resting on (1 cm into) the chassis + six quilt channels
 sw=2*(xi-g);zs0=zc1-1;ch=8.0;zt=seat-5.0;n=6;cw=(sw-.6)/n
 soft(o,"front_sleep_seat",(sw,sd,zt-zs0),(0,yf+sd/2,(zs0+zt)/2),fab,5)
 for k in range(n):
  x=-sw/2+.3+cw*(k+.5)
  soft(o,"seat_quilt_channel_%d"%k,(cw+.3,sd-.6,ch),(x,yf+sd/2,seat-ch/2),fab,3)
 grooves=[-sw/2+.3+cw*k for k in range(1,n)]
 # ---- back mattress: lower front edge seated in the chassis just behind the seat
 t=16.0;L=d*.64;by,bz=sr-3,zc1-2
 cy=by+t/2*ca+L/2*sa;cz=bz-t/2*sa+L/2*ca
 back=soft(o,"click_clack_back",(sw,t,L),(0,cy,cz),fab,5);back.rotation_euler[0]=-a
 def on_back(lx,ly,lz):return (lx,cy+ly*ca+lz*sa,cz-ly*sa+lz*ca)
 bp0,bp1=-L/2+14,L/2-5.5;bf=2.5         # back channels: lower/upper end, forward protrusion
 for k in range(n):
  x=-sw/2+.3+cw*(k+.5)
  q=soft(o,"back_quilt_channel_%d"%k,(cw+.3,ch,bp1-bp0),on_back(x,-t/2-bf+ch/2,(bp0+bp1)/2),fab,3)
  q.rotation_euler[0]=-a
 # ---- click-clack hinge on each end in the 1 cm gap (chassis plate, back plate, ratchet disc, bolt)
 lzp=-L/2+10;P=on_back(0,0,lzp)
 for side,s in (("left",-1),("right",1)):
  cube(o,"hinge_chassis_plate_"+side,(.6,18,6.2),(s*(sw/2+.55),P[1]-6.8,zc1+2.9),p["hinge"],1)
  bp=cube(o,"hinge_back_plate_"+side,(.6,5,20),on_back(s*(sw/2+.15),0,lzp+8),p["hinge"],1);bp.rotation_euler[0]=-a
  h=cylinder(o,"hinge_ratchet_disc_"+side,2.6,.9,(s*(sw/2+.5),P[1],P[2]),p["hinge"],32,1.5);h.rotation_euler[1]=Q
  bt=cylinder(o,"hinge_pivot_bolt_"+side,.9,1.6,(s*(sw/2+.6),P[1],P[2]),"stainless",20,.6);bt.rotation_euler[1]=Q
 # ---- upholstered arms sitting on the chassis ends, front framed by sewn piping
 ya0,ya1=yf+1,yr+3;za0=zc1-.5;za1=seat+17
 for x,side in ((-(w/2-at/2),"left"),(w/2-at/2,"right")):
  soft(o,"soft_side_arm_"+side,(at,ya1-ya0,za1-za0),(x,(ya0+ya1)/2,(za0+za1)/2),fab,4)
  hx,yp,z0,z1=at/2-3.2,ya0-.12,za0+3.2,za1-3.2
  line(o,"arm_front_piping_"+side,[(x-hx,yp,z0),(x+hx,yp,z0),(x+hx,yp,z1),(x-hx,yp,z1),(x-hx,yp,z0)],4,btn)
 # ---- domed tufting buttons sunk into the channel grooves
 for r,y in enumerate((yf+sd*.30,yf+sd*.68)):
  for k,x in enumerate(grooves):
   cylinder(o,"seat_tuft_%d_%d"%(r,k),1.5,1.4,(x,y,seat-1.6),btn,24,5)
 for r,lz in enumerate((-L*.06,L*.24)):
  for k,x in enumerate(grooves):
   b=cylinder(o,"back_tuft_%d_%d"%(r,k),1.5,1.4,on_back(x,-t/2-bf+1.6,lz),btn,24,5)
   b.rotation_euler[0]=Q-a
 # ---- sewn welts: seat front and back top roll (the back's rear face is plain taut cloth)
 zw=(zs0+zt)/2
 line(o,"seat_border_welt",[(-sw/2+5,yf-.15,zw),(sw/2-5,yf-.15,zw)],4,btn)
 line(o,"back_border_welt",[on_back(-sw/2+5,-t/2-.1,L/2-4.5),on_back(sw/2-5,-t/2-.1,L/2-4.5)],4,btn)
 set_dynamic(o,support_surfaces=[{"name":"seat","kind":"seat","surface_height_cm":seat,"size_cm":[sw-8,sd-8],"center_cm":[0,yf+sd/2-2,seat],"max_load_kg":170}],component_rules={"fixed_parts":["box_chassis","front_sleep_seat","click_clack_back"],"reposition_supports":["hinge_ratchet_disc_left","hinge_ratchet_disc_right"],"material_slots":{"upholstery":"fabric","chassis":"wood","hinges":"metal"},"anchor_rules":{"folding_mechanism_not_certified":True}})
 return o
def install(register):
 p={"width":number("width",185,155,215,"Full sofa-bed outside width"),"depth":number("depth",94,85,108,"Seat and back assembly depth"),"seat_height":number("seat_height",43,40,49,"Sofa seat deck height"),"back_angle":number("back_angle",17,5,45,"Static back recline from vertical"),"frame":choice("walnut",("walnut","oak","dark_wood"),"Box chassis"),"fabric":choice("sofa_fabric",("sofa_fabric","linen_oat","fabric_clay"),"Independent soft modules"),"hinge":choice("metal_dark",("metal_dark","stainless"),"Clickclack hinge metal")}
 p["back_angle"]["unit"]="degrees"
 # bbox measured analytically at the defaults (r13): seat front welt y=-47.55, back top rounded
 # corner (5 cm roundover, 5 segments, vertex nearest the 17 deg normal) at y=39.926 / z=81.287,
 # chassis and arms at x=+-92.5.
 md={"bbox_cm":{"min":[-92.5,-47.55,0],"max":[92.5,39.926,81.287],"size":[185,87.476,81.287]},"mount":"floor","role":"sleeping","clearance_cm":{"front":110,"behind":75,"side":50},"support_surfaces":[],"description":"Reclining sofa bed with two independent upholstered modules, frame, real side hinge pins and soft arms. Geometry illustrates click-clack folding positions."}
 register("sofa_bed","clickclack",clickclack,p,md,[{"relation":"floor","description":"Requires substantial front and rear clearance when converted for sleeping."}],catalog_label_params=["width","back_angle","fabric"])
