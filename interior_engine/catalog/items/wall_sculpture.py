"""Open metal ribbon wall sculpture with concentric offset curves and mounting standoffs."""
import math
from interior_engine.catalog.modeling import root,cube,line,cylinder
from interior_engine.catalog.items._night14_contract import install_form
def metal(p):
 o=root("wall_sculpture_metal");w,d,h=p["width"],p["depth"],p["height"];t=p["trim"]
 for k in range(4):
  pts=[]
  for i in range(65):
   a=2*math.pi*i/64
   r=.26+.105*k+.025*math.sin(a*3+k)
   pts.append((w*r*math.cos(a),d*.1*(k-1.5),h*.5+h*r*math.sin(a)))
  line(o,"hand_formed_metal_ribbon_%d"%k,pts,5.2,t)
 for s in (-1,1):
  cylinder(o,"mounting_spacer_"+str(s),3.5,d*.5,(s*w*.27,d*.25,h*.5),t,20,.6).rotation_euler[0]=math.pi/2
 line(o,"central_accent_arc",[(-w*.22,-d*.3,h*.4),(0,-d*.34,h*.69),(w*.22,-d*.3,h*.42)],7,"brass")
 return o
def install(register):install_form(register,"wall_sculpture","metal",metal,(80,10,75),"Open-work sculptural metal ribbons with asymmetrical nested arcs and physical wall standoffs",mount="wall",role="decor")
