"""Wall-mounted garden hose reel: back plate, rotating drum, crank and coiled hose."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def wall(p):
 o=root("hose_reel_wall");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"];r=min(w,h)*.36
 cube(o,"wall_anchor_plate",(w*.72,2.8,h*.65),(0,d*.42,h*.5),t,2)
 cube(o,"bracket_arm",(w*.18,d*.62,5),(0,0,h*.5),t,1)
 for s in (-1,1):
  c=cylinder(o,"drum_flange_"+str(s),r,2.8,(s*w*.27,-d*.12,h*.5),b,48,1.2);c.rotation_euler[1]=math.pi/2
 c=cylinder(o,"central_winding_core",r*.47,w*.54,(0,-d*.12,h*.5),t,48,1);c.rotation_euler[1]=math.pi/2
 for j in range(5):
  rr=r*.53+j*r*.08
  line(o,"coiled_hose_%d"%j,[(rr*math.cos(k*math.tau/32),-d*.13, h*.5+rr*math.sin(k*math.tau/32)) for k in range(33)],5,"metal_dark")
 line(o,"crank_arm",[(w*.3,-d*.13,h*.5),(w*.44,-d*.13,h*.5+r*.36)],5,t)
 cube(o,"crank_grip",(4,5,10),(w*.44,-d*.13,h*.5+r*.36),b,1)
 return o
def install(register):install_form(register,"hose_reel","wall",wall,(48,27,48),"Wall-anchored circular hose reel with structural drum flanges, winding core, hose and offset crank",mount="wall",role="equipment")
