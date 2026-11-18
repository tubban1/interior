"""Straight counter-height table with two box pedestals and open toe-kick."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
TOP=("oak","walnut","travertine","lacquer_cream")
def straight(p):
 o=root("counter_table_straight");w=p["width"];d=p["depth"];h=p["height"];top=p["top"];frame=p["frame"];s=p["pedestal_width"]
 cube(o,"countertop",(w,d,3.7),(0,0,h-1.85),top,3)
 # 2026-11-17 repair r4 (pedestals floated 5 cm above the floor on sides/back, stopped 3.3 cm
 # under the top, flat blank backs vs open fronts, thin unconnected brace): each pedestal is now
 # a double-sided open cabinet. Both side panels stand on the floor and run 2 mm into the
 # underside of the top; a bottom board sits on recessed front AND back toe kicks; two through
 # shelves carry a rear stop lip so the back reads as finished open shelving like the front.
 under=h-3.7                      # underside of the countertop
 sh=under+.2                      # side panels overlap the top by 2 mm (no coplanar contact)
 yb=1;db=d-11                     # pedestal depth band (same as before): y -d/2+6 .. d/2-4
 yf=yb-db/2;yr=yb+db/2
 inner=s-4.8                      # clear opening between the 2.4 cm side panels
 for side,sign in (("left",-1),("right",1)):
  x=sign*(w/2-s/2-7)
  cube(o,"pedestal_side_outer_"+side,(2.4,db,sh),(x+sign*(s/2-1.2),yb,sh/2),frame,2)
  cube(o,"pedestal_side_inner_"+side,(2.4,db,sh),(x-sign*(s/2-1.2),yb,sh/2),frame,2)
  # boards are 2 mm into each side panel and 5 mm back from the front/back edges
  cube(o,"pedestal_base_"+side,(inner+.4,db-1,2.6),(x,yb,7.3),frame,1)
  cube(o,"toe_kick_"+side,(inner+.4,1.7,6.2),(x,yf+4,3.1),frame,1)
  cube(o,"toe_kick_back_"+side,(inner+.4,1.7,6.2),(x,yr-4,3.1),frame,1)
  for k,zs in enumerate((34.0,61.0)):
   nm="pedestal_shelf_"+side if k==0 else "pedestal_shelf_upper_"+side
   cube(o,nm,(inner+.4,db-1,2.6),(x,yb,zs),frame,1)
   cube(o,nm+"_rear_lip",(inner+.4,1.4,4.2),(x,yr-1.4,zs+1.3+2.1-.2),frame,.8)
  cube(o,"pedestal_top_rail_"+side,(inner+.4,2.2,5),(x,yr-1.6,under-2.5+.1),frame,.8)
 # Rear apron: a 10 cm deep-reading rail that runs 3 mm into both inner pedestal sides and 2 mm
 # into the top, tying the two pedestals together (was a 3x6 strip with 3 cm gaps each side).
 xin=w/2-7-s
 cube(o,"upper_brace",(2*xin+.6,2.2,10.2),(0,yr-2.5,under-5+.1),frame,1)
 set_dynamic(o,support_surfaces=[{"name":"countertop","kind":"table","surface_height_cm":h,"size_cm":[w-5,d-5],"center_cm":[0,0,h],"max_load_kg":45}],component_rules={"fixed_parts":["pedestal_base_left","pedestal_base_right"],"stretch_zone":["countertop","upper_brace"],"reposition_supports":["pedestal_base_left","pedestal_base_right"],"material_slots":{"top":"wood_or_stone","pedestals":"wood_or_lacquer"}})
 return o
def install(register):
 p={"width":number("width",173,145,215,"Length of freestanding counter"),"depth":number("depth",63,55,75,"Top depth"),"height":number("height",92,88,100,"Counter working height"),"pedestal_width":number("pedestal_width",34,30,42,"Width of each structural cabinet pedestal"),"top":choice("oak",TOP,"Counter surface"),"frame":choice("lacquer_cream",("lacquer_cream","lacquer_sage","oak","walnut"),"Structural pedestal finish")}
 md={"bbox_cm":{"min":[-86.5,-31.5,0],"max":[86.5,31.5,92],"size":[173,63,92]},"mount":"floor","role":"dining","clearance_cm":{"front":80,"side":40,"behind":40},"support_surfaces":[],"description":"Counter-height dining/work table with independent box pedestal structures, recessed kicks and open centre knee space."}
 register("counter_table","straight",straight,p,md,[{"relation":"floor","description":"Requires a level surface and at least 80 cm knee access on user side."}],catalog_label_params=["width","height","top"])
