"""Distinct ChatGPT-authored parametric highchair/baby Form."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def baby(p):
 o=root("highchair_baby")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 soft(o,"raised_seat",(w*.7,d*.58,5),(0,d*.06,h*.60),b,2)
 soft(o,"backrest",(w*.69,5,h*.29),(0,d*.31,h*.78),b,2)
 cube(o,"feeding_tray",(w*.9,d*.53,3),(0,-d*.27,h*.69),t,1.5)
 for s in (-1,1):
  for q in (-1,1):
   line(o,"splayed_leg_%d_%d"%(s,q),[(s*w*.41,q*d*.4,1),(s*w*.28,q*d*.22,h*.60)],12,t)
  line(o,"safety_arm_"+str(s),[(s*w*.33,d*.25,h*.71),(s*w*.33,-d*.31,h*.71)],9,b)
 line(o,"footrest",[(-w*.3,-d*.27,h*.27),(w*.3,-d*.27,h*.27)],9,t)
 return o

def install(register):
 install_form(register,"highchair","baby",baby,[58, 62, 100],"Distinct original geometry for highchair baby",role="equipment")
