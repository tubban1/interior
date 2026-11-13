"""Freestanding upholstered headboard with six sewn channels and two independent anti-tip feet."""
from interior_engine.catalog.modeling import root,soft,cube,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def freestanding(p):
 o=root("headboard_freestanding");w=p["width"];h=p["height"];d=p["thickness"];f=p["upholstery"];wood=p["frame"]
 cube(o,"hard_backing",(w-6,3.8,h-23),(0,d/2-2,h/2+10),wood,2)
 soft(o,"rounded_soft_panel",(w,d-5,h-29),(0,-2.5,h/2+15),f,3.2)
 for i in range(1,7):
  x=-w/2+(w/7)*i
  line(o,"vertical_quilt_seam_%d"%i,[(x,-d/2+.3,28),(x,-d/2+.3,h-4)],2.0,p["piping"])
 for side,s in (("left",-1),("right",1)):
  x=s*(w/2-13)
  cube(o,"upright_post_"+side,(6,6,h-7),(x,d/2-1,(h-7)/2),wood,2)
  cube(o,"freestanding_foot_"+side,(7,d+25,4),(x,8,2),wood,2)
 set_dynamic(o,component_rules={"fixed_parts":["upright_post_left","upright_post_right","freestanding_foot_left","freestanding_foot_right"],"repeat_modules":["vertical_quilt_seam_%d"%i for i in range(1,7)],"stretch_zone":["rounded_soft_panel","hard_backing"],"material_slots":{"upholstery":"fabric","frame":"wood","seam":"textile"},"anchor_rules":{"tipover_certification":False}})
 return o
def install(register):
 p={"width":number("width",172,130,210,"Freestanding headboard full width"),"height":number("height",120,105,148,"Above-floor headboard overall height"),"thickness":number("thickness",13,10,17,"Upholstered thickness"),"upholstery":choice("linen_oat",("linen_oat","fabric_clay","sofa_fabric"),"Fabric upholstery"),"frame":choice("oak",("oak","walnut","dark_wood"),"Back and feet wood"),"piping":choice("cotton_white",("cotton_white","linen_oat","fabric_ink"),"Sewn channel piping")}
 md={"bbox_cm":{"min":[-86,-19,0],"max":[86,19,120],"size":[172,38,120]},"mount":"floor","role":"sleeping","clearance_cm":{"front":10,"behind":35},"support_surfaces":[],"description":"Self-supporting padded headboard with six vertically sewn channels and real outriggers; tipping and wall-fixing require product review."}
 register("headboard","freestanding",freestanding,p,md,[{"relation":"behind","description":"Behind bed frame; freestanding stabilisers must clear wall and bed feet."}],catalog_label_params=["width","height","upholstery"])
