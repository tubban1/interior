"""Open door-side umbrella stand with perforated side bars and removable drip tray."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def open(p):
 o=root("umbrella_cabinet_open");w=p["width"];d=p["depth"];h=p["height"];m=p["metal"]
 cube(o,"ground_drip_tray",(w,d,3.5),(0,0,1.75),p["tray"],1.5)
 for side,s in (("left",-1),("right",1)):
  x=s*(w/2-2)
  cube(o,"side_upright_"+side,(3.3,3.3,h-2.5),(x,0,h/2+1.25),m,1)
  cube(o,"upper_rim_"+side,(3.5,d-4,3.5),(x,0,h-4),m,.7)
 for y,name in ((-d/2+2,"front"),(d/2-2,"back")):
  cube(o,"rim_connector_"+name,(w-6,3.5,3.2),(0,y,h-4),m,.7)
 for i in range(p["bars"]):
  x=-w/2+7+(w-14)*i/(p["bars"]-1)
  for y,j in ((-d/2+2.5,0),(d/2-2.5,1)):
   cube(o,"open_grid_upright_%02d_%d"%(i,j),(1.5,2.2,h-14),(x,y,(h+10)/2),m,.5)
 cylinder(o,"wet_drain_insert",min(w,d)*.28,.8,(0,0,3.8),"metal_dark",32,.3)
 for j in range(4):
  y=-d/2+7+(d-14)*j/3
  cube(o,"bottom_grate_rib_%d"%j,(w-9,1.7,.9),(0,y,4.3),m,.3)
 set_dynamic(o,component_rules={"fixed_parts":["ground_drip_tray","side_upright_left","side_upright_right"],"repeat_modules":["open_grid_upright_%02d_%d"%(i,j) for i in range(p["bars"]) for j in range(2)],"material_slots":{"uprights":"metal","drip_tray":"metal"},"anchor_rules":{"wet_floor_mitigation_unverified":True}})
 return o
def install(register):
 p={"width":number("width",35,28,46,"Open umbrella holder width"),"depth":number("depth",27,24,38,"Holder depth"),"height":number("height",73,62,91,"Full rack height"),"bars":{"type":"integer","default":6,"minimum":4,"maximum":9,"description":"Actually modeled inner grille bars","unit":"count"},"metal":choice("metal_dark",("metal_dark","brass","stainless"),"Basket outer uprights"),"tray":choice("stainless",("stainless","metal_dark"),"Drainage receiver")}
 md={"bbox_cm":{"min":[-17.5,-13.5,0],"max":[17.5,13.5,73],"size":[35,27,73]},"mount":"floor","role":"storage","clearance_cm":{"front":25,"side":8},"support_surfaces":[],"description":"Truly open metal umbrella holder with drip receiver and individually spaced lattice supports, not a solid cabinet."}
 register("umbrella_cabinet","open",open,p,md,[{"relation":"floor","description":"Set against entry wall with contained wet umbrella drip area."}],catalog_label_params=["height","bars","metal"])
