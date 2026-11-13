"""Ceiling hung garage storage platform with structural suspended crossrails and perforated shelves."""
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def ceiling(p):
 o=root("storage_loft_ceiling");w=p["width"];d=p["depth"];drop=p["drop"];m=p["metal"];n=p["crossbars"]
 for x,side in ((-w/2+4,"left"),(w/2-4,"right")):
  cube(o,"ceiling_rail_"+side,(6,d,4),(x,0,drop+2),m,1.0)
  for y,j in ((-d/2+5,0),(d/2-5,1)):
   cube(o,"hanger_post_"+side+str(j),(4.5,4.5,drop-7),(x,y,(drop+7)/2),m,1)
 for y,side in ((-d/2+4,"front"),(d/2-4,"rear")):
  cube(o,"lower_perimeter_"+side,(w,4,5),(0,y,4.5),m,1)
 for x,side in ((-w/2+4,"left"),(w/2-4,"right")):
  cube(o,"lower_perimeter_"+side,(4,d-8,5),(x,0,4.5),m,1)
 for j in range(n):
  x=-w/2+9+(w-18)*j/(n-1)
  cube(o,"open_floor_crossbar_%02d"%j,(3.5,d-12,3),(x,0,5.5),p["shelves"],.8)
 for j in range(5):
  y=-d/2+10+(d-20)*j/4
  cube(o,"shelf_longitudinal_%02d"%j,(w-12,2.5,2.3),(0,y,6.8),p["shelves"],.5)
 set_dynamic(o,support_surfaces=[{"name":"overhead_storage","kind":"shelf","surface_height_cm":7,"size_cm":[w-12,d-12],"center_cm":[0,0,7],"max_load_kg":0}],component_rules={"fixed_parts":["lower_perimeter_front","lower_perimeter_rear"],"repeat_modules":["open_floor_crossbar_%02d"%j for j in range(n)],"material_slots":{"hangers":"metal","shelf_slats":"metal_or_wood"},"anchor_rules":{"ceiling_support_engineering_required":True,"load_rating_unverified":True}})
 return o
def install(register):
 p={"width":number("width",190,150,240,"Overhead garage platform span"),"depth":number("depth",75,65,100,"Overhead rack platform depth"),"drop":number("drop",60,40,85,"Drop below ceiling mounting rails"),"crossbars":{"type":"integer","default":9,"minimum":7,"maximum":14,"description":"Actual slatted structural crossbars","unit":"count"},"metal":choice("metal_dark",("metal_dark","stainless"),"Hanging side rails"),"shelves":choice("oak",("oak","metal_dark"),"Open storage slats")}
 md={"bbox_cm":{"min":[-95,-37.5,0],"max":[95,37.5,64],"size":[190,75,64]},"mount":"ceiling","role":"storage","clearance_cm":{"below":60},"support_surfaces":[],"description":"Garage overhead rack with four ceiling hangers, perimeter frame and actual open mesh-like slats. No verified overhead loading."}
 register("storage_loft","ceiling",ceiling,p,md,[{"relation":"ceiling","description":"Structural engineer approval and positive ceiling joist anchoring mandatory for any real installation."}],catalog_label_params=["width","drop","crossbars"])
