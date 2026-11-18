"""Home network router with vertical radio antennas, vent slots and physical ports."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def tabletop(p):
 o=root("router_tabletop");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cube(o,"router_chassis",(w,d,h*.22),(0,0,h*.19),b,2)
 for j in range(4):
  x=(-1.5+j)*w*.24
  line(o,"articulated_antenna_%d"%j,[(x,d*.35,h*.27),(x,d*.43,h*.43),(x,d*.48,h*.95)],3.5,t)
 for j in range(10):
  cube(o,"top_cooling_slot_%02d"%j,(w*.03,d*.48,.4),((-4.5+j)*w*.075,0,h*.31),t,.2)
 for j in range(5):
  cube(o,"ethernet_port_%d"%j,(w*.11,1,h*.075),((-2+j)*w*.16,d*.51,h*.20),t,.2)
 for j in range(5):
  cylinder(o,"status_led_%d"%j,.6,.6,((-2+j)*w*.15,-d*.40,h*.31),"brass",12,.1)
 return o
def install(register):install_form(register,"router","tabletop",tabletop,(28,19,22),"Tabletop wireless router with four angled antennas, Ethernet ports, vent channels and status LEDs",role="equipment")
