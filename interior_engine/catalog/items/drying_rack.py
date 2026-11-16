"""Repaired geometry for the existing Mac80 archived Form."""
import math
from interior_engine.catalog.modeling import root,line,cylinder
from interior_engine.catalog.items._night14_contract import install_form

def freestanding(p):
 o=root("drying_rack_freestanding")
 w,d,h=p["width"],p["depth"],p["height"]
 body,trim=p["body"],p["trim"]
 rail_mm=10
 rail_cm=rail_mm/10
 middle_x=w*.238
 inner_y=d*.27
 centre_z=h*.75
 wing_x=w/2-rail_cm
 wing_z=h-rail_cm
 for side in (-1,1):
  x=side*middle_x
  for handed in (-1,1):
   y=handed*(d/2-1.4)
   foot=(x,y,1.05)
   upper=(x,-handed*inner_y,centre_z)
   line(o,"folding_leg_%s_%s"%(side,handed),[foot,upper],rail_mm,body)
   cylinder(o,"non_slip_foot_%s_%s"%(side,handed),1.4,1.9,(x,y,.95),trim,24,.8)
  hinge=cylinder(o,"cross_joint_"+str(side),1.5,2.6,(x,0,centre_z*.64),trim,24,.6)
  hinge.rotation_euler[1]=math.pi/2
 for sign in (-1,1):
  y=sign*inner_y
  line(o,"central_side_"+str(sign),[(-middle_x,y,centre_z),(middle_x,y,centre_z)],rail_mm,body)
 for i in range(10):
  x=-middle_x+i*(2*middle_x)/9
  line(o,"central_drying_bar_%02d"%i,[(x,-inner_y,centre_z),(x,inner_y,centre_z)],4.2,trim)
 for side in (-1,1):
  x=side*middle_x; tip=side*wing_x
  line(o,"wing_perimeter_"+str(side),[(x,-inner_y,centre_z),(tip,-inner_y,wing_z),
                    (tip,inner_y,wing_z),(x,inner_y,centre_z)],rail_mm,body)
  for i in range(4):
   f=(i+1)/5
   xx=x+(tip-x)*f;z=centre_z+(wing_z-centre_z)*f
   line(o,"wing_drying_bar_%s_%d"%(side,i),[(xx,-inner_y,z),(xx,inner_y,z)],4.2,trim)
  for end in (-1,1):
   joint=cylinder(o,"wing_hinge_%s_%s"%(side,end),1.45,2.6,(x,end*inner_y,centre_z),trim,20,.55)
   joint.rotation_euler[0]=math.pi/2
 return o

def install(register):install_form(register,"drying_rack","freestanding",freestanding,(128,60,99),"X-legged freestanding clothes drying rack with two folding side wings and 18 real bars")
