"""Hallway shoe cabinet with two tilted shoe-bin fronts under a genuinely cushioned seat."""
from interior_engine.catalog.modeling import root,cube,soft
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def bench(p):
 o=root("shoe_cabinet_bench");w=p["width"];d=p["depth"];h=p["height"];m=p["body"];u=p["upholstery"]
 seat=7;cab=h-seat
 for sx,side in ((-1,"left"),(1,"right")):
  cube(o,"box_side_"+side,(2.2,d,cab),(sx*(w/2-1.1),0,cab/2),m,1)
 for z,n in ((2.2,"bottom"),(cab-1.2,"top")):
  cube(o,"box_"+n,(w-4.4,d-2.2,2.3),(0,0,z),m,1)
 cube(o,"rear_back_board",(w-4.4,1.3,cab-4.4),(0,d/2-.65,cab/2),m,.6)
 for j,z in enumerate((cab*.26,cab*.67)):
  cube(o,"angled_shoe_front_%d"%j,(w-8,2.2,cab*.38),(0,-d/2-1,z),p["front"],1.2)
  cube(o,"front_grip_%d"%j,(w*.24,1.2,1.4),(0,-d/2-2.3,z+cab*.13),"brass",.4)
  cube(o,"bin_shelf_%d"%j,(w-10,d*.72,2.1),(0,1,z-cab*.14),m,.8)
 soft(o,"removable_seat_cushion",(w-3,d-3,seat),(0,0,h-seat/2),u,2.3)
 for sx,side in ((-1,"left"),(1,"right")):
  cube(o,"level_foot_"+side,(8,7,1.5),(sx*(w/2-7),0,.75),"metal_dark",.5)
 set_dynamic(o,support_surfaces=[{"name":"seat","kind":"seat","surface_height_cm":h,"size_cm":[w-8,d-7],"center_cm":[0,0,h],"max_load_kg":130}],component_rules={"fixed_parts":["box_side_left","box_side_right","removable_seat_cushion"],"repeat_modules":["angled_shoe_front_0","angled_shoe_front_1"],"material_slots":{"carcass":"wood","fronts":"wood_or_lacquer","upholstery":"fabric"},"anchor_rules":{"shoe_bin_hinges_not_animated":True}})
 return o
def install(register):
 p={"width":number("width",108,87,138,"Shoe bench full width"),"depth":number("depth",38,34,48,"Shoe bench depth"),"height":number("height",51,46,57,"Top cushion seat height"),"body":choice("oak",("oak","walnut","lacquer_cream"),"Support carcass"),"front":choice("lacquer_sage",("lacquer_sage","lacquer_cream","walnut"),"Tilt-front shoe covers"),"upholstery":choice("linen_oat",("linen_oat","fabric_clay","sofa_fabric"),"Top upholstery")}
 md={"bbox_cm":{"min":[-54,-20,0],"max":[54,20,51],"size":[108,40,51]},"mount":"floor","role":"storage","clearance_cm":{"front":70,"behind":5},"support_surfaces":[],"description":"Closed two-bin shoe storage with hinged-front proxy trays and thick upholstered top; distinct from open shoe-rack bench."}
 register("shoe_cabinet","bench",bench,p,md,[{"relation":"floor","description":"Leave front opening access and support against hallway wall if necessary."}],catalog_label_params=["width","height","front"])
