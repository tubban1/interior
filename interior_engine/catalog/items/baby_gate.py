"""Doorway pressure-mounted baby safety gate with vertical spindles, latch and adjustable wall pads."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def doorway(p):
 o=root("baby_gate_doorway");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 for sx in (-1,1):
  cube(o,"hinge_post_%s"%sx,(4,4,h*.94),(sx*w*.45,0,h*.47),t,.8)
  for z in (h*.16,h*.82):
   line(o,"pressure_adjuster_%s_%s"%(sx,round(z)),[(sx*w*.46,0,z),(sx*w*.51,0,z)],8,t)
   cube(o,"wall_pressure_pad_%s_%s"%(sx,round(z)),(2,d*.6,5),(sx*w*.52,0,z),"metal_dark",.5)
 for z in (h*.14,h*.85):cube(o,"gate_horizontal_rail_%s"%round(z),(w*.86,3,4),(0,0,z),b,.6)
 for i in range(11):
  x=(i-5)*w*.065
  cylinder(o,"vertical_safety_spindle_%02d"%i,1.25,h*.67,(x,0,h*.49),b,16,.3)
 cube(o,"childproof_latch_housing",(w*.11,6,h*.12),(w*.37,0,h*.87),t,1)
 cube(o,"latch_button",(w*.045,1.3,h*.045),(w*.38,-3.4,h*.89),"lacquer_cream",.3)
 return o
def install(register):
 install_form(register,"baby_gate","doorway",doorway,[90,12,83],"Doorway pressure-mounted baby safety gate with vertical spindles, latch and adjustable wall pads",role="storage")
