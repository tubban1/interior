"""Straight counter-height table with two box pedestals and open toe-kick."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
TOP=("oak","walnut","travertine","lacquer_cream")
def straight(p):
 o=root("counter_table_straight");w=p["width"];d=p["depth"];h=p["height"];top=p["top"];frame=p["frame"];s=p["pedestal_width"]
 cube(o,"countertop",(w,d,3.7),(0,0,h-1.85),top,3)
 for side,sign in (("left",-1),("right",1)):
  x=sign*(w/2-s/2-7)
  cube(o,"pedestal_side_outer_"+side,(2.4,d-11,h-12),(x+sign*(s/2-1.2),1,(h-12)/2+5),frame,2)
  cube(o,"pedestal_side_inner_"+side,(2.4,d-11,h-12),(x-sign*(s/2-1.2),1,(h-12)/2+5),frame,2)
  cube(o,"pedestal_back_"+side,(s-2.4,1.8,h-12),(x,d/2-5,(h-12)/2+5),frame,1)
  cube(o,"pedestal_shelf_"+side,(s-2.4,d-11,2.6),(x,1,29),frame,1)
  cube(o,"pedestal_base_"+side,(s,d-11,3),(x,1,6.5),frame,1)
  cube(o,"toe_kick_"+side,(s-1.5,1.7,6),(x,-d/2+7,3),frame,1)
 cube(o,"upper_brace",(w-2*s-20,3,6),(0,d/2-7,h-9),frame,1)
 set_dynamic(o,support_surfaces=[{"name":"countertop","kind":"table","surface_height_cm":h,"size_cm":[w-5,d-5],"center_cm":[0,0,h],"max_load_kg":45}],component_rules={"fixed_parts":["pedestal_base_left","pedestal_base_right"],"stretch_zone":["countertop","upper_brace"],"reposition_supports":["pedestal_base_left","pedestal_base_right"],"material_slots":{"top":"wood_or_stone","pedestals":"wood_or_lacquer"}})
 return o
def install(register):
 p={"width":number("width",173,145,215,"Length of freestanding counter"),"depth":number("depth",63,55,75,"Top depth"),"height":number("height",92,88,100,"Counter working height"),"pedestal_width":number("pedestal_width",34,30,42,"Width of each structural cabinet pedestal"),"top":choice("oak",TOP,"Counter surface"),"frame":choice("lacquer_cream",("lacquer_cream","lacquer_sage","oak","walnut"),"Structural pedestal finish")}
 md={"bbox_cm":{"min":[-86.5,-31.5,0],"max":[86.5,31.5,92],"size":[173,63,92]},"mount":"floor","role":"dining","clearance_cm":{"front":80,"side":40,"behind":40},"support_surfaces":[],"description":"Counter-height dining/work table with independent box pedestal structures, recessed kicks and open centre knee space."}
 register("counter_table","straight",straight,p,md,[{"relation":"floor","description":"Requires a level surface and at least 80 cm knee access on user side."}],catalog_label_params=["width","height","top"])
