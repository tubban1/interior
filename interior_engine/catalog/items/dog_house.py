"""Original independent topology: Raised dog kennel with pitched roof, front arched doorway and side vents."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def standard(p):
 o=root("dog_house_standard")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 cube(o,"raised_floor",(w*.94,d*.94,4),(0,0,8),b,1)
 for s in (-1,1):
  cube(o,"side_wall_%d"%s,(2.5,d*.89,h*.58),(s*w*.45,0,h*.39),b,1)
 cube(o,"back_wall",(w*.89,2.5,h*.58),(0,d*.43,h*.39),b,1)
 for s in (-1,1):
  cube(o,"front_door_jamb_%d"%s,(w*.19,2.5,h*.58),(s*w*.35,-d*.43,h*.39),b,1)
 cube(o,"front_door_header",(w*.51,2.5,h*.15),(0,-d*.43,h*.69),b,1)
 for s in (-1,1):
  roof=cube(o,"pitched_roof_panel_%d"%s,(w*.57,d*1.05,3.2),(s*w*.25,0,h*.84),t,1)
  roof.rotation_euler[1]=s*.46
 for s in (-1,1):
  for i in range(3):
   cube(o,"side_vent_%d_%d"%(s,i),(3,11,2),(s*w*.47,d*.22-i*10,h*.62),t,.3)
 for s in (-1,1):
  for q in (-1,1):
   cube(o,"raised_foot_%d_%d"%(s,q),(10,10,6),(s*w*.37,q*d*.35,3),t,.5)
 return o

def install(register):
 install_form(register,"dog_house","standard",standard,[105, 90, 96],'Raised dog kennel with pitched roof, front arched doorway and side vents',role="equipment")
