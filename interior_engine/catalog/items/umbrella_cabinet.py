"""Open door-side umbrella stand with perforated side bars and removable drip tray."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def open(p):
 o=root("umbrella_cabinet_open");w=p["width"];d=p["depth"];h=p["height"];m=p["metal"]
 post_x=w/2-1.55;post_y=d/2-1.55
 # The frame stands on four feet around a removable open-topped tray.
 for side,s in (("left",-1),("right",1)):
  x=s*post_x
  for face,t in (("front",-1),("back",1)):
   y=t*post_y
   cube(o,"frame_post_"+side+"_"+face,(3.1,3.1,h),(x,y,h/2),m,.55)
  for title,z in (("upper",h-1.65),("lower",4.1)):
   cube(o,title+"_side_rail_"+side,(2.2,d-2.3,3.3),(x,0,z),m,.55)
 for face,t in (("front",-1),("back",1)):
  y=t*post_y
  for title,z in (("upper",h-1.65),("lower",4.1)):
   cube(o,title+"_end_rail_"+face,(w-2.3,2.2,3.3),(0,y,z),m,.55)
  for i in range(p["bars"]):
   x=-w/2+4+(w-8)*i/(p["bars"]-1)
   cube(o,"open_grid_upright_%02d_%s"%(i,face),(1.05,1.15,h-6.75),(x,y,(h+1.45)/2),m,.35)
 tray_w,tray_d=w-6.6,d-6.6
 cube(o,"drip_tray_floor",(tray_w,tray_d,1),(0,0,1.65),p["tray"],.5)
 for side,s in (("left",-1),("right",1)):
  cube(o,"drip_tray_wall_"+side,(.82,tray_d,2.4),(s*(tray_w-.82)/2,0,2.9),p["tray"],.4)
 for face,t in (("front",-1),("back",1)):
  cube(o,"drip_tray_wall_"+face,(tray_w-1.4,.82,2.4),(0,t*(tray_d-.82)/2,2.9),p["tray"],.4)
 for j,y in enumerate((-tray_d/3,0,tray_d/3)):
  cube(o,"drip_tray_support_%d"%j,(w-2.4,2.4,1.65),(0,y,1.05),m,.35)
  for side in (-1,1):
   cube(o,"tray_weld_tab_%d_%d"%(side,j),(2.25,2.1,2.2),(side*post_x,y,2.12),m,.25)
 set_dynamic(o,component_rules={"fixed_parts":["drip_tray_floor","frame_post_left_front","frame_post_right_front"],"repeat_modules":["open_grid_upright_%02d_%s"%(i,face) for face in ("front","back") for i in range(p["bars"])],"material_slots":{"uprights":"metal","drip_tray":"metal"},"anchor_rules":{"wet_floor_mitigation_unverified":True}})
 return o
def install(register):
 p={"width":number("width",35,28,46,"Open umbrella holder width"),"depth":number("depth",27,24,38,"Holder depth"),"height":number("height",73,62,91,"Full rack height"),"bars":{"type":"integer","default":6,"minimum":4,"maximum":9,"description":"Actually modeled inner grille bars","unit":"count"},"metal":choice("metal_dark",("metal_dark","brass","stainless"),"Basket outer uprights"),"tray":choice("stainless",("stainless","metal_dark"),"Drainage receiver")}
 md={"bbox_cm":{"min":[-17.5,-13.5,0],"max":[17.5,13.5,73],"size":[35,27,73]},"mount":"floor","role":"storage","clearance_cm":{"front":25,"side":8},"support_surfaces":[],"description":"Truly open metal umbrella holder with drip receiver and individually spaced lattice supports, not a solid cabinet."}
 register("umbrella_cabinet","open",open,p,md,[{"relation":"floor","description":"Set against entry wall with contained wet umbrella drip area."}],catalog_label_params=["height","bars","metal"])
