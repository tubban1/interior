"""ChatGPT-authored original topology for fence_gate_latch/manual; non-certified visual model."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def manual(p):
 o=root("fence_gate_latch_manual")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]

 cube(o,"mounting_backplate",(w*.22,d*.32,h*.90),(-w*.32,0,h*.52),b,1)
 cube(o,"gate_keeper_plate",(w*.22,d*.35,h*.68),(w*.32,0,h*.49),b,1)
 cylinder(o,"sliding_horizontal_bolt",h*.09,w*.70,(0,0,h*.55),t,24,.5).rotation_euler[1]=math.pi/2
 cube(o,"bolt_handle",(w*.13,d*.25,h*.20),(-w*.08,-d*.10,h*.72),t,.5)
 for x in (-w*.32,w*.32):
  for z in (h*.25,h*.75):
   cylinder(o,"fastener_%s_%s"%(int(x>0),int(z>h*.5)),w*.028,h*.04,(x,-d*.17,z),t,16,.2)

 return o

def install(register):
 install_form(register,"fence_gate_latch","manual",manual,[18, 9, 12],'Manual gate latch with keeper, striker and bolt',role='equipment')
