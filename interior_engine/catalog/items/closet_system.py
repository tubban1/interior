"""Modular exposed closet: two floor uprights, top shelves, real rail and drawer base."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def rail_shelf(p):
 o=root("closet_system_rail_shelf");w=p["width"];d=p["depth"];h=p["height"];m=p["body"];metal=p["rail"];ns=p["shelves"]
 for x,n in ((-w/2+2,"left"),(w/2-2,"right")):
  cube(o,"upright_end_"+n,(4,d,h),(x,0,h/2),m,1)
  for i in range(6):
   z=50+i*(h-80)/5
   cube(o,"mount_hole_row_"+n+"_"+str(i),(1.1,1.2,1.1),(x,-d/2+.4,z),"metal_dark",.2)
 cube(o,"rear_stabiliser",(w-9,2.4,h-16),(0,d/2-1.2,h/2),m,.9)
 for i in range(ns):
  z=h-9-i*24
  cube(o,"open_folded_shelf_%d"%i,(w-10,d-8,2.5),(0,1,z),p["shelf"],1)
  cube(o,"shelf_front_lip_%d"%i,(w-11,1.8,2.8),(0,-d/2+5,z-2),m,.5)
 line(o,"clothing_hanging_bar",[(-w/2+8,-d*.11,h-62),(w/2-8,-d*.11,h-62)],13,metal)
 cube(o,"bottom_shoe_drawer",(w-11,d-8,22),(0,0,13),m,1.4)
 cube(o,"lower_pull",(w*.22,1.7,1.6),(0,-d/2+2,17),metal,.5)
 for i in range(5):
  x=-w/2+10+i*(w-20)/4
  cube(o,"shoe_slot_divider_%d"%i,(1.5,d-10,15),(x,0,14),p["shelf"],.3)
 set_dynamic(o,support_surfaces=[{"name":"folded_shelves","kind":"shelf","surface_height_cm":h-9,"size_cm":[w-11,d-9],"center_cm":[0,1,h-9],"max_load_kg":18}],component_rules={"fixed_parts":["upright_end_left","upright_end_right","clothing_hanging_bar"],"repeat_modules":["open_folded_shelf_%d"%i for i in range(ns)],"material_slots":{"case":"wood_or_lacquer","shelves":"wood","hanging_rail":"metal"},"anchor_rules":{"anti_tip_wall_anchors_required":True}})
 return o
def install(register):
 p={"width":number("width",145,115,200,"Clothes rail bay full width"),"depth":number("depth",55,48,70,"Wardrobe system depth"),"height":number("height",219,190,248,"Open closet panel height"),"shelves":{"type":"integer","default":3,"minimum":2,"maximum":4,"description":"True upper shelves in clothing bay","unit":"count"},"body":choice("lacquer_cream",("lacquer_cream","oak","walnut"),"Open wardrobe framework"),"shelf":choice("oak",("oak","walnut","lacquer_sage"),"Independent storage boards"),"rail":choice("brass",("brass","stainless","metal_dark"),"Continuous clothing hanger rod")}
 md={"bbox_cm":{"min":[-72.5,-27.5,0],"max":[72.5,27.5,219],"size":[145,55,219]},"mount":"floor","role":"storage","clearance_cm":{"front":95,"behind":8},"support_surfaces":[],"description":"Exposed clothing wardrobe bay with real clothes rail, folded shelves, ventilated open front and separate shoe-drawer storage. Wall bracing required."}
 register("closet_system","rail_shelf",rail_shelf,p,md,[{"relation":"against_wall","description":"Fix tall wardrobe uprights against wall with user-accessible clothes hanging front."}],catalog_label_params=["width","height","shelves"])
