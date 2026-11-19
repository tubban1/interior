"""Low folding lounge floor chair: hinged reclining back, padded seat and fixed-width pivots."""
import math
from interior_engine.catalog.modeling import root,cube,soft,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic


def _rrect(cx,cy,hx,hy,r,steps=4):
 """Closed rounded-rectangle loop (2D), first point repeated at the end."""
 pts=[]
 for (sx,sy,a0) in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
  ox=cx+sx*(hx-r);oy=cy+sy*(hy-r)
  for k in range(steps+1):
   a=math.radians(a0+90*k/steps);pts.append((ox+r*math.cos(a),oy+r*math.sin(a)))
 return pts+[pts[0]]


def foldable(p):
 # Round-10 repair (zaisu construction, sitter faces -Y like every other chair, back at +Y):
 # a low wooden tray (two side runners + front/rear rails + base board) holds the seat cushion;
 # the back is ONE continuous cushion fixed to a flat wooden frame (two stiles + three rails)
 # whose stiles pivot on hardware pins through the runners, with ratchet hinge discs outside.
 # The whole back rotates as one rigid unit about that pin axis.
 o=root("floor_chair_foldable");w=p["width"];d=p["depth"];b=p["back_height"];th=math.radians(p["recline_deg"]);f=p["frame"];c=p["fabric"];hw=p["hardware"]
 # Round-12 repair: woven upholstery with real weave relief, tufted (button-fixed) seat and back
 # cushions tied to the back stiles, a solid wooden back board instead of an open frame showing the
 # cushion's bare rear, and two rear prop legs on brass hinges that hold the recline angle.
 # 2026-11-19 repair r13 (round-12 build exceeded Blender's 240 s limit): same visual design, but
 # a much lighter build. No Form-local material variants any more (the r12 weave variant only
 # nudged the bump and, with the tie-cord material, added two extra procedural bake pairs): the
 # cushions, buttons and ties use the chosen fabric directly, so the item bakes only frame wood,
 # fabric and hardware. Every round part uses 12-20 segments (24-32 before), piping corners 3
 # steps. All loops are fixed-count (range over constants); nothing iterates on geometry.
 X=w/2;xi=X-4.5                     # inner face of the runners
 for s,n in ((-1,"left"),(1,"right")):
  cube(o,"low_floor_runner_"+n,(3.8,d,5),(s*(X-2.6),0,2.5),f,2)
 for sy,n in ((-1,"front"),(1,"rear")):
  cube(o,"tray_rail_"+n,(2*xi+.2,3.5,4),(0,sy*(d/2-1.75),2),f,1.5)
 yp=d/2-8;zp=3.0                    # back pivot axis
 by0=-d/2+3.4;by1=yp-4
 cube(o,"base_board",(2*xi+.2,by1-by0,1.2),(0,(by0+by1)/2,1.4),f,.5)
 sy0=-d/2+3.8;sy1=yp-2.5;sw=2*xi-1;sl=sy1-sy0;syc=(sy0+sy1)/2
 soft(o,"seat_pad",(sw,sl,9),(0,syc,6.5),c,3)
 r=3.0;e=r*(1-math.sin(math.radians(60)));zo=r*(1-math.cos(math.radians(60)))
 line(o,"seat_piping",[(x,y,11-zo) for x,y in _rrect(0,syc,sw/2-e,sl/2-e,r-e,3)],4,c)
 for i,(bx,byy) in enumerate([(sx_*sw*.24,syc+sy_*sl*.2) for sx_ in (-1,1) for sy_ in (-1,1)]):
  cylinder(o,"seat_tuft_button_%d"%i,1.1,.9,(bx,byy,10.85),c,12,.35)
 # back unit, local (a: + behind the frame plane, s: up the back from the pivot)
 cs,sn=math.cos(th),math.sin(th)
 def W(a,s):return (yp+a*cs+s*sn,zp-a*sn+s*cs)
 def back_box(part,size,a,s,mat,bev,round_cm=None):
  y,z=W(a,s)
  ob=soft(o,part,size,(0,y,z),mat,round_cm) if round_cm else cube(o,part,size,(0,y,z),mat,bev)
  ob.rotation_euler[0]=-th;return ob
 xs=X-6.5
 for s_,n in ((-1,"left"),(1,"right")):
  st=back_box("back_stile_"+n,(3.6,2.4,b),0,b/2-2,f,1.0);st.location[0]=s_*xs/100
 fw=2*xs+3.6
 back_box("back_top_rail",(fw,2.4,6),0,b-5,f,1.0)
 back_box("back_mid_rail",(fw,2.4,5),0,b*.45,f,1.0)
 back_box("back_low_rail",(fw,2.4,4),0,6.5,f,1.0)
 # solid wooden back board over the rear of the frame (0.3 cm proud of the stiles, no coplanar faces)
 back_box("back_board",(fw,1.8,b-4),.6,(b-4)/2+1,f,1.2)
 cw=w-10;ca0,ca1=-9.2,-1.0;cs0,cs1=7.0,b-1
 back_box("back_cushion",(cw,ca1-ca0,cs1-cs0),(ca0+ca1)/2,(cs0+cs1)/2,c,0,3.5)
 rb=min(3.5,(ca1-ca0)/3);eb=rb*(1-math.cos(math.radians(45)))
 loop=_rrect(0,(cs0+cs1)/2,cw/2-eb,(cs1-cs0)/2-eb,rb*math.sin(math.radians(45)),3)
 line(o,"back_piping",[(x,)+W(ca0+eb,s) for x,s in loop],4,c)
 k=0
 for i in range(2):
  s=cs0+(cs1-cs0)*(i+1)/3
  for x in (-cw*.24,cw*.24):
   y,z=W(ca0+.15,s)
   bt=cylinder(o,"back_tuft_button_%d"%k,1.1,.9,(x,y,z),c,12,.35);bt.rotation_euler[0]=math.pi/2-th;k+=1
 # rear prop legs: hinged on brass knuckles to the back board, feet on the floor behind the chair
 sp=b*.6;ytop,ztop=W(2.5,sp);yft,zft=ytop+5.6,1.5
 dy_,dz_=ytop-yft,ztop-zft;Lp=math.hypot(dy_,dz_);ang=math.atan2(dz_,dy_)
 for s_,n in ((-1,"left"),(1,"right")):
  pr=cube(o,"rear_prop_leg_"+n,(3.0,Lp+1.0,2.0),(s_*xs,(ytop+yft)/2,(ztop+zft)/2),f,1.0);pr.rotation_euler[0]=ang
  cube(o,"rear_prop_foot_"+n,(4.0,5.0,2.2),(s_*xs,yft,1.1),f,1.0)
  ky,kz=W(1.9,sp)
  kn=cylinder(o,"prop_hinge_knuckle_"+n,1.1,4.2,(s_*xs,ky,kz),hw,16,.3);kn.rotation_euler[1]=math.pi/2
  # seat cushion tie: cord from the cushion's rear corner to the stile foot
  sy_,sz_=W(-1.3,5.0)
  line(o,"seat_tie_"+n,[(s_*(sw/2-4),sy1-.6,9.2),(s_*(xs-.6),sy_-.2,sz_+.4)],3,c)
 t=.15;yb,zb=yft+(ytop-yft)*t,zft+(ztop-zft)*t
 cube(o,"rear_prop_crossbar",(2*xs,2.4,3.0),(0,yb,zb),f,1.0)
 # hinge: pin through stile and runner, ratchet disc on the runner's outer face
 for s_,n in ((-1,"left"),(1,"right")):
  pin=cylinder(o,"hinge_pin_"+n,1.0,(X-.7)-(xs-2.2),(s_*((X-.7)+(xs-2.2))/2,yp,zp),hw,16,.3)
  pin.rotation_euler[1]=math.pi/2
  disc=cylinder(o,"ratchet_hinge_disc_"+n,2.8,.7,(s_*(X-.35),yp,zp),hw,20,.3)
  disc.rotation_euler[1]=math.pi/2
 set_dynamic(o,component_rules={"fixed_parts":["low_floor_runner_left","low_floor_runner_right","seat_pad","back_cushion"],"reposition_supports":["hinge_pin_left","hinge_pin_right"],"repeat_modules":["back_tuft_button_%d"%i for i in range(4)],"material_slots":{"upholstery":"fabric","rails":"wood","hinges":"metal"},"anchor_rules":{"fold_joint_motion_not_browser_animated":True}})
 return o
