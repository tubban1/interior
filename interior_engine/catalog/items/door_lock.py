"""Electronic door lock with keypad, separate deadbolt escutcheon, thumb turn and lever handle."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def electronic(p):
 o=root("door_lock_electronic");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cube(o,"vertical_lock_escutcheon",(w,d*.38,h*.88),(0,0,h*.50),b,2)
 cube(o,"keypad_glass",(w*.72,.6,h*.36),(0,-d*.21,h*.68),"metal_dark",.5)
 for row in range(4):
  for col in range(3):
   cylinder(o,"key_%s_%s"%(row,col),w*.035,.6,((col-1)*w*.20,-d*.25,h*.81-row*h*.067),t,12,.2).rotation_euler[0]=math.pi/2
 cylinder(o,"lever_spindle",w*.11,2,(0,-d*.28,h*.32),t,24,.5).rotation_euler[0]=math.pi/2
 cube(o,"door_lever",(w*.72,2,2.4),(w*.25,-d*.40,h*.32),t,1)
 cylinder(o,"lower_keyway",w*.09,1,(0,-d*.23,h*.14),"metal_dark",24,.2).rotation_euler[0]=math.pi/2
 return o
def install(register):
 install_form(register,"door_lock","electronic",electronic,[12,8,27],"Electronic door lock with keypad, separate deadbolt escutcheon, thumb turn and lever handle",role="hardware")
