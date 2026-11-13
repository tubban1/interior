"""Convertible children's crib with real spaced bars, two structural end panels and detachable side."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def convertible(p):
 o=root("crib_convertible");l=p["length"];w=p["width"];h=p["height"];m=p["wood"];mode=p["side_mode"]
 for i,x in enumerate((-l/2+4,l/2-4)):
  for j,y in enumerate((-w/2+4,w/2-4)):
   cube(o,"corner_upright_%d_%d"%(i,j),(6.5,6.5,h),(x,y,h/2),m,2)
 for x,name in ((-l/2+4,"foot"),(l/2-4,"head")):
  cube(o,"end_lower_rail_"+name,(4,w-12,6),(x,0,20),m,1)
  cube(o,"end_top_rail_"+name,(4,w-12,6),(x,0,h-4),m,1)
  for i in range(5):
   y=-(w-18)/2+i*(w-18)/4
   cube(o,"end_bar_%s_%02d"%(name,i),(2.6,2.6,h-29),(x,y,(h+19)/2),m,.8)
 cube(o,"mattress_base",(l-13,w-13,3),(0,0,p["deck_height"]),m,1)
 sides=["rear"]+(["front"] if mode=="closed" else [])
 for side in sides:
  sy=1 if side=="rear" else -1
  y=sy*(w/2-4)
  cube(o,"side_top_rail_"+side,(l-12,4,6),(0,y,h-5),m,1)
  cube(o,"side_bottom_rail_"+side,(l-12,4,5),(0,y,p["deck_height"]+6),m,1)
  n=13
  for i in range(n):
   x=-l/2+10+i*(l-20)/(n-1)
   cube(o,"safety_bar_%s_%02d"%(side,i),(2.2,2.2,h-p["deck_height"]-18),(x,y,(h+p["deck_height"])/2+2),m,.7)
 set_dynamic(o,support_surfaces=[{"name":"sleep_deck","kind":"bed_base","surface_height_cm":p["deck_height"],"size_cm":[l-14,w-14],"center_cm":[0,0,p["deck_height"]],"max_load_kg":50}],component_rules={"fixed_parts":["mattress_base","corner_upright_0_0","corner_upright_0_1","corner_upright_1_0","corner_upright_1_1"],"repeat_modules":["safety_bar_%s_%02d"%(s,i) for s in sides for i in range(13)],"conditional_structure":"front rail present only when side_mode=closed","material_slots":{"rails":"wood","deck":"wood"},"anchor_rules":{"child_safe_bar_gap_certification":False,"convertibility_review_required":True}})
 return o
def install(register):
 p={"length":number("length",133,122,147,"Crib long axis outside length"),"width":number("width",74,68,84,"Crib side-to-side width"),"height":number("height",106,96,118,"Crib outside top height"),"deck_height":number("deck_height",40,31,47,"Adjustable base mattress elevation"),"side_mode":choice("closed",("closed","toddler_open"),"Topological side guard option"),"wood":choice("oak",("oak","walnut","lacquer_cream"),"Crib frame finish")}
 md={"bbox_cm":{"min":[-66.5,-37,0],"max":[66.5,37,106],"size":[133,74,106]},"mount":"floor","role":"sleeping","clearance_cm":{"front":75,"side":30},"support_surfaces":[],"description":"Real crib frame with 13 separated bars on each closed long side, base panel and end headboards. No claim that clearances or toddler configuration meet child safety standards."}
 register("crib","convertible",convertible,p,md,[{"relation":"floor","description":"Not a product-safe infant bed until all child-safety standards and fasteners independently approved."}],catalog_label_params=["length","width","side_mode"])
