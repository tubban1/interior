"""ChatGPT-authored independent geometry pet_litter_box/open."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def open(p):
 o=root("pet_litter_box_open")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 cube(o,"sealed_bottom",(w,d,3),(0,0,1.5),b,1)
 for s in (-1,1):
  cube(o,"long_side_"+str(s),(2.8,d,h*.85),(s*w*.48,0,h*.47),b,1)
 for s in (-1,1):
  cube(o,"end_wall_"+str(s),(w*.92,2.8,h*.83),(0,s*d*.47,h*.47),b,1)
 for s in (-1,1):
  line(o,"long_lip_"+str(s),[(s*w*.49,-d*.48,h*.90),(s*w*.49,d*.48,h*.90)],6,t)
 cube(o,"low_entry_threshold",(w*.36,3,5),(0,-d*.48,h*.25),t,.7)
 for i in range(6):
  cube(o,"rib_"+str(i),(1.3,d*.70,1.1),(-w*.34+i*w*.13,0,3.3),t,.2)
 return o

def install(register):
 install_form(register,"pet_litter_box","open",open,[55, 42, 27],"ChatGPT-authored distinct topology for pet_litter_box/open; geometry is a visual reference, not a safety-certified product",role="equipment")
