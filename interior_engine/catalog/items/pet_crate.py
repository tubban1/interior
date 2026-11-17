"""ChatGPT-authored independent geometry pet_crate/soft."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def soft(p):
 o=root("pet_crate_soft")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 cube(o,"tray",(w*.91,d*.90,3),(0,0,3),b,1)
 for s in (-1,1):
  for q in (-1,1):
   line(o,"corner_post_%d_%d"%(s,q),[(s*w*.45,q*d*.44,3),(s*w*.45,q*d*.44,h*.93)],7,t)
  for j in range(8):
   z=h*.12+j*h*.095
   line(o,"long_wall_bar_%d_%d"%(s,j),[(-w*.43,s*d*.44,z),(w*.43,s*d*.44,z)],3.5,t)
 for j in range(7):
  z=h*.15+j*h*.105
  line(o,"rear_bar_"+str(j),[(-w*.44,d*.43,z),(w*.44,d*.43,z)],3.5,t)
 for j in range(6):
  x=-w*.36+j*w*.14
  line(o,"roof_bar_"+str(j),[(x,-d*.44,h*.93),(x,d*.44,h*.93)],4,t)
 for s in (-1,1):
  line(o,"door_jamb_"+str(s),[(s*w*.43,-d*.45,3),(s*w*.43,-d*.45,h*.91)],7,t)
 line(o,"door_crossbar",[(-w*.43,-d*.45,h*.91),(w*.43,-d*.45,h*.91)],6,t)
 cube(o,"door_latch",(7,3,3),(w*.41,-d*.47,h*.48),t,.5)
 return o

def install(register):
 install_form(register,"pet_crate","soft",soft,[84, 60, 62],"ChatGPT-authored distinct topology for pet_crate/soft; geometry is a visual reference, not a safety-certified product",role="equipment")
