"""Multi-ski wall rack with parallel slots, heel tray and individual top binding grips."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def rack(p):
 # Free-standing oak ski rack: two braced side frames on floor runners, slatted back the skis lean on,
 # padded U-slot comb at the top holding each ski pair, and a stainless drip tray with heel dividers.
 o=root("ski_storage_rack");w=p["width"];h=p["height"];d=p["depth"];n=p["slots"];m=p["frame"];g=p["grip"]
 px=w/2-2.2;py=d/2-4.1
 for side,s in (("left",-1),("right",1)):
  cube(o,"floor_runner_"+side,(4.4,d,7),(s*px,0,3.5),m,1.5)
  cube(o,"side_post_"+side,(4,7.8,h-5.9),(s*px,py,(h-5.9)/2),m,1.5)
  line(o,"diagonal_brace_"+side,[(s*px,-d/2+3.5,4.5),(s*px,py-2.4,h*.38)],15,m)
 # stainless drip tray between the runners: base plate with front/back lips
 tw=w-8.8+.4;td=d-.4
 cube(o,"base_drip_tray",(tw,td,1.6),(0,0,.8),p["tray"],.5)
 for side,s in (("front",-1),("back",1)):
  cube(o,"tray_lip_"+side,(tw,1.2,4.6),(0,s*(td/2-.6),3.8),p["tray"],.4)
 # slatted back: skis lean on these rails; rails run into the posts
 for k,f in enumerate((.14,.36,.58,.78)):
  cube(o,"vertical_backplate" if k==0 else "back_slat_%d"%k,(w-7.4,2.4,9),(0,py,h*f),m,1)
 # top comb: full-width cap bar over the posts plus forward tines forming one U slot per ski pair
 cube(o,"upper_support_rail",(w,6,6),(0,d/2-3,h-3),m,1.5)
 inner=w-8.4;pitch=(inner-4)/n;ty0=d/2-6+.5;tl=22
 xs=[-inner/2+2+j*pitch for j in range(n+1)]
 for j,x in enumerate(xs):
  cube(o,"comb_tine_%02d"%j,(4,tl,5.4),(x,ty0-tl/2,h-3.1),m,1)
  cube(o,"heel_divider_%02d"%j,(4,d-12,10),(x,-1,1.6+5-.1),m,1)
 for i in range(n):
  a,b=xs[i]+2,xs[i+1]-2;cx=(a+b)/2;sw=b-a
  for side,s in (("left",-1),("right",1)):
   cube(o,"binding_grip_%02d_"%i+side,(.9,tl-1.3,4.4),(cx+s*(sw/2-.35),ty0-tl/2-.3,h-3.1),g,.3)
  cube(o,"binding_grip_%02d"%i,(sw-.2,.9,4.4),(cx,d/2-6-.35,h-3.1),g,.3)
  cube(o,"heel_spacer_%02d"%i,(sw-.4,d-6,.8),(cx,0,1.6+.35),g,.3)
 set_dynamic(o,component_rules={"fixed_parts":["vertical_backplate","base_drip_tray","upper_support_rail"],"repeat_modules":["binding_grip_%02d"%i for i in range(n)],"material_slots":{"rails":"wood_or_metal","grips":"soft_proxy","tray":"metal"},"anchor_rules":{"wall_anchor_and_weight_rating_required":True}})
 return o
def install(register):
 p={"width":number("width",112,82,165,"Wall ski rack width"),"height":number("height",185,160,220,"Vertical ski support height"),"depth":number("depth",35,29,47,"Floor tray reach"),"slots":{"type":"integer","default":4,"minimum":3,"maximum":6,"description":"Independent ski pairs in rack","unit":"count"},"frame":choice("oak",("oak","walnut","metal_dark"),"Upright structure"),"grip":choice("metal_dark",("metal_dark","fabric_ink"),"Protective grip proxy"),"tray":choice("stainless",("stainless","metal_dark"),"Water drip receiver")}
 md={"bbox_cm":{"min":[-56,-17.5,0],"max":[56,17.5,185],"size":[112,35,185]},"mount":"floor","role":"storage","clearance_cm":{"front":60,"side":20},"support_surfaces":[],"description":"Ski equipment drying rack with separately slotted ski channels, binding grips and deep drain tray; security/load testing required."}
 register("ski_storage","rack",rack,p,md,[{"relation":"against_wall","description":"Set on level garage floor with wall anchor for tall structure."}],catalog_label_params=["slots","height","frame"])
