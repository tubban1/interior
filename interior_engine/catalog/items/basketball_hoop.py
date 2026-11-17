"""Freestanding basketball hoop with angled post, backboard, orange rim, hanging net and weighted rolling base."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def freestanding(p):
 o=root("basketball_hoop_freestanding");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cube(o,"ballast_base",(w*.72,d*.50,h*.075),(0,d*.21,h*.0375),b,3)
 for sx in (-1,1):
  cylinder(o,"transport_wheel_%s"%sx,7,5,(sx*w*.28,d*.42,7),"metal_dark",24,.6).rotation_euler[1]=math.pi/2
 line(o,"angled_telescopic_post",[(0,d*.25,h*.075),(0,d*.14,h*.47),(0,d*.03,h*.80),(0,0,h*.91)],32,t)
 cube(o,"backboard",(w*.94,3,h*.24),(0,-d*.18,h*.84),"lacquer_cream",2)
 cube(o,"backboard_target_square",(w*.38,1,h*.11),(0,-d*.205,h*.81),t,.5)
 rim_r=w*.15;cy=-d*.37;cz=h*.79
 pts=[(rim_r*math.cos(2*math.pi*i/32),cy+rim_r*math.sin(2*math.pi*i/32),cz) for i in range(33)]
 line(o,"circular_basketball_rim",pts,10,"brass")
 for i in range(12):
  a=2*math.pi*i/12
  line(o,"woven_net_strand_%02d"%i,[(rim_r*math.cos(a),cy+rim_r*math.sin(a),cz),(rim_r*.78*math.cos(a+.22),cy+rim_r*.78*math.sin(a+.22),cz-h*.06),(rim_r*.65*math.cos(a+.42),cy+rim_r*.65*math.sin(a+.42),cz-h*.12)],2,"linen_oat")
 return o
def install(register):
 install_form(register,"basketball_hoop","freestanding",freestanding,[120,135,300],"Freestanding basketball hoop with angled post, backboard, orange rim, hanging net and weighted rolling base",role="outdoor")
