"""Recessed architectural step marker: rect wall can, front escutcheon and directed slit."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def recessed(p):
 o=root("step_light_recessed");w=p["width"];h=p["height"];d=p["depth"];m=p["trim"]
 cube(o,"recessed_wall_can",(w-2,d-2,h-2),(0,1,h/2),"metal_dark",1.0)
 cube(o,"front_face_plate",(w,1.6,h),(0,-d/2+.8,h/2),m,1.0)
 cube(o,"dark_anti_glare_inset",(w-5,.65,h*.45),(0,-d/2-.15,h*.50),"metal_dark",.3)
 cube(o,"opal_linear_aperture",(w-8,.70,h*.18),(0,-d/2-.6,h*.39),p["diffuser"],.5)
 for i in range(3):
  z=h*.30+i*h*.1
  cube(o,"directional_louvre_%d"%i,(w-7,.9,.45),(0,-d/2-.75,z),m,.2)
 set_dynamic(o,component_rules={"fixed_parts":["recessed_wall_can","front_face_plate","opal_linear_aperture"],"repeat_modules":["directional_louvre_%d"%i for i in range(3)],"material_slots":{"escutcheon":"metal","diffuser":"opal_glass"},"anchor_rules":{"wall_recess_depth_cm":d,"external_wiring_unverified":True}})
 return o
def install(register):
 p={"width":number("width",23,18,34,"Recessed guide light width"),"height":number("height",10,8,15,"Exterior step faceplate height"),"depth":number("depth",9,7,12,"In-wall electrical can depth"),"trim":choice("metal_dark",("metal_dark","brass","stainless"),"Escutcheon"),"diffuser":choice("glass_opal",("glass_opal","bulb_opal"),"Diffuser finish")}
 md={"bbox_cm":{"min":[-11.5,-4.5,0],"max":[11.5,4.5,10],"size":[23,9,10]},"mount":"wall","role":"lighting","clearance_cm":{"front":10,"behind":12},"support_surfaces":[],"description":"Low recessed marker fixture with real anti-glare aperture, mounting can and three louvres; electrical installation unverified."}
 register("step_light","recessed",recessed,p,md,[{"relation":"wall","description":"Recess near step riser at approved electrical elevation with wall depth allowance."}],catalog_label_params=["width","height","trim"])
