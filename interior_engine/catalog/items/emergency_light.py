"""Ceiling-mounted dual-head emergency luminaire with two directional flood heads and indicator."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def ceiling(p):
 o=root("emergency_light_ceiling");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cube(o,"central_battery_housing",(w*.48,d*.75,h*.53),(0,0,h*.66),b,2)
 cube(o,"ceiling_mounting_plate",(w*.63,d*.9,1.5),(0,0,h-.75),t,.5)
 for sx in (-1,1):
  cylinder(o,"adjustable_pivot_%s"%sx,2.5,5,(sx*w*.27,0,h*.62),t,20,.5)
  head=cylinder(o,"directional_lamp_%s"%sx,d*.27,5,(sx*w*.35,-d*.19,h*.42),b,32,1);head.rotation_euler[0]=math.pi/2
  lens=cylinder(o,"diffuser_%s"%sx,d*.22,.8,(sx*w*.35,-d*.43,h*.42),"lacquer_cream",32,.3);lens.rotation_euler[0]=math.pi/2
 cylinder(o,"charge_status_led",.9,.8,(0,-d*.4,h*.66),"brass",16,.2).rotation_euler[0]=math.pi/2
 return o
def install(register):
 install_form(register,"emergency_light","ceiling",ceiling,[38,14,13],"Ceiling-mounted dual-head emergency luminaire with two directional flood heads and indicator",role="lighting")
