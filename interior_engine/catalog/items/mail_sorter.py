"""Desktop mail sorter with real stepped pockets, dividers and message slot."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def tabletop(p):
 o=root("mail_sorter_tabletop");w=p["width"];d=p["depth"];h=p["height"];n=p["slots"];m=p["wood"]
 cube(o,"base_plank",(w,d,2.4),(0,0,1.2),m,1.1)
 cube(o,"back_board",(w,1.8,h-2.4),(0,d/2-.9,(h+2.4)/2),m,1.3)
 for side,s in (("left",-1),("right",1)):
  cube(o,"side_end_"+side,(2.3,d,h-2.4),(s*(w/2-1.15),0,(h+2.4)/2),m,1.3)
 for i in range(1,n):
  x=-w/2+(w/n)*i
  cube(o,"letter_divider_%02d"%i,(1.4,d-2.5,h-7),(x,-.7,(h-7)/2+2),p["dividers"],.8)
 for j in range(n):
  x=-w/2+(j+.5)*w/n
  cube(o,"label_strip_%02d"%j,(w/n-3,1,.9),(x,-d/2+.7,3.8),p["labels"],.2)
 for i,z in enumerate((h*.38,h*.70)):
  cube(o,"stepped_back_ledge_%d"%i,(w-5,3,1.4),(0,d*.12,z),m,.6)
 set_dynamic(o,component_rules={"fixed_parts":["base_plank","back_board","side_end_left","side_end_right"],"repeat_modules":["letter_divider_%02d"%i for i in range(1,n)],"material_slots":{"wood":"wood","dividers":"wood_or_lacquer","label":"colour_proxy"}})
 return o
def install(register):
 p={"width":number("width",40,30,60,"Desktop organizer span"),"depth":number("depth",24,20,35,"Tray outside depth"),"height":number("height",27,22,37,"Rear vertical organizer height"),"slots":{"type":"integer","default":5,"minimum":3,"maximum":7,"description":"Actual file-pocket count","unit":"count"},"wood":choice("oak",("oak","walnut","lacquer_cream"),"Frame wood"),"dividers":choice("lacquer_sage",("lacquer_sage","oak","walnut"),"Inner separator finish"),"labels":choice("brass",("brass","metal_dark","lacquer_cream"),"Blank label plates")}
 md={"bbox_cm":{"min":[-20,-12,0],"max":[20,12,27],"size":[40,24,27]},"mount":"surface","role":"storage","clearance_cm":{"front":25,"side":5},"support_surfaces":[],"description":"Desktop open letter organiser with five real pockets, independent dividers, shallow back ledges and blank label bars."}
 register("mail_sorter","tabletop",tabletop,p,md,[{"relation":"on","description":"Place on flat desk or shelf; keep paper slots accessible."}],catalog_label_params=["width","slots","wood"])
