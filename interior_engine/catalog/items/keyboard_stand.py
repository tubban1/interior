"""Distinct ChatGPT-authored parametric keyboard_stand/X_frame Form."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def X_frame(p):
 o=root("keyboard_stand_X_frame")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 for s in (-1,1):
  line(o,"crossed_front_"+str(s),[(s*w*.44,-d*.27,3),(-s*w*.40,-d*.27,h*.86)],13,t)
  line(o,"crossed_rear_"+str(s),[(s*w*.44,d*.27,3),(-s*w*.40,d*.27,h*.86)],13,t)
  line(o,"top_support_"+str(s),[(s*w*.38,-d*.39,h*.86),(s*w*.38,d*.39,h*.86)],11,b)
  line(o,"ground_foot_"+str(s),[(s*w*.44,-d*.40,3),(s*w*.44,d*.40,3)],11,b)
 cylinder(o,"center_lock",4,7,(0,0,h*.45),b,24,.5).rotation_euler[0]=math.pi/2
 return o

def install(register):
 install_form(register,"keyboard_stand","X_frame",X_frame,[91, 47, 89],"Distinct original geometry for keyboard_stand X_frame",role="equipment")
