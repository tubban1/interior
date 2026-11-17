"""Original independent topology: Full-size training football goal frame with tensioned mesh grid and rear supports."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def fixed(p):
 o=root("football_goal_fixed")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 for s in (-1,1):
  line(o,"upright_%d"%s,[(s*w*.49,-d*.45,0),(s*w*.49,-d*.45,h*.95)],15,t)
 line(o,"crossbar",[(-w*.49,-d*.45,h*.95),(w*.49,-d*.45,h*.95)],15,t)
 for s in (-1,1):
  line(o,"back_tension_support_%d"%s,[(s*w*.49,-d*.45,h*.95),(s*w*.49,d*.46,h*.75),(s*w*.49,d*.46,2)],7,t)
 line(o,"back_ground_rail",[(-w*.49,d*.46,2),(w*.49,d*.46,2)],7,t)
 for i in range(15):
  x=-w*.48+i*w*.96/14
  line(o,"net_vertical_%02d"%i,[(x,-d*.45,h*.94),(x,d*.46,h*.73),(x,d*.46,3)],1.0,b)
 for j in range(9):
  z=3+j*h*.91/8
  line(o,"net_horizontal_%02d"%j,[(-w*.48,-d*.45+(d*.91*(1-z/h)),z),(w*.48,-d*.45+(d*.91*(1-z/h)),z)],1,b)
 for i in range(6):
  y=-d*.44+i*d*.90/5
  line(o,"net_roof_strip_%02d"%i,[(-w*.48,y,h*.95-i*h*.19/5),(w*.48,y,h*.95-i*h*.19/5)],1,b)
 return o

def install(register):
 install_form(register,"football_goal","fixed",fixed,[240, 105, 160],'Full-size training football goal frame with tensioned mesh grid and rear supports',role="equipment")
