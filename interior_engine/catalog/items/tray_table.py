"""Removable lipped tray rests on a frame with four outriggers and side handles."""
from interior_engine.catalog.modeling import root,cube,tapered_leg,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def removable_tray(p):
 o=root("tray_table_removable_tray");w=p["width"];d=p["depth"];h=p["height"];t=p["tray"];f=p["frame"]
 cube(o,"lift_out_tray_floor",(w,d,1.8),(0,0,h-.9),t,2.0)
 for y,n in ((-d/2+1.3,"front"),(d/2-1.3,"rear")):
  cube(o,"tray_wall_"+n,(w,2.6,5),(0,y,h+1.5),t,2.0)
 for x,n in ((-w/2+1.3,"left"),(w/2-1.3,"right")):
  cube(o,"tray_wall_"+n,(2.6,d-5.2,5),(x,0,h+1.5),t,2.0)
 for x,name in ((-w/2,"left"),(w/2,"right")):
  cube(o,"tray_handle_"+name,(6,12,1.3),(x,0,h+4.5),f,1.3)
 x=w/2-5;y=d/2-5;leg_h=h-3.6
 for i,sx in enumerate((-1,1)):
  for j,sy in enumerate((-1,1)):
   tapered_leg(o,"stand_leg_%d_%d"%(i,j),3.8,2.5,leg_h,(sx*x,sy*y,leg_h/2),f)
 for yy,n in ((-y,"front"),(y,"rear")):
  cube(o,"frame_rail_"+n,(2*x,2.5,3.3),(0,yy,h-5),f,1)
 for xx,n in ((-x,"left"),(x,"right")):
  cube(o,"frame_side_"+n,(2.5,2*y,3.3),(xx,0,h-5),f,1)
 set_dynamic(o,support_surfaces=[{"name":"tray","kind":"tray","surface_height_cm":h,"size_cm":[w-7,d-7],"center_cm":[0,0,h],"max_load_kg":8}],component_rules={"fixed_parts":["stand_leg_0_0","stand_leg_0_1","stand_leg_1_0","stand_leg_1_1"],"removable_parts":["lift_out_tray_floor","tray_wall_front","tray_wall_rear","tray_wall_left","tray_wall_right"],"material_slots":{"removable_tray":"wood","stand":"wood_or_metal"}})
 return o
def install(register):
 p={"width":number("width",57,46,69,"Tray outside width"),"depth":number("depth",39,32,49,"Tray outside depth"),"height":number("height",57,47,68,"Tray floor top height"),"tray":choice("oak",("oak","walnut","lacquer_cream"),"Tray finish"),"frame":choice("walnut",("walnut","oak","metal_dark"),"Support frame finish")}
 md={"bbox_cm":{"min":[-30,-25,0],"max":[30,25,62],"size":[60,50,62]},"mount":"floor","role":"occasional_table","clearance_cm":{"perimeter":20},"support_surfaces":[],"description":"Lift-out tray with independent raised rails and gripping handles, resting on fixed structural stand. Removal action not claimed as browser feature."}
 register("tray_table","removable_tray",removable_tray,p,md,[{"relation":"beside","description":"Place as a portable drinks table; tray should be removed before carrying."}],catalog_label_params=["width","depth","tray"])
