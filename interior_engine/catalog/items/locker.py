"""Full-height single locker: hollow metal carcass, hinged door, ventilation and upper/lower compartments."""
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def single(p):
 o=root("locker_single");w=p["width"];d=p["depth"];h=p["height"];m=p["metal"];inner=p["interior"]
 t=1.7
 for x,n in ((-w/2+t/2,"left"),(w/2-t/2,"right")):cube(o,"carcass_side_"+n,(t,d,h-10),(x,0,(h+10)/2),m,1)
 for z,n in ((11,"bottom"),(h-2,"top")):cube(o,"carcass_"+n,(w-2*t,d,2.3),(0,0,z),m,1)
 cube(o,"back_panel",(w-2*t,1.2,h-13),(0,d/2-.6,(h+10)/2),m,.7)
 cube(o,"internal_upper_shelf",(w-3,d-4,2),(0,1,h-30),inner,.7)
 cube(o,"hanging_rail",(w-8,2.2,2.2),(0,0,h-39),"stainless",.5)
 for i,x in enumerate((-w/2+5,w/2-5)):
  cube(o,"support_foot_%d"%i,(7,7,10),(x,0,5),m,1)
 cube(o,"locker_front_door",(w-3.5,1.7,h-16),(0,-d/2-1,(h+10)/2),m,1.3)
 for i in range(7):
  z=h-36+i*2.6
  cube(o,"vent_slot_%02d"%i,(w*.43,1.0,.6),(0,-d/2-2.1,z),"metal_dark",.2)
 cube(o,"door_pull_plate",(2.8,1.4,9),(w*.28,-d/2-3,h*.58),"stainless",.8)
 for z in (h*.25,h*.70):
  cylinder(o,"hinge_pin_%s"%int(z),1.3,5.0,(-w/2+2,-d/2-.5,z),"stainless",16,.3)
 set_dynamic(o,support_surfaces=[{"name":"upper_shelf","kind":"shelf","surface_height_cm":h-30,"size_cm":[w-4,d-7],"center_cm":[0,1,h-30],"max_load_kg":10}],component_rules={"fixed_parts":["carcass_side_left","carcass_side_right","locker_front_door","back_panel"],"repeat_modules":["vent_slot_%02d"%i for i in range(7)],"material_slots":{"body":"metal","door":"metal","interior":"wood_or_metal"},"anchor_rules":{"wall_tipping_prevention_required":True}})
 return o
def install(register):
 p={"width":number("width",48,42,64,"Single locker outside width"),"depth":number("depth",51,45,58,"Locker depth"),"height":number("height",190,165,215,"Locker height"),"metal":choice("lacquer_sage",("lacquer_sage","metal_dark","lacquer_cream"),"Painted locker colour"),"interior":choice("oak",("oak","walnut","stainless"),"Inner shelf material")}
 md={"bbox_cm":{"min":[-24,-26,0],"max":[24,26,190],"size":[48,52,190]},"mount":"floor","role":"storage","clearance_cm":{"front":65,"behind":8},"support_surfaces":[],"description":"True single locker with door face, hinge pins, vent slits, upper shelf and hanging rail. Safe fixing to wall required."}
 register("locker","single",single,p,md,[{"relation":"floor","description":"Floor-supported storage requires anti-tip fixings and door swing clearance."}],catalog_label_params=["height","width","metal"])
