"""ChatGPT-authored independent geometry pet_feeder/single."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def single(p):
 o=root("pet_feeder_single")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 soft(o,"weighted_base",(w,d,4),(0,0,2),b,1.3)
 for s in (-1,1):
  cylinder(o,"bowl_"+str(s),d*.24,5,(s*w*.24,0,h*.57),t,48,1)
  cylinder(o,"bowl_interior_"+str(s),d*.20,1,(s*w*.24,0,h*.59),"lacquer_cream",48,.3)
  for q in (-1,1):
   line(o,"bowl_stand_%d_%d"%(s,q),[(s*w*.24+q*d*.18,0,4),(s*w*.24+q*d*.18,0,h*.52)],5,t)
 cube(o,"divider_post",(2,d*.55,h*.45),(0,0,h*.35),b,.5)
 return o

def install(register):
 install_form(register,"pet_feeder","single",single,[45, 29, 24],"ChatGPT-authored distinct topology for pet_feeder/single; geometry is a visual reference, not a safety-certified product",role="equipment")
