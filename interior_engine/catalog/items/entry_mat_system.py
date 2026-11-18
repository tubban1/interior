"""Recessed modular doorway entrance mat system with metal receiving frame and replaceable inserts.

2026-11-17 repair r10: the inserts now fill the well edge to edge as one mat: every pile cartridge
overlaps the receiving frame and the aluminium scraper bars that separate the cartridges (no air
gaps, no floorboard look). The bars sit just below the pile so they read as bright scraper lines.
The pile uses Form-local tufted / coir variants (fabric_ink -> deep ink tufted pile on the wool-rug
graph, linen_oat -> natural coir on the jute graph) so the fibre texture reads at room distance."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items.tableware import material_variant,use_material


def _pile(name):
 if name=="fabric_ink":
  return material_variant("wool_rug_charcoal","entry_mat_ink_pile_r10",ramp=("#1C222B","#3A4452"))
 if name=="linen_oat":
  return material_variant("jute_rug","entry_mat_coir_r10",ramp=("#7A5E3B","#B99A6A"))
 return None


def recessed(p):
 o=root("entry_mat_system_recessed");w=p["width"];d=p["depth"];depth=p["recess_depth"];n=p["inserts"];edge=p["frame"]
 fw=3.4;ix,iy=w/2-fw,d/2-fw
 cube(o,"recessed_underpan",(w-1,d-1,.6),(0,0,.3),p["backing"],.5)
 for y,s in ((-d/2+fw/2,"front"),(d/2-fw/2,"rear")):
  cube(o,"steel_border_"+s,(w,fw,depth),(0,y,depth/2),edge,.6)
 for x,s in ((-w/2+fw/2,"left"),(w/2-fw/2,"right")):
  cube(o,"steel_border_"+s,(fw,d-2*fw,depth),(x,0,depth/2),edge,.6)
 # Pitch: n cartridges and n-1 scraper bars across the inner width.
 bar=1.2;cw=(2*ix-(n-1)*bar)/n;top=depth-.08;z0=.5
 pile=_pile(p["pile"])
 for i in range(n):
  x=-ix+i*(cw+bar)+cw/2
  ins=cube(o,"replaceable_inset_%02d"%i,(cw+.2,2*iy+.2,top-z0),(x,0,(top+z0)/2),p["pile"],2)
  if pile is not None:use_material(ins,pile)
  if i<n-1:
   cube(o,"scraper_bar_%02d"%i,(bar,2*iy+.2,depth-.2-z0+.05),(x+cw/2+bar/2,0,(depth-.2+z0-.05)/2),"metal_light",.4)
 set_dynamic(o,component_rules={"fixed_parts":["recessed_underpan","steel_border_front","steel_border_rear","steel_border_left","steel_border_right"],"repeat_modules":["replaceable_inset_%02d"%i for i in range(n)],"material_slots":{"receiving_frame":"metal","insets":"fibrous_mat","scraper_bars":"aluminium","base":"rubber_proxy"},"anchor_rules":{"floor_recess_depth_cm":depth,"anti_slip_certification":False}})
 return o
def install(register):
 p={"width":number("width",120,90,190,"Recessed entrance well width"),"depth":number("depth",74,55,95,"Well outside depth"),"recess_depth":number("recess_depth",2.5,1.8,3.8,"In-floor metal receiver depth"),"inserts":{"type":"integer","default":8,"minimum":6,"maximum":14,"description":"Real independently removable mat inserts","unit":"count"},"frame":choice("metal_dark",("metal_dark","stainless"),"Recess metal rail"),"pile":choice("fabric_ink",("fabric_ink","linen_oat","wool_rug"),"Mat insert fibres"),"backing":choice("metal_dark",("metal_dark","ceramic_charcoal"),"Support pan proxy")}
 md={"bbox_cm":{"min":[-60,-37,0],"max":[60,37,2.5],"size":[120,74,2.5]},"mount":"floor","role":"circulation","clearance_cm":{"front":0,"behind":0},"support_surfaces":[],"description":"Architectural recessed entry-well with true metal receiving channel and eight independent fibrous mat cartridges. Slip resistance not verified."}
 register("entry_mat_system","recessed",recessed,p,md,[{"relation":"floor","description":"Requires a verified construction-floor cutout and flush accessible threshold."}],catalog_label_params=["width","depth","inserts"])
