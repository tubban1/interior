"""Floating hallway console with real wall-anchor plates, shallow drawer and angled steel brackets."""
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def floating(p):
 o=root("hallway_console_floating");w=p["width"];d=p["depth"];h=p["mount_height"];m=p["top"];f=p["brackets"]
 cube(o,"slim_wall_console_top",(w,d,3.4),(0,0,h-1.7),m,2)
 cube(o,"drawers_carcass",(w-5,d-4,12),(0,0,h-10),m,1.2)
 for i,s in enumerate((-1,1)):
  x=s*(w*.27)
  cube(o,"front_drawer_%d"%i,(w*.45,2,8.5),(x,-d/2-1,h-10),p["front"],1)
  cube(o,"drawer_pull_%d"%i,(w*.16,1.3,1.2),(x,-d/2-2.3,h-8),"brass",.3)
  xx=s*(w/2-14)
  cube(o,"wall_fix_plate_%d"%i,(7,2,18),(xx,d/2-1,h-16),f,.8)
  line(o,"triangulated_wall_arm_%d"%i,[(xx,d/2-1,h-17),(xx,-d/2+4,h-12),(xx,d/2-1,h-6)],16,f)
 set_dynamic(o,support_surfaces=[{"name":"console_top","kind":"shelf","surface_height_cm":h,"size_cm":[w-6,d-5],"center_cm":[0,0,h],"max_load_kg":0}],component_rules={"fixed_parts":["slim_wall_console_top","drawers_carcass"],"reposition_supports":["triangulated_wall_arm_0","triangulated_wall_arm_1"],"material_slots":{"console":"wood","drawers":"wood_or_lacquer","wall_brackets":"metal"},"anchor_rules":{"wall_anchor_engineering_required":True}})
 return o
def install(register):
 p={"width":number("width",136,105,180,"Wall console full width"),"depth":number("depth",32,25,40,"Slim projecting shelf depth"),"mount_height":number("mount_height",79,69,92,"Top of wall console above floor"),"top":choice("oak",("oak","walnut","lacquer_cream"),"Wall furniture wood"),"front":choice("lacquer_sage",("lacquer_sage","lacquer_cream","walnut"),"Drawer faceboards"),"brackets":choice("metal_dark",("metal_dark","brass","stainless"),"Hidden supporting steel")}
 md={"bbox_cm":{"min":[-68,-18,0],"max":[68,18,79],"size":[136,36,79]},"mount":"wall","role":"storage","clearance_cm":{"front":70,"below":65},"support_surfaces":[],"description":"Wall-mounted floating foyer console with two distinct drawer fronts, steel triangular brackets and supported stone/wood top; structural wall anchoring unverified."}
 register("hallway_console","floating",floating,p,md,[{"relation":"wall","description":"Secure using engineering-approved anchors at working height and clear open corridor."}],catalog_label_params=["width","mount_height","front"])
