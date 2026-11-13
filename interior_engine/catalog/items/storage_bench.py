"""Lift-lid storage chest with true hollow cavity, hinge barrels and seated lid cushion."""
from interior_engine.catalog.modeling import root,cube,soft,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def entry(p):
 o=root("storage_bench_entry");w=p["width"];d=p["depth"];h=p["height"];m=p["body"];cloth=p["cushion"]
 base=6;top=8
 for s,n in ((-1,"left"),(1,"right")):
  cube(o,"chest_end_"+n,(2.5,d-2,h-base-top),(s*(w/2-1.25),0,(h+base-top)/2),m,1.4)
 for s,n in ((-1,"front"),(1,"back")):
  cube(o,"chest_panel_"+n,(w-5,2.3,h-base-top),(0,s*(d/2-1.15),(h+base-top)/2),m,1.4)
 cube(o,"closed_bottom",(w-5,d-5,2.5),(0,0,base+1.25),m,1)
 cube(o,"lift_top_wood",(w,d,3.6),(0,0,h-top+1.8),m,2.2)
 soft(o,"seat_top_cushion",(w-3,d-3,4.4),(0,0,h-2.2),cloth,2.1)
 for s,n in ((-1,"left"),(1,"right")):
  cylinder(o,"lid_hinge_"+n,2.1,7,(s*w*.29,d/2-1.3,h-top-1.5),"brass",24,.4)
  cube(o,"chest_foot_"+n,(9,9,base),(s*(w/2-8),0,base/2),m,1.2)
 cube(o,"front_lid_pull",(w*.23,1.6,1.4),(0,-d/2-1,h-top-1.0),p["hardware"],.5)
 set_dynamic(o,support_surfaces=[{"name":"lid_seat","kind":"seat","surface_height_cm":h,"size_cm":[w-7,d-7],"center_cm":[0,0,h],"max_load_kg":140}],component_rules={"fixed_parts":["chest_end_left","chest_end_right","closed_bottom","lift_top_wood"],"removable_parts":["seat_top_cushion"],"material_slots":{"chest":"wood","cushion":"fabric","hardware":"metal"},"anchor_rules":{"hinge_mechanism_not_simulated":True}})
 return o
def install(register):
 p={"width":number("width",119,95,155,"Full lift-lid chest width"),"depth":number("depth",46,40,55,"Storage chest depth"),"height":number("height",49,44,54,"Seat finished height"),"body":choice("oak",("oak","walnut","lacquer_cream"),"Wood box"),"cushion":choice("linen_oat",("linen_oat","sofa_fabric","fabric_clay"),"Top soft pad"),"hardware":choice("brass",("brass","metal_dark"),"Hinge/front pull metal")}
 md={"bbox_cm":{"min":[-59.5,-24,0],"max":[59.5,24,49],"size":[119,48,49]},"mount":"floor","role":"storage","clearance_cm":{"front":65,"behind":12},"support_surfaces":[],"description":"True openable-looking storage chest geometry under lift lid, distinct from tilted shoe bin cabinet; seating loads not independently certified."}
 register("storage_bench","entry",entry,p,md,[{"relation":"floor","description":"Allow clear lift-lid access, do not trap under shelves."}],catalog_label_params=["width","height","cushion"])
