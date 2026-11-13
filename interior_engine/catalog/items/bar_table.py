"""Actual raised breakfast bar: fixed-section legs, apron and full-length footrest."""
from interior_engine.catalog.modeling import root,cube,tapered_leg,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
WOODS=("oak","walnut","dark_wood")
def rect(p):
 o=root("bar_table_rect");w=p["width"];d=p["depth"];h=p["height"];wood=p["frame"];top=p["top"]
 cube(o,"raised_bar_top",(w,d,3.6),(0,0,h-1.8),top,4)
 lx=w/2-7;ly=d/2-7
 for a,x in enumerate((-lx,lx)):
  for b,y in enumerate((-ly,ly)):
   tapered_leg(o,"leg_%d_%d"%(a,b),5.0,3.1,h-3.6,(x,y,(h-3.6)/2),wood,12)
 for y,name in ((-ly,"front"),(ly,"rear")):
  cube(o,"upper_apron_"+name,(2*lx,3.1,8),(0,y,h-8),wood,1.5)
 for x,name in ((-lx,"left"),(lx,"right")):
  cube(o,"upper_apron_"+name,(3.1,2*ly,8),(x,0,h-8),wood,1.5)
 # Round brass foot tube on the stool side, with a matching-height wood stretcher on the rear and
 # side stretchers so the lower frame is one balanced ring (was brass front / low wood rear only).
 line(o,"cross_footrail",[(-lx-1,-ly,30),(lx+1,-ly,30)],11,p["footrail"])
 cube(o,"lower_frame_stretcher",(2*lx,2.6,3.3),(0,ly,30),wood,1.1)
 for x,name in ((-lx,"left"),(lx,"right")):
  cube(o,"side_stretcher_"+name,(2.6,2*ly,3.3),(x,0,30),wood,1.1)
 set_dynamic(o,support_surfaces=[{"name":"worktop","kind":"table","surface_height_cm":h,"size_cm":[w-5,d-5],"center_cm":[0,0,h],"max_load_kg":45}],
 component_rules={"fixed_parts":["leg_0_0","leg_0_1","leg_1_0","leg_1_1"],"stretch_zone":["raised_bar_top","upper_apron_front","upper_apron_rear","cross_footrail"],"reposition_supports":["leg_0_0","leg_0_1","leg_1_0","leg_1_1"],"material_slots":{"top":"wood","frame":"wood","footrest":"metal"}})
 return o
def install(register):
 p={"width":number("width",126,105,175,"Overall bar length"),"depth":number("depth",54,48,69,"Countertop depth"),"height":number("height",103,92,110,"Bar surface from floor"),"top":choice("oak",WOODS,"Solid bar top"),"frame":choice("walnut",WOODS,"Fixed-section legs and apron"),"footrail":choice("brass",("brass","metal_dark","stainless"),"Fixed tubular foot rail finish")}
 md={"bbox_cm":{"min":[-63,-27,0],"max":[63,27,103],"size":[126,54,103]},"mount":"floor","role":"dining","clearance_cm":{"front":75,"side":35,"behind":35},"support_surfaces":[],"description":"High bar table with four solid wood legs, load-bearing aprons and real foot bar; no claimed structural certification."}
 register("bar_table","rect",rect,p,md,[{"relation":"floor","description":"Place on level floor with stool access in front; separate stools required."}],catalog_label_params=["width","depth","height"])
