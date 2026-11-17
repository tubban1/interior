"""Low garden utility cart with open cargo tray, four wheels and bent push handle."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def utility(p):
 o=root("garden_cart_utility");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cube(o,"tray_floor",(w*.75,d*.80,3),(0,0,h*.43),b,1)
 for sx in (-1,1):cube(o,"cargo_side_%s"%sx,(2.5,d*.8,h*.22),(sx*w*.375,0,h*.54),b,1)
 for sy in (-1,1):cube(o,"cargo_end_%s"%sy,(w*.74,2.5,h*.22),(0,sy*d*.4,h*.54),b,1)
 for sx in (-1,1):
  for sy in (-1,1):
   wheel=cylinder(o,"rubber_wheel_%s_%s"%(sx,sy),h*.15,5,(sx*w*.30,sy*d*.46,h*.15),"metal_dark",32,1);wheel.rotation_euler[0]=math.pi/2
   cylinder(o,"wheel_hub_%s_%s"%(sx,sy),h*.055,5.8,(sx*w*.30,sy*d*.46,h*.15),t,24,.5).rotation_euler[0]=math.pi/2
 for sy in (-1,1):cube(o,"undertray_crossmember_%s"%sy,(w*.63,4,5),(0,sy*d*.26,h*.37),t,.5)
 line(o,"pull_handle",[(w*.35,0,h*.43),(w*.52,0,h*.72),(w*.52,0,h*.86)],14,t)
 return o
def install(register):
 install_form(register,"garden_cart","utility",utility,[110,62,74],"Low garden utility cart with open cargo tray, four wheels and bent push handle",role="storage")
