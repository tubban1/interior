"""Floor bike parking: repeated arch loops on two longitudinal base rails, each upright anchored."""
from interior_engine.catalog.modeling import root,cube,line,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def floor(p):
 o=root("bike_rack_floor");count=p["slots"];gap=p["spacing"];h=p["height"];m=p["metal"]
 w=(count-1)*gap+11;d=68
 for y,n in ((-d/2+5,"front"),(d/2-5,"rear")):
  cube(o,"floor_rail_"+n,(w,5,4),(0,y,2),m,1.3)
 for i in range(count):
  x=(i-(count-1)/2)*gap
  path=[(x,-27,4),(x,-27,h-10),(x,-24,h-2),(x,24,h-2),(x,27,h-10),(x,27,4)]
  line(o,"separate_bike_arch_%02d"%i,path,18,m)
  for sy,side in ((-1,"front"),(1,"rear")):
   cylinder(o,"bolt_head_%02d_"%i+side,2.1,1.0,(x,sy*29,4.5),"stainless",20,.4)
 # 2026-11-17 repair (loose centre bar touched nothing): the two floor rails are welded into a
 # ladder frame by end crossbars, and every arch gets a mid rail as a frame/lock point.
 for sx,n in ((-1,"left"),(1,"right")):
  cube(o,"end_crossbar_"+n,(5,d-5,4),(sx*(w/2-2.5),0,2),m,1.3)
 for i in range(count):
  x=(i-(count-1)/2)*gap
  line(o,"arch_mid_rail_%02d"%i,[(x,-27,h*.45),(x,27,h*.45)],14,m)
 set_dynamic(o,component_rules={"fixed_parts":["floor_rail_front","floor_rail_rear","end_crossbar_left","end_crossbar_right"],"repeat_modules":["separate_bike_arch_%02d"%i for i in range(count)],"material_slots":{"arches":"metal","rails":"metal","bolts":"stainless"},"anchor_rules":{"bike_locking_capacity_not_certified":True}})
 return o
def install(register):
 p={"slots":{"type":"integer","default":3,"minimum":2,"maximum":5,"description":"Independent inverted-U slots","unit":"count"},"spacing":number("spacing",44,36,55,"Arch spacing on floor rail"),"height":number("height",76,65,92,"Arch loop height"),"metal":choice("metal_dark",("metal_dark","stainless","brass"),"Bike arch and rail finish")}
 md={"bbox_cm":{"min":[-50,-34,0],"max":[50,34,76],"size":[100,68,76]},"mount":"floor","role":"storage","clearance_cm":{"front":110,"behind":110,"side":30},"support_surfaces":[],"description":"Repeated real U-shaped bicycle wheel locking arches with longitudinal ground rails and bolt heads; not a certified security fixture."}
 register("bike_rack","floor",floor,p,md,[{"relation":"floor","description":"Anchor to stable ground and leave access clearance on both faces."}],catalog_label_params=["slots","spacing","height"])
