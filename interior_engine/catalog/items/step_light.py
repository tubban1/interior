"""Recessed architectural step marker: rect wall can, front escutcheon and directed slit."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def recessed(p):
 o=root("step_light_recessed");w=p["width"];h=p["height"];d=p["depth"];m=p["trim"]
 # Four trim pieces frame a true aperture, with the opal lens behind the wall plane.
 recess_front=-d/2
 gap_w=w-5
 gap_h=h*.45
 gap_low=(h-gap_h)/2
 for side,z in (("lower",gap_low/2),("upper",h-gap_low/2)):
  cube(o,"faceplate_"+side,(w,1.6,gap_low),(0,recess_front+.8,z),m,.8)
 for side,x in (("left",-(w-2.5)/2),("right",(w-2.5)/2)):
  cube(o,"faceplate_"+side,(2.5,1.6,gap_h+.18),(x,recess_front+.8,h/2),m,.8)
 cube(o,"recessed_wall_can",(w-2,.8,h-2),(0,d/2-.4,h/2),"metal_dark",.55)
 for sign in (-1,1):
  cube(o,"can_side_"+str(sign),(.85,d-1.2,h-2),(sign*(w/2-1.4),.55,h/2),"metal_dark",.55)
  cube(o,"can_cap_"+str(sign),(w-2,d-1.2,.75),(0,.55,h/2+sign*(h/2-1.3)),"metal_dark",.45)
 # Set the opaque well behind the diffuser so it does not fill the aperture.
 cube(o,"recess_back_ledge",(w-1.9,.7,gap_h+.35),(0,recess_front+2.35,h/2),"metal_dark",.25)
 cube(o,"opal_linear_aperture",(gap_w-.30,.58,gap_h-.29),(0,recess_front+1.75,h/2),p["diffuser"],.3)
 for i in range(3):
  z=gap_low+(i+1)*gap_h/4
  cube(o,"directional_louvre_%d"%i,(gap_w+.32,.86,.35),(0,recess_front+.85,z),m,.2)
 set_dynamic(o,component_rules={"fixed_parts":["recessed_wall_can","faceplate_lower","faceplate_upper","faceplate_left","faceplate_right","opal_linear_aperture"],"repeat_modules":["directional_louvre_%d"%i for i in range(3)],"material_slots":{"escutcheon":"metal","diffuser":"opal_glass"},"anchor_rules":{"wall_recess_depth_cm":d,"external_wiring_unverified":True}})
 return o
def install(register):
 p={"width":number("width",23,18,34,"Recessed guide light width"),"height":number("height",10,8,15,"Exterior step faceplate height"),"depth":number("depth",9,7,12,"In-wall electrical can depth"),"trim":choice("metal_dark",("metal_dark","brass","stainless"),"Escutcheon"),"diffuser":choice("glass_opal",("glass_opal","bulb_opal"),"Diffuser finish")}
 md={"bbox_cm":{"min":[-11.5,-4.5,0],"max":[11.5,4.5,10],"size":[23,9,10]},"mount":"wall","role":"lighting","clearance_cm":{"front":10,"behind":12},"support_surfaces":[],"description":"Low recessed marker fixture with real anti-glare aperture, mounting can and three louvres; electrical installation unverified."}
 register("step_light","recessed",recessed,p,md,[{"relation":"wall","description":"Recess near step riser at approved electrical elevation with wall depth allowance."}],catalog_label_params=["width","height","trim"])
