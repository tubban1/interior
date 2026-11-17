"""ChatGPT-authored independent geometry coaster/round."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def round(p):
 o=root("coaster_round")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 cylinder(o,"solid_circular_coaster",w*.47,h*.8,(0,0,h*.4),b,64,.6)
 cylinder(o,"non_slip_lower_pad",w*.39,h*.17,(0,0,h*.085),t,64,.2)
 for j in range(3):
  r=w*(.28+j*.07)
  line(o,"concentric_inlay_"+str(j),[(r*math.cos(2*math.pi*i/48),r*math.sin(2*math.pi*i/48),h*.83) for i in range(49)],1.1,t)
 return o

def install(register):
 install_form(register,"coaster","round",round,[11, 11, 1],"ChatGPT-authored distinct topology for coaster/round; geometry is a visual reference, not a safety-certified product",role="equipment")
