"""Distinct ChatGPT-authored parametric guitar_stand/single Form."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def single(p):
 o=root("guitar_stand_single")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 for s in (-1,1):
  line(o,"front_leg_"+str(s),[(s*w*.40,-d*.38,1),(s*w*.12,0,h*.9)],12,t)
  line(o,"rear_leg_"+str(s),[(s*w*.40,d*.38,1),(s*w*.12,0,h*.9)],12,t)
  line(o,"bottom_cradle_"+str(s),[(s*w*.32,-d*.28,h*.22),(s*w*.15,-d*.20,h*.28)],11,b)
 line(o,"neck_rest",[(-w*.16,0,h*.9),(w*.16,0,h*.9)],10,b)
 cylinder(o,"fold_hinge",3,5,(0,0,h*.88),t,24,.5).rotation_euler[1]=math.pi/2
 return o

def install(register):
 install_form(register,"guitar_stand","single",single,[42, 39, 77],"Distinct original geometry for guitar_stand single",role="equipment")
