"""Desktop hutch with bridge shelf, two real storage towers and open monitor clearance."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def shelf(p):
 o=root("desk_hutch_shelf");w=p["width"];d=p["depth"];h=p["height"];body=p["body"];front=p["accent"]
 cube(o,"long_bridge_top",(w,d,2.5),(0,0,h-1.25),body,1.2)
 # 2026-11-17 repair r4 (inner tower walls hung from the top and stopped at z=18, 18 cm shelf
 # stubs floated between walls, centre shelf stopped 1.5 cm short of the walls, cubby back read
 # dark in front and light oak from behind): both towers are now real open bookcases standing on
 # the desktop - inner walls reach z=0 and 2 mm into the top, each tower has a bottom board and a
 # back panel, and every shelf spans wall-to-wall with 2-3 mm housed into both walls.
 under=h-2.5                         # underside of the bridge top
 xi=w/2-22                           # inner wall centre (3 cm thick)
 xo=w/2-4.1                          # inner face of the 4 cm outer end
 yf=-(d/2-1.7)                       # shelf/board fronts 2 mm behind the wall fronts (no coplanar faces)
 xa=xi+1.5;tw=xo-xa                  # tower clear opening (x from xa to xo)
 xc=(xa+xo)/2
 for sx,side in ((-1,"left"),(1,"right")):
  # ends sit 1 mm inside the top's end/front/back faces and 2 mm below its upper face
  cube(o,"outer_tower_end_"+side,(4,d-.3,h-.2),(sx*(w/2-2.1),0,(h-.2)/2),body,1.2)
  cube(o,"inner_tower_wall_"+side,(3.0,d-3,under+.2),(sx*xi,0,(under+.2)/2),body,.8)
  cube(o,"tower_bottom_"+side,(tw+.5,d/2-1.55-yf,1.8),(sx*xc,(yf+d/2-1.55)/2,1.0),body,.6)
  cube(o,"tower_back_"+side,(tw+.5,1.2,under-1.6),(sx*xc,d/2-1.0,1.8+(under-1.6)/2-.1),body,.6)
  n=p["tiers"]
  for j in range(n):
   z=1.9+(j+1)*(under-1.9)/(n+1)
   cube(o,"hutch_shelf_%s_%d"%(side,j),(tw+.5,d/2-2.6-yf,2.0),(sx*xc,(yf+d/2-2.6)/2,z),front,.6)
 # Centre cubby: shelf housed 3 mm into both inner walls; its back panel uses the uniform
 # accent finish (no wood-grain shift between its front and rear faces) and closes the cubby
 # from the shelf underside up into the bridge top.
 span=2*(xi-1.5)+.6
 cube(o,"upper_centre_shelf",(span,d/2-2.2-yf,2.7),(0,(yf+d/2-2.2)/2,h-27),front,.8)
 zb=h-27-1.35;zt=under+.2
 cube(o,"upper_centre_back",(span,1.8,zt-zb),(0,d/2-1.4,(zb+zt)/2),front,.8)
 # Rear desktop rail between the inner walls (keeps the monitor opening clear at the front).
 cube(o,"desktop_attachment_bar",(span,3.5,2.6),(0,d/2-2.5,1.4),body,.6)
 set_dynamic(o,support_surfaces=[{"name":"upper_cubby","kind":"shelf","surface_height_cm":h-27,"size_cm":[w-54,d-6],"center_cm":[0,0,h-27],"max_load_kg":8}],component_rules={"fixed_parts":["long_bridge_top","outer_tower_end_left","outer_tower_end_right"],"repeat_modules":["hutch_shelf_%s_%d"%(side,j) for side in ("left","right") for j in range(p["tiers"])],"material_slots":{"carcass":"wood","accent_shelves":"wood_or_lacquer"},"anchor_rules":{"monitor_space_min_cm":w-65,"fix_to_desk_required":True}})
 return o
def install(register):
 p={"width":number("width",120,95,155,"Desk hutch bridge total width"),"depth":number("depth",27,22,36,"Hutch shelf depth"),"height":number("height",82,69,105,"Height above desktop"),"tiers":{"type":"integer","default":3,"minimum":2,"maximum":4,"description":"Per-side open cubby shelves","unit":"count"},"body":choice("oak",("oak","walnut","lacquer_cream"),"Carcass panels"),"accent":choice("lacquer_sage",("lacquer_sage","lacquer_cream","walnut"),"Contrasting shelf faces")}
 md={"bbox_cm":{"min":[-60,-13.5,0],"max":[60,13.5,82],"size":[120,27,82]},"mount":"surface","role":"workstations","clearance_cm":{"front":20,"behind":8},"support_surfaces":[],"description":"Bridge-shaped desk hutch with two open side towers, overhead cubbies and real central monitor opening; mounting to desk not certified."}
 register("desk_hutch","shelf",shelf,p,md,[{"relation":"on","description":"Attach to stable desk with central screen clearance and no monitor obstruction."}],catalog_label_params=["width","height","tiers"])
