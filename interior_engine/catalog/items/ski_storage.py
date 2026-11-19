"""Multi-ski wall rack with parallel slots, heel tray and individual top binding grips."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def rack(p):
 # Wall-anchored oak ski rack: two side frames on floor runners with square knee braces, slatted back the
 # skis lean on, a top comb board (fingers notched over the cap rail) with padded 7 cm slots that each
 # hold one ski pair, steel wall-anchor brackets, and a stainless drip tray with heel dividers.
 o=root("ski_storage_rack");w=p["width"];h=p["height"];d=p["depth"];n=p["slots"];m=p["frame"];g=p["grip"]
 px=w/2-2.2;py=d/2-4.1;pf=py-3.9;liner="felt_sage"
 for side,s in (("left",-1),("right",1)):
  cube(o,"floor_runner_"+side,(4.4,d,7),(s*px,0,3.5),m,1.5)
  cube(o,"side_post_"+side,(4,7.8,h-5.9),(s*px,py,(h-5.9)/2),m,1.5)
  # square-section knee brace from the runner front to the post face; both ends housed inside the members
  y0,z0,y1,z1=-d/2+3,4,pf+2.5,h*.38+6.8;L=math.hypot(y1-y0,z1-z0);a=math.atan2(y1-y0,z1-z0)
  b=cube(o,"diagonal_brace_"+side,(3.4,3.4,L),(s*px,(y0+y1)/2,(z0+z1)/2),m,1);b.rotation_euler[0]=-a
  # carriage bolts through the housed brace ends: runner inner face and post outer face
  for k,(xx,yy,zz) in enumerate(((px-2.35,-d/2+3.4,4.6),(px+1.98,pf+2.6,h*.38+1.5))):
   bt=cylinder(o,"brace_bolt_%s_%d"%(side,k),.75,.4,(s*xx,yy,zz),"metal_dark",24,1);bt.rotation_euler[1]=math.pi/2
 # stainless drip tray between the runners: base plate with front/back lips
 tw=w-8.8+.4;td=d-.4
 cube(o,"base_drip_tray",(tw,td,1.6),(0,0,.8),p["tray"],.5)
 for side,s in (("front",-1),("back",1)):
  cube(o,"tray_lip_"+side,(tw,1.2,4.6),(0,s*(td/2-.6),3.8),p["tray"],.4)
 # slatted back: skis lean on these rails; rails run into the posts
 for k,f in enumerate((.14,.36,.58,.78)):
  cube(o,"vertical_backplate" if k==0 else "back_slat_%d"%k,(w-7.4,2.4,9),(0,py,h*f),m,1)
 # steel wall-anchor L brackets: one leg screwed to the post, the other flush with the wall plane
 za=h*.68
 for side,s in (("left",-1),("right",1)):
  xi=s*(px-2)
  cube(o,"wall_anchor_post_leg_"+side,(.5,5.6,8),(xi-s*.15,d/2-3,za),"stainless",.8)
  cube(o,"wall_anchor_bracket_"+side,(6,.5,8),(xi-s*3.2,d/2-.3,za),"stainless",.8)
  for k,dz in enumerate((-2.2,2.2)):
   sc=cylinder(o,"wall_anchor_screw_%s_%d"%(side,k),.55,.5,(xi-s*3.6,d/2-.7,za+dz),"metal_dark",20,1);sc.rotation_euler[0]=math.pi/2
 # top comb: cap rail across the posts, solid fingers notched 0.3 cm down onto it, 7.4 cm slots between
 cube(o,"upper_support_rail",(w-.6,6,6),(0,d/2-6.3+3,h-7),m,1.5)
 sl=7.4;fw=(w-n*sl)/(n+1);yf=-d/2+9;yb=d/2;fl=yb-yf
 xs=[-w/2+fw/2+j*(fw+sl) for j in range(n+1)]
 for j,x in enumerate(xs):
  cube(o,"comb_tine_%02d"%j,(fw,fl,4.3),(x,(yf+yb)/2,h-2.15),m,1.2)
  cube(o,"tine_bumper_%02d"%j,(fw-1,1.6,3.6),(x,yf-.6,h-2.2),liner,.6)
  cube(o,"heel_divider_%02d"%j,(4,d-12,10),(x,-1,1.6+5-.1),m,1)
 for i in range(n):
  a0,b0=xs[i]+fw/2,xs[i+1]-fw/2;cx=(a0+b0)/2
  # oak block closing the back of the slot over the rail, then leather pads lining the slot
  cube(o,"comb_slot_back_%02d"%i,(sl+.4,6.2,4.0),(cx,yb-3.3,h-2.2),m,.8)
  for side,s in (("left",-1),("right",1)):
   cube(o,"binding_grip_%02d_"%i+side,(1.2,fl-6.6,3.9),(cx+s*(sl/2-.4),yf+.3+(fl-6.6)/2,h-2.15),liner,.35)
  cube(o,"binding_grip_%02d"%i,(sl-1.6,1.0,3.9),(cx,yb-6.6,h-2.15),liner,.35)
  cube(o,"heel_spacer_%02d"%i,(b0-a0+fw-4.4,d-6,.8),(cx,0,1.6+.35),g,.3)
 set_dynamic(o,component_rules={"fixed_parts":["vertical_backplate","base_drip_tray","upper_support_rail"],"repeat_modules":["binding_grip_%02d"%i for i in range(n)],"material_slots":{"rails":"wood_or_metal","grips":"soft_proxy","tray":"metal"},"anchor_rules":{"wall_anchor_and_weight_rating_required":True}})
 return o
def install(register):
 p={"width":number("width",112,82,165,"Wall ski rack width"),"height":number("height",185,160,220,"Vertical ski support height"),"depth":number("depth",35,29,47,"Floor tray reach"),"slots":{"type":"integer","default":4,"minimum":3,"maximum":6,"description":"Independent ski pairs in rack","unit":"count"},"frame":choice("oak",("oak","walnut","metal_dark"),"Upright structure"),"grip":choice("metal_dark",("metal_dark","fabric_ink"),"Protective grip proxy"),"tray":choice("stainless",("stainless","metal_dark"),"Water drip receiver")}
 md={"bbox_cm":{"min":[-56,-17.5,0],"max":[56,17.5,185],"size":[112,35,185]},"mount":"floor","role":"storage","clearance_cm":{"front":60,"side":20},"support_surfaces":[],"description":"Ski equipment drying rack with separately slotted ski channels, binding grips and deep drain tray; security/load testing required."}
 register("ski_storage","rack",rack,p,md,[{"relation":"against_wall","description":"Set on level garage floor with wall anchor for tall structure."}],catalog_label_params=["slots","height","frame"])
