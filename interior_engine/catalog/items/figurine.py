"""Original independent topology: Small abstract human standing figurine on plinth with articulated silhouette."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def small(p):
 o=root("figurine_small")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 cylinder(o,"display_plinth",w*.43,3,(0,0,1.5),t,48,.8)
 cylinder(o,"standing_torso",w*.19,h*.30,(0,0,h*.56),b,32,1)
 cylinder(o,"head",w*.12,h*.16,(0,0,h*.86),b,32,1)
 for s in (-1,1):
  line(o,"sculpted_arm_%d"%s,[(s*w*.17,0,h*.68),(s*w*.32,-d*.06,h*.49),(s*w*.25,-d*.12,h*.37)],7,b)
  line(o,"sculpted_leg_%d"%s,[(s*w*.10,0,h*.44),(s*w*.14,0,h*.21),(s*w*.17,-d*.06,3)],9,b)
 line(o,"neck",[(0,0,h*.72),(0,0,h*.80)],6,b)
 return o

def install(register):
 install_form(register,"figurine","small",small,[15, 12, 29],'Small abstract human standing figurine on plinth with articulated silhouette',role="equipment")
