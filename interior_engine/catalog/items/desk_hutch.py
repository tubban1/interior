"""Desktop hutch with bridge shelf, two real storage towers and open monitor clearance."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def shelf(p):
 o=root("desk_hutch_shelf");w=p["width"];d=p["depth"];h=p["height"];body=p["body"];front=p["accent"]
 cube(o,"long_bridge_top",(w,d,2.5),(0,0,h-1.25),body,1.2)
 for sx,side in ((-1,"left"),(1,"right")):
  x=sx*(w/2-2)
  cube(o,"outer_tower_end_"+side,(4,d,h),(x,0,h/2),body,1.2)
  xx=sx*(w/2-22)
  cube(o,"inner_tower_wall_"+side,(3.0,d-3,h-18),(xx,0,(h+18)/2),body,.8)
  for j in range(p["tiers"]):
   z=h-11-j*(h-25)/(p["tiers"])
   cube(o,"hutch_shelf_%s_%d"%(side,j),(18,d-6,2.0),(sx*(w/2-12),0,z),front,.6)
 cube(o,"upper_centre_back",(w-53,1.3,22),(0,d/2-.65,h-13),body,.8)
 cube(o,"upper_centre_shelf",(w-50,d-4,2.7),(0,0,h-27),front,.8)
 cube(o,"desktop_attachment_bar",(w-6,3.5,2.6),(0,d/2-2.5,2),body,.6)
 set_dynamic(o,support_surfaces=[{"name":"upper_cubby","kind":"shelf","surface_height_cm":h-27,"size_cm":[w-54,d-6],"center_cm":[0,0,h-27],"max_load_kg":8}],component_rules={"fixed_parts":["long_bridge_top","outer_tower_end_left","outer_tower_end_right"],"repeat_modules":["hutch_shelf_%s_%d"%(side,j) for side in ("left","right") for j in range(p["tiers"])],"material_slots":{"carcass":"wood","accent_shelves":"wood_or_lacquer"},"anchor_rules":{"monitor_space_min_cm":w-65,"fix_to_desk_required":True}})
 return o
def install(register):
 p={"width":number("width",120,95,155,"Desk hutch bridge total width"),"depth":number("depth",27,22,36,"Hutch shelf depth"),"height":number("height",82,69,105,"Height above desktop"),"tiers":{"type":"integer","default":3,"minimum":2,"maximum":4,"description":"Per-side open cubby shelves","unit":"count"},"body":choice("oak",("oak","walnut","lacquer_cream"),"Carcass panels"),"accent":choice("lacquer_sage",("lacquer_sage","lacquer_cream","walnut"),"Contrasting shelf faces")}
 md={"bbox_cm":{"min":[-60,-13.5,0],"max":[60,13.5,82],"size":[120,27,82]},"mount":"surface","role":"workstations","clearance_cm":{"front":20,"behind":8},"support_surfaces":[],"description":"Bridge-shaped desk hutch with two open side towers, overhead cubbies and real central monitor opening; mounting to desk not certified."}
 register("desk_hutch","shelf",shelf,p,md,[{"relation":"on","description":"Attach to stable desk with central screen clearance and no monitor obstruction."}],catalog_label_params=["width","height","tiers"])
