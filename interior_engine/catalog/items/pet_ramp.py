"""ChatGPT-authored independent geometry pet_ramp/fixed."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def fixed(p):
 o=root("pet_ramp_fixed")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 cube(o,"sloped_traction_deck",(w*.91,d*.97,3),(0,0,h*.54),b,.8).rotation_euler[0]=-.37
 for s in (-1,1):
  line(o,"side_guard_"+str(s),[(s*w*.46,-d*.46,3),(s*w*.46,d*.45,h*.92)],8,t)
  for q in (-1,1):
   line(o,"support_%d_%d"%(s,q),[(s*w*.42,q*d*.42,1),(s*w*.42,q*d*.42,h*.51+q*h*.32)],8,t)
 for j in range(8):
  y=-d*.39+j*d*.11
  cube(o,"anti_slip_cleat_"+str(j),(w*.80,2.6,1.3),(0,y,h*.54),t,.4).rotation_euler[0]=-.37
 cube(o,"upper_platform",(w*.89,d*.16,3),(0,d*.45,h*.89),b,.8)
 return o

def install(register):
 install_form(register,"pet_ramp","fixed",fixed,[44, 102, 42],"ChatGPT-authored distinct topology for pet_ramp/fixed; geometry is a visual reference, not a safety-certified product",role="equipment")
