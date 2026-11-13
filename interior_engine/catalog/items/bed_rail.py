"""Decorative full-length attachable bed rail with repeated inset balusters and bracket mounts."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def decorative(p):
 o=root("bed_rail_decorative");l=p["length"];h=p["height"];t=p["thickness"];m=p["wood"];count=p["slats"]
 cube(o,"full_length_upper_rail",(l,t,6),(0,0,h-3),m,2)
 cube(o,"full_length_lower_rail",(l,t,6),(0,0,8),m,2)
 for x,name in ((-l/2+3.5,"head"),(l/2-3.5,"foot")):
  cube(o,"main_end_post_"+name,(7,t+1,h),(x,0,h/2),m,2)
  cube(o,"concealed_mount_"+name,(9,t+5,4),(x,t/2+1,5),p["hardware"],.8)
 for i in range(count):
  x=-l/2+12+i*(l-24)/(count-1)
  cube(o,"decorative_infill_slat_%02d"%i,(3,t-1,h-18),(x,0,(h+10)/2),m,1)
 set_dynamic(o,component_rules={"fixed_parts":["full_length_upper_rail","full_length_lower_rail","main_end_post_head","main_end_post_foot"],"repeat_modules":["decorative_infill_slat_%02d"%i for i in range(count)],"reposition_supports":["concealed_mount_head","concealed_mount_foot"],"material_slots":{"wood":"wood","brackets":"metal"},"anchor_rules":{"attached_bed_rail_only":True,"falls_protection_unverified":True}})
 return o
def install(register):
 p={"length":number("length",195,175,215,"Decorative side rail physical length"),"height":number("height",48,40,58,"Decorative panel overall rise"),"thickness":number("thickness",7,6,9,"Rail outside thickness"),"slats":{"type":"integer","default":9,"minimum":7,"maximum":13,"description":"Actual spaced vertical slats","unit":"count"},"wood":choice("oak",("oak","walnut","dark_wood"),"Decorative wood"),"hardware":choice("metal_dark",("metal_dark","brass"),"Bed frame attachment proxy")}
 md={"bbox_cm":{"min":[-97.5,-5,0],"max":[97.5,5,48],"size":[195,10,48]},"mount":"floor","role":"sleeping","clearance_cm":{"front":10,"behind":8},"support_surfaces":[],"description":"Decorative structural bed side rail with distributed infill slats and end bolts; not a certified child safety barrier."}
 register("bed_rail","decorative",decorative,p,md,[{"relation":"along","description":"Attach along compatible bed side by independently verified mounting hardware."}],catalog_label_params=["length","height","wood"])
