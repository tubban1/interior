"""ChatGPT-authored independent geometry coffee_press/filter_drip."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def filter_drip(p):
 o=root("coffee_press_filter_drip")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 cylinder(o,"coffee_carafe",w*.35,h*.48,(0,0,h*.25),"glass",48,1)
 cylinder(o,"bottom_metal_band",w*.37,3,(0,0,2.5),t,48,.5)
 cylinder(o,"filter_cone_lower",w*.27,h*.20,(0,0,h*.63),b,48,.5)
 cylinder(o,"filter_cone_upper",w*.38,h*.07,(0,0,h*.75),b,48,.5)
 line(o,"pour_spout",[(w*.31,0,h*.73),(w*.46,0,h*.82)],5,t)
 line(o,"carafe_handle",[(w*.34,0,h*.42),(w*.53,0,h*.43),(w*.53,0,h*.19),(w*.34,0,h*.18)],8,t)
 for i in range(4):
  line(o,"cone_rib_"+str(i),[(w*.23*math.cos(i*math.pi/2),w*.23*math.sin(i*math.pi/2),h*.56),(w*.35*math.cos(i*math.pi/2),w*.35*math.sin(i*math.pi/2),h*.77)],2.5,t)
 return o

def install(register):
 install_form(register,"coffee_press","filter_drip",filter_drip,[18, 18, 33],"ChatGPT-authored distinct topology for coffee_press/filter_drip; geometry is a visual reference, not a safety-certified product",role="equipment")
