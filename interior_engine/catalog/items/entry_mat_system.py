"""Recessed modular doorway entrance mat system with metal receiving frame and replaceable inserts."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def recessed(p):
 o=root("entry_mat_system_recessed");w=p["width"];d=p["depth"];depth=p["recess_depth"];n=p["inserts"];edge=p["frame"]
 cube(o,"recessed_underpan",(w,d,1.8),(0,0,.9),p["backing"],.5)
 for y,s in ((-d/2+1.7,"front"),(d/2-1.7,"rear")):
  cube(o,"steel_border_"+s,(w,3.4,depth),(0,y,depth/2),edge,.6)
 for x,s in ((-w/2+1.7,"left"),(w/2-1.7,"right")):
  cube(o,"steel_border_"+s,(3.4,d-6.8,depth),(x,0,depth/2),edge,.6)
 for i in range(n):
  x=-w/2+5+(i+.5)*(w-10)/n
  cube(o,"replaceable_inset_%02d"%i,((w-11)/n-.7,d-9,depth-2),(x,0,depth/2+1),p["pile"],.6)
  cube(o,"retention_clip_%02d"%i,((w-11)/n-.9,1.5,.8),(x,-d/2+5.5,depth-.4),edge,.2)
 set_dynamic(o,component_rules={"fixed_parts":["recessed_underpan","steel_border_front","steel_border_rear","steel_border_left","steel_border_right"],"repeat_modules":["replaceable_inset_%02d"%i for i in range(n)],"material_slots":{"receiving_frame":"metal","insets":"fibrous_mat","base":"rubber_proxy"},"anchor_rules":{"floor_recess_depth_cm":depth,"anti_slip_certification":False}})
 return o
def install(register):
 p={"width":number("width",120,90,190,"Recessed entrance well width"),"depth":number("depth",74,55,95,"Well outside depth"),"recess_depth":number("recess_depth",2.5,1.8,3.8,"In-floor metal receiver depth"),"inserts":{"type":"integer","default":8,"minimum":6,"maximum":14,"description":"Real independently removable mat inserts","unit":"count"},"frame":choice("metal_dark",("metal_dark","stainless"),"Recess metal rail"),"pile":choice("fabric_ink",("fabric_ink","linen_oat","wool_rug"),"Mat insert fibres"),"backing":choice("metal_dark",("metal_dark","ceramic_charcoal"),"Support pan proxy")}
 md={"bbox_cm":{"min":[-60,-37,0],"max":[60,37,2.5],"size":[120,74,2.5]},"mount":"floor","role":"circulation","clearance_cm":{"front":0,"behind":0},"support_surfaces":[],"description":"Architectural recessed entry-well with true metal receiving channel and eight independent fibrous mat cartridges. Slip resistance not verified."}
 register("entry_mat_system","recessed",recessed,p,md,[{"relation":"floor","description":"Requires a verified construction-floor cutout and flush accessible threshold."}],catalog_label_params=["width","depth","inserts"])
