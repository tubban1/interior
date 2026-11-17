"""Original independent topology: Single wall-mounted metal coat hook with backplate and upturned hanging tip."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def single(p):
 o=root("coat_hook_single")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 cube(o,"mounting_backplate",(w*.75,1.8,h*.86),(0,d*.37,h*.52),b,2)
 for z in (h*.25,h*.76):
  cylinder(o,"mounting_screw",.7,2,(0,d*.35,z),t,16,.2).rotation_euler[0]=math.pi/2
 line(o,"curved_load_arm",[(0,d*.28,h*.38),(0,-d*.12,h*.38),(0,-d*.38,h*.46),(0,-d*.38,h*.65)],6,t)
 cylinder(o,"rounded_upturned_tip",2.2,3,(0,-d*.38,h*.67),t,24,1)
 return o

def install(register):
 install_form(register,"coat_hook","single",single,[8, 12, 17],'Single wall-mounted metal coat hook with backplate and upturned hanging tip',role="equipment")
