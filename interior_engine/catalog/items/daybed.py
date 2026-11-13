"""Single lounge daybed with three-panel low back, mattress surface and two soft end bolsters."""
from interior_engine.catalog.modeling import root,cube,soft,tapered_leg
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def single(p):
 o=root("daybed_single");l=p["length"];w=p["width"];h=p["height"];f=p["frame"];cloth=p["fabric"]
 cube(o,"raised_base",(w,l,9),(0,0,h-12),f,2.5)
 soft(o,"long_sleep_surface",(w-5,l-6,11),(0,0,h-1),cloth,3)
 back_y=w/2-5
 cube(o,"long_back_structure",(7,l-12,43),(back_y,0,h+15),f,2)
 for j in range(3):
  y=-l/3+(j*l/3)
  soft(o,"upholstered_back_pad_%d"%j,(8,l*.27,34),(back_y-2,y,h+17),cloth,2.7)
 for i,y in enumerate((-l/2+12,l/2-12)):
  soft(o,"end_roll_bolster_%d"%i,(w-16,13,12),(0,y,h+12),p["bolster"],4)
 for a,x in enumerate((-w/2+9,w/2-9)):
  for b,y in enumerate((-l/2+10,l/2-10)):
   tapered_leg(o,"timber_leg_%d_%d"%(a,b),4.8,2.9,h-16,(x,y,(h-16)/2),f)
 set_dynamic(o,support_surfaces=[{"name":"cushioned_daybed","kind":"bed","surface_height_cm":h+3,"size_cm":[w-10,l-12],"center_cm":[0,0,h+3],"max_load_kg":145}],component_rules={"fixed_parts":["raised_base","long_sleep_surface","long_back_structure"],"repeat_modules":["upholstered_back_pad_%d"%j for j in range(3)],"material_slots":{"structure":"wood","fabric":"fabric","bolsters":"fabric"}})
 return o
def install(register):
 p={"length":number("length",200,184,215,"Daybed longitudinal length"),"width":number("width",93,83,110,"Daybed seated depth"),"height":number("height",44,38,50,"Sleeping surface rise"),"frame":choice("oak",("oak","walnut","dark_wood"),"Visible timber"),"fabric":choice("linen_oat",("linen_oat","sofa_fabric","fabric_clay"),"Daybed sleep cushion/back"),"bolster":choice("sofa_fabric",("sofa_fabric","linen_oat"),"Removable roll pillows")}
 md={"bbox_cm":{"min":[-46.5,-100,0],"max":[46.5,100,80],"size":[93,200,80]},"mount":"floor","role":"sleeping","clearance_cm":{"front":65,"side":30},"support_surfaces":[],"description":"Single daybed with distinct low upholstered back, three padded segments, mattress surface and end bolsters. Converts living room into resting space."}
 register("daybed","single",single,p,md,[{"relation":"floor","description":"Long back should align with a wall while allowing full mattress access."}],catalog_label_params=["length","width","fabric"])
