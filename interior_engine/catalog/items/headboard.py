"""Freestanding upholstered headboard with seven tailored channels and reinforced feet."""
from interior_engine.catalog.modeling import root,soft,cube,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def freestanding(p):
 o=root("headboard_freestanding");w=p["width"];h=p["height"];d=p["thickness"];f=p["upholstery"];wood=p["frame"]
 bt=3.8;ov=.4;pb=24.0   # backing thickness, pad-into-backing overlap, pad bottom height
 # Oak back board runs low, below the pad, and carries both posts: the pad is pressed against it.
 cube(o,"hard_backing",(w-6,bt,h-14-2),(0,d/2-bt/2,14+(h-16)/2),wood,2)
 # Seven separate channel pillows (real grooves between them) instead of one flat slab.
 n=7;cw=w/n;pt=d-bt+ov
 for i in range(n):
  x=-w/2+cw*(i+.5)
  soft(o,"channel_pad_%d"%i,(cw+.2,pt,h-pb),(x,-d/2+pt/2,pb+(h-pb)/2),f,1.3)
 # Piping lies inside the grooves and stops inside the pad, so no tube ends hang below it.
 for i in range(1,n):
  x=-w/2+cw*i
  line(o,"vertical_quilt_seam_%d"%i,[(x,-d/2-.08,pb+3),(x,-d/2-.08,h-3)],.65,p["piping"])
 for side,s in (("left",-1),("right",1)):
  x=s*(w/2-14)
  # Post: full-height, 7 cm wide, half sunk into the backing board; foot overlaps the post base.
  cube(o,"upright_post_"+side,(7,bt+3,h-9),(x,d/2-(bt+3)/2+1.5,(h-9)/2),wood,2)
  cube(o,"freestanding_foot_"+side,(7,d+25,4),(x,8,2),wood,2)
  # A solid joined foot socket closes the dark right-hand post/foot slit
  # found by independent 2026-11-13 Codex Vision review.
  cube(o,"foot_post_socket_"+side,(8.4,8.5,7.5),(x,5.5,5.5),wood,1.5)
 set_dynamic(o,component_rules={"fixed_parts":["upright_post_left","upright_post_right","freestanding_foot_left","freestanding_foot_right"],"repeat_modules":["vertical_quilt_seam_%d"%i for i in range(1,n)],"stretch_zone":["channel_pad_%d"%i for i in range(n)]+["hard_backing"],"material_slots":{"upholstery":"fabric","frame":"wood","seam":"textile"},"anchor_rules":{"tipover_certification":False}})
 return o
def install(register):
 p={"width":number("width",172,130,210,"Freestanding headboard full width"),"height":number("height",120,105,148,"Above-floor headboard overall height"),"thickness":number("thickness",13,10,17,"Upholstered thickness"), "upholstery":choice("cotton",("cotton","linen_oat","fabric_clay","sofa_fabric"),"Fabric upholstery"),"frame":choice("oak",("oak","walnut","dark_wood"),"Back and feet wood"),"piping":choice("cotton_white",("cotton_white","linen_oat","fabric_ink"),"Sewn channel piping")}
 md={"bbox_cm":{"min":[-86,-19,0],"max":[86,19,120],"size":[172,38,120]},"mount":"floor","role":"sleeping","clearance_cm":{"front":10,"behind":35},"support_surfaces":[],"description":"Self-supporting padded headboard with seven vertically sewn channels and real outriggers; tipping and wall-fixing require product review."}
 register("headboard","freestanding",freestanding,p,md,[{"relation":"behind","description":"Behind bed frame; freestanding stabilisers must clear wall and bed feet."}],catalog_label_params=["width","height","upholstery"])
