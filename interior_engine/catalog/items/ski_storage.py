"""Multi-ski wall rack with parallel slots, heel tray and individual top binding grips."""
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def rack(p):
 o=root("ski_storage_rack");w=p["width"];h=p["height"];d=p["depth"];n=p["slots"];m=p["frame"]
 cube(o,"vertical_backplate",(w,2.4,h),(0,d/2-1.2,h/2),m,1.5)
 cube(o,"base_drip_tray",(w,d,3.2),(0,0,1.6),p["tray"],1)
 cube(o,"upper_support_rail",(w,5,6),(0,d/2-2,h-22),m,1.5)
 for i in range(n):
  x=-w/2+8+i*(w-16)/(n-1)
  for side,s in (("left",-1),("right",1)):
   cube(o,"ski_channel_%02d_"%i+side,(2.6,d-9,h-33),(x+s*4,-2,(h-33)/2+4),m,.9)
  cube(o,"binding_grip_%02d"%i,(7,5,4),(x,-d/2+5,h-28.5),p["grip"],.7)
  cube(o,"heel_spacer_%02d"%i,(6,7,4),(x,-d/2+8,6),m,.6)
 set_dynamic(o,component_rules={"fixed_parts":["vertical_backplate","base_drip_tray","upper_support_rail"],"repeat_modules":["binding_grip_%02d"%i for i in range(n)],"material_slots":{"rails":"wood_or_metal","grips":"soft_proxy","tray":"metal"},"anchor_rules":{"wall_anchor_and_weight_rating_required":True}})
 return o
def install(register):
 p={"width":number("width",112,82,165,"Wall ski rack width"),"height":number("height",185,160,220,"Vertical ski support height"),"depth":number("depth",35,29,47,"Floor tray reach"),"slots":{"type":"integer","default":4,"minimum":3,"maximum":6,"description":"Independent ski pairs in rack","unit":"count"},"frame":choice("oak",("oak","walnut","metal_dark"),"Upright structure"),"grip":choice("metal_dark",("metal_dark","fabric_ink"),"Protective grip proxy"),"tray":choice("stainless",("stainless","metal_dark"),"Water drip receiver")}
 md={"bbox_cm":{"min":[-56,-17.5,0],"max":[56,17.5,185],"size":[112,35,185]},"mount":"floor","role":"storage","clearance_cm":{"front":60,"side":20},"support_surfaces":[],"description":"Ski equipment drying rack with separately slotted ski channels, binding grips and deep drain tray; security/load testing required."}
 register("ski_storage","rack",rack,p,md,[{"relation":"against_wall","description":"Set on level garage floor with wall anchor for tall structure."}],catalog_label_params=["slots","height","frame"])
