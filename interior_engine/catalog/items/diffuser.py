"""Original independent topology: Electric ultrasonic aroma diffuser with stepped vessel, vent, ring and button."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def electric(p):
 o=root("diffuser_electric")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 cylinder(o,"weighted_foot",w*.44,2,(0,0,1),t,48,1)
 cylinder(o,"water_reservoir",w*.45,h*.51,(0,0,h*.31),b,64,3)
 cylinder(o,"tapered_upper_shell",w*.36,h*.34,(0,0,h*.72),b,64,3)
 cylinder(o,"steam_outlet",w*.105,1.8,(0,0,h*.94),t,32,.4)
 cylinder(o,"inner_outlet",w*.065,2,(0,0,h*.95),"metal_dark",24,.2)
 line(o,"led_ring",[(w*.45*math.cos(2*math.pi*i/64),w*.45*math.sin(2*math.pi*i/64),h*.52) for i in range(65)],1.6,t)
 cylinder(o,"power_button",1.2,.9,(0,-d*.45,h*.21),t,24,.3).rotation_euler[0]=math.pi/2
 return o

def install(register):
 install_form(register,"diffuser","electric",electric,[14, 14, 26],'Electric ultrasonic aroma diffuser with stepped vessel, vent, ring and button',role="equipment")
