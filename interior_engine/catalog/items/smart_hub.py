"""Home smart hub / smart speaker: fabric-wrapped acoustic cylinder on a slim recessed rubber
foot, topped by a rounded cap with a glowing light ring, a round black touch glass carrying
control marks, and four microphone pin-holes.

2026-11-18 repair r11 (review: no grille, LED ring or mic holes discernible, read as a plain
canister/stool; a 3-4 cm dark base and min z 1.19; top disc same colour as the body): the body
is acoustic fabric (Form-local choice from the body option: sage -> sofa_fabric, cream ->
linen_oat, oak -> fabric_ochre, metal_dark -> fabric_ink), the base is a 1 cm recessed foot
standing on z=0, and the cap carries a lit blue ring, a black glass touch face with light
control marks and dark mic holes.
"""
import math
from interior_engine.catalog.modeling import root,cylinder,cube
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.tableware import material_variant

FABRIC={"lacquer_sage":"sofa_fabric","lacquer_cream":"linen_oat","oak":"fabric_ochre","metal_dark":"fabric_ink"}


def tabletop(p):
 o=root("smart_hub_tabletop");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 material_variant("glass_opal","smart_hub_light_ring_r11",color="#7FC8EE",rough=.2)
 r=min(w,d)*.43
 ztop=h-.1;zc1=ztop-.3;zc0=zc1-1.6
 cylinder(o,"recessed_rubber_foot",r*.93,1.0,(0,0,.5),"rubber_black",64,1.5)
 cylinder(o,"acoustic_fabric_body",r-.05,zc0+.1-.8,(0,0,(zc0+.1+.8)/2),FABRIC.get(b,"sofa_fabric"),96,3)
 cylinder(o,"top_cap",r,zc1-zc0,(0,0,(zc0+zc1)/2),b,96,4)
 cylinder(o,"light_ring",r*.87,.3,(0,0,zc1),"smart_hub_light_ring_r11",96,.8)
 cylinder(o,"touch_glass",r*.78,.3,(0,0,zc1+.1),"glass_ceramic_black",96,.8)
 # control marks on the glass: volume -, volume +, action dot, mic-off dot
 zm=zc1+.27
 rm=r*.48
 cube(o,"touch_mark_minus",(1.0,.18,.06),(-rm,0,zm),"metal_light",0)
 cube(o,"touch_mark_plus_h",(1.0,.18,.06),(rm,0,zm),"metal_light",0)
 cube(o,"touch_mark_plus_v",(.18,1.0,.05),(rm,0,zm-.01),"metal_light",0)
 cylinder(o,"touch_mark_action",.28,.06,(0,-rm,zm),"metal_light",24,0)
 cylinder(o,"touch_mark_mic",.28,.06,(0,rm,zm),"berry_red",24,0)
 # four microphone pin-holes on the cap rim, between the ring and the edge
 rh=r*.907
 for k in range(4):
  a=math.pi/4+k*math.pi/2
  cylinder(o,"microphone_hole_%d"%k,.13,.1,(rh*math.cos(a),rh*math.sin(a),zc1),"rubber_black",16,0)
 return o


def _measured(register):
 """install_form reports the nominal box; the hub is r = 0.43 x min(width, depth)."""
 def reg(family,form,fn,params,md,*a,**k):
  md=dict(md,bbox_cm={"min":[-6.45,-6.45,0.0],"max":[6.45,6.45,16.9],"size":[12.9,12.9,16.9]})
  return register(family,form,fn,params,md,*a,**k)
 return reg


def install(register):install_form(_measured(register),"smart_hub","tabletop",tabletop,(15,15,17),"Compact smart-home hub with cylindrical body, acoustic perforation, touch top and indicator ring",role="equipment")