def install(register):
 p={"width":number("width",63,53,74,"Floor-chair outside seat width"),"depth":number("depth",64,58,75,"Floor seat depth"),"back_height":number("back_height",70,58,85,"Back rest inclined length"),"recline_deg":number("recline_deg",23,12,34,"Recline from vertical in degrees (source unit overridden below)"),"frame":choice("oak",("oak","walnut","dark_wood"),"Wood side support"),"fabric":choice("linen_oat",("linen_oat","sofa_fabric","fabric_clay"),"Back/seat upholstery"),"hardware":choice("brass",("brass","stainless","metal_dark"),"Hinge pins")}
 p["recline_deg"]["unit"]="degrees"
 # Round-10: default bbox of the rebuilt chair (back now at +Y like the other chairs).
 md={"bbox_cm":{"min":[-31.5,-32,0],"max":[31.5,51.6,69.5],"size":[63,83.6,69.5]},"mount":"floor","role":"seating","clearance_cm":{"front":65,"behind":45},"support_surfaces":[],"description":"Foldable Japanese floor chair geometry with supported angled back, separate padded regions and two physical hinge pins; static angle parameter, not animated mechanism."}
 register("floor_chair","foldable",foldable,p,md,[{"relation":"floor","description":"Allow open floor space behind adjustable back and front access."}],catalog_label_params=["width","recline_deg","fabric"])
