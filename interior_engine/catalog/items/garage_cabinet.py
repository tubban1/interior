"""Tall workshop cabinet with independent doors, reinforced shelves, raised feet and lock plate."""
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def tall(p):
 o=root("garage_cabinet_tall");w=p["width"];d=p["depth"];h=p["height"];m=p["body"];door=p["door"];n=p["shelves"]
 base=9;t=2
 for sx,name in ((-1,"left"),(1,"right")):
  x=sx*(w/2-t/2)
  cube(o,"upright_side_"+name,(t,d-3,h-base),(x,0,(h+base)/2),m,1)
 for z,name in ((base+1.2,"bottom"),(h-1.2,"top")):
  cube(o,"carcass_"+name,(w-2*t,d-3,2.4),(0,0,z),m,1)
 cube(o,"full_back_panel",(w-4,1.4,h-base-4),(0,d/2-1,(h+base)/2),m,.5)
 for i in range(n):
  z=base+17+(h-base-35)*i/(n-1)
  cube(o,"reinforced_shelf_%02d"%i,(w-5,d-6,2.8),(0,-.5,z),m,1.1)
  cube(o,"shelf_stiffener_%02d"%i,(w-5,2.5,3.2),(0,-d/2+4,z-2),m,.5)
 for s,side in ((-1,"left"),(1,"right")):
  x=s*w/4
  cube(o,"front_door_"+side,(w/2-3,2,h-base-5),(x,-d/2-2,(h+base)/2),door,1.2)
  cube(o,"door_handle_"+side,(2,3,15),(x-s*w*.14,-d/2-4,h*.51),"stainless",1)
  for j,y in enumerate((-d/2+7,d/2-7)):
   cube(o,"levelling_foot_%s_%d"%(side,j),(6,6,base),(s*(w/2-8),y,base/2),"metal_dark",.8)
 cylinder(o,"cabinet_lock_disc",2.2,1.0,(0,-d/2-4,h*.55),"brass",24,.3)
 set_dynamic(o,support_surfaces=[{"name":"shelves","kind":"storage","surface_height_cm":base+20,"size_cm":[w-6,d-7],"center_cm":[0,0,base+20],"max_load_kg":25}],component_rules={"fixed_parts":["full_back_panel","front_door_left","front_door_right"],"repeat_modules":["reinforced_shelf_%02d"%i for i in range(n)],"material_slots":{"body":"wood_or_metal","doors":"metal_or_lacquer","handles":"metal"},"anchor_rules":{"tipover_anchors_required":True}})
 return o
def install(register):
 p={"width":number("width",105,82,130,"Garage cabinet outside width"),"depth":number("depth",55,48,67,"Cabinet working depth"),"height":number("height",187,170,210,"Outside height"),"shelves":{"type":"integer","default":4,"minimum":3,"maximum":6,"description":"True internal reinforced shelves","unit":"count"},"body":choice("metal_dark",("metal_dark","lacquer_sage","lacquer_cream"),"Cabinet carcass"),"door":choice("lacquer_sage",("lacquer_sage","metal_dark","lacquer_cream"),"Front door panels")}
 md={"bbox_cm":{"min":[-52.5,-29,0],"max":[52.5,29,187],"size":[105,58,187]},"mount":"floor","role":"storage","clearance_cm":{"front":100,"behind":10},"support_surfaces":[],"description":"Workshop utility cabinet with two separate lockable-looking doors, reinforced adjustable storage shelves and levelling feet; real load certification excluded."}
 register("garage_cabinet","tall",tall,p,md,[{"relation":"floor","description":"Install on level floor and use wall anti-tip anchoring."}],catalog_label_params=["width","height","shelves"])
