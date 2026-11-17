"""Convertible children's crib with real spaced bars, two structural end panels, low side
stretchers, a mattress on an adjustable base and a detachable front side."""
from interior_engine.catalog.modeling import root,cube,soft
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
BARS=15          # safety bars per long side
END_BARS=7
MATTRESS=10.0    # mattress thickness
def convertible(p):
 o=root("crib_convertible");l=p["length"];w=p["width"];h=p["height"];m=p["wood"];mode=p["side_mode"];dk=p["deck_height"]
 ux=l/2-3.25;uy=w/2-3.25   # corner posts flush with the outside length / width
 for i,x in enumerate((-ux,ux)):
  for j,y in enumerate((-uy,uy)):
   cube(o,"corner_upright_%d_%d"%(i,j),(6.5,6.5,h),(x,y,h/2),m,2)
 zl=20.0                   # low rails / stretchers: 16.5 .. 23.5 on all four sides
 bar_h=h-9-zl;bar_z=(zl+h-4)/2   # bars run 1 cm into the low rail and 1 cm into the top rail
 for sx,name in ((-1,"foot"),(1,"head")):
  x=sx*ux
  cube(o,"end_lower_rail_"+name,(3.6,w-12.4,7),(x,0,zl),m,1)
  cube(o,"end_top_rail_"+name,(3.6,w-12.4,6),(x,0,h-4.5),m,1)
  span=w-13
  for i in range(END_BARS):
   y=-span/2+(i+1)*span/(END_BARS+1)
   cube(o,"end_bar_%s_%02d"%(name,i),(2.2,2.2,bar_h),(x,y,bar_z),m,.8)
  # cleat between the posts that carries the mattress base at the chosen deck height
  cube(o,"mattress_support_cleat_"+name,(3,w-12.4,3),(sx*(l/2-6.0),0,dk-2.8),m,.8)
 cube(o,"mattress_base",(l-13,w-13,3),(0,0,dk),m,1)
 soft(o,"mattress",(l-13.4,w-13.4,MATTRESS),(0,0,dk+1.3+MATTRESS/2),"cotton_white",2.2)
 sides=["rear"]+(["front"] if mode=="closed" else [])
 for side,sy in (("rear",1),("front",-1)):
  y=sy*uy
  if side not in sides:
   cube(o,"side_stretcher_"+side,(l-12.4,3.6,7),(0,y,zl),m,1)   # toddler mode keeps the low stretcher
   continue
  cube(o,"side_bottom_rail_"+side,(l-12.4,3.6,7),(0,y,zl),m,1)
  cube(o,"side_top_rail_"+side,(l-12.4,3.6,6),(0,y,h-4.5),m,1)
  span=l-13
  for i in range(BARS):
   x=-span/2+(i+1)*span/(BARS+1)
   cube(o,"safety_bar_%s_%02d"%(side,i),(2.2,2.2,bar_h),(x,y,bar_z),m,.7)
 top=dk+1.3+MATTRESS
 set_dynamic(o,support_surfaces=[{"name":"sleep_deck","kind":"bed_base","surface_height_cm":top,"size_cm":[l-14,w-14],"center_cm":[0,0,top],"max_load_kg":50}],component_rules={"fixed_parts":["mattress_base","mattress","corner_upright_0_0","corner_upright_0_1","corner_upright_1_0","corner_upright_1_1"],"repeat_modules":["safety_bar_%s_%02d"%(s,i) for s in sides for i in range(BARS)],"conditional_structure":"front rail present only when side_mode=closed","material_slots":{"rails":"wood","deck":"wood","mattress":"fabric"},"anchor_rules":{"child_safe_bar_gap_certification":False,"convertibility_review_required":True}})
 return o
def install(register):
 p={"length":number("length",133,122,147,"Crib long axis outside length"),"width":number("width",74,68,84,"Crib side-to-side width"),"height":number("height",106,96,118,"Crib outside top height"),"deck_height":number("deck_height",40,31,47,"Adjustable base mattress elevation"),"side_mode":choice("closed",("closed","toddler_open"),"Topological side guard option"),"wood":choice("oak",("oak","walnut","lacquer_cream"),"Crib frame finish")}
 md={"bbox_cm":{"min":[-66.5,-37,0],"max":[66.5,37,106],"size":[133,74,106]},"mount":"floor","role":"sleeping","clearance_cm":{"front":75,"side":30},"support_surfaces":[],"description":"Real crib frame with 15 separated bars on each closed long side running from low stretcher rails to the top rails, barred end panels, base panel on support cleats and a fitted mattress. No claim that clearances or toddler configuration meet child safety standards."}
 register("crib","convertible",convertible,p,md,[{"relation":"floor","description":"Not a product-safe infant bed until all child-safety standards and fasteners independently approved."}],catalog_label_params=["length","width","side_mode"])
