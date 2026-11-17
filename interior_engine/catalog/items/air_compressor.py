"""Portable horizontal air compressor with vessel, motor, wheels and pressure gauges."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def small(p):
 o=root("air_compressor_small");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"];r=d*.26;z=h*.40
 c=cylinder(o,"horizontal_pressure_vessel",r,w*.78,(0,0,z),b,64,3);c.rotation_euler[1]=math.pi/2
 for s in (-1,1):
  c=cylinder(o,"welded_end_cap_"+str(s),r*.94,3,(s*w*.38,0,z),b,48,2);c.rotation_euler[1]=math.pi/2
  c=cylinder(o,"rubber_wheel_"+str(s),d*.17,3.5,(s*w*.37,-d*.27,d*.17),"metal_dark",32,1);c.rotation_euler[1]=math.pi/2
  cube(o,"steel_support_"+str(s),(8,d*.15,4),(s*w*.26,d*.25,2),t,1)
 cube(o,"motor_block",(w*.36,d*.37,h*.21),(0,0,z+r+h*.10),t,2)
 for i in range(5):cube(o,"cooling_fin_%d"%i,(w*.3,1,h*.17),(0,-d*.16+i*d*.08,z+r+h*.12),t,.5)
 line(o,"carry_handle",[(-w*.25,0,h*.81),(-w*.25,0,h*.95),(w*.25,0,h*.95),(w*.25,0,h*.81)],6,t)
 for i in range(2):
  c=cylinder(o,"gauge_%d"%i,3.5,2,(w*.13+i*9,-d*.1,h*.77),"lacquer_cream",48,.5);c.rotation_euler[0]=math.pi/2
 line(o,"coiled_hose",[(w*.33+5*math.cos(i*.35),-d*.3+5*math.sin(i*.35),h*.58+i*.13) for i in range(20)],3.5,t)
 return o
def install(register):install_form(register,"air_compressor","small",small,(64,34,53),"Portable wheeled compressor with horizontal vessel, finned motor, two gauges, hose and carry handle",role="equipment")
