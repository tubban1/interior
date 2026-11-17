"""Original independent topology: Tripod artist easel with angled uprights, adjustable canvas ledge and rear brace."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def studio(p):
 o=root("easel_studio")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 for i,s in enumerate((-1,1)):
  line(o,"front_timber_leg_%d"%i,[(s*w*.37,-d*.23,1),(s*w*.12,-d*.12,h*.96)],13,b)
 line(o,"rear_support_leg",[(0,d*.46,2),(0,-d*.10,h*.88)],12,b)
 line(o,"central_adjustment_post",[(0,-d*.15,h*.18),(0,-d*.15,h*.99)],10,b)
 cube(o,"canvas_rest_ledge",(w*.72,9,3.5),(0,-d*.18,h*.31),t,1)
 cube(o,"ledge_front_lip",(w*.72,2.2,5),(0,-d*.26,h*.34),t,.5)
 cube(o,"upper_canvas_clamp",(w*.21,8,5),(0,-d*.19,h*.82),t,1)
 line(o,"lower_cross_brace",[(-w*.25,-d*.20,h*.22),(w*.25,-d*.20,h*.22)],8,b)
 cylinder(o,"adjustment_knob",2.4,2.6,(0,-d*.27,h*.77),t,24,.3).rotation_euler[0]=math.pi/2
 return o

def install(register):
 install_form(register,"easel","studio",studio,[68, 66, 172],'Tripod artist easel with angled uprights, adjustable canvas ledge and rear brace',role="equipment")
