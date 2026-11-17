"""ChatGPT-authored original topology for co_alarm/ceiling; non-certified visual model."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def ceiling(p):
 o=root("co_alarm_ceiling")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]

 cylinder(o,"detector_housing",w*.46,h*.70,(0,0,h*.57),b,64,2)
 cylinder(o,"outer_mount_ring",w*.49,h*.16,(0,0,h*.12),t,64,.7)
 cylinder(o,"central_test_button",w*.14,h*.11,(0,0,h*.96),t,40,.4)
 for j in range(12):
  a=2*math.pi*j/12
  x,y=w*.34*math.cos(a),d*.34*math.sin(a)
  cube(o,"vent_slot_"+str(j),(w*.055,d*.035,h*.07),(x,y,h*.95),t,.2)

 return o

def install(register):
 install_form(register,"co_alarm","ceiling",ceiling,[12, 12, 4],'Ceiling mounted carbon monoxide alarm visual prop, not functional',role='equipment')
