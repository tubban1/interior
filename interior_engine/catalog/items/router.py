"""Home Wi-Fi router: dark moulded base with an inset coloured top cover, flush vent slots,
four straight paddle antennas on rear-edge hinge knuckles, recessed Ethernet sockets on the back
and a gloss front status strip with small LEDs.

2026-11-18 repair r11 (review: antennas kinked out of the top surface; heavy raised vent bars
and coin-like gold LEDs; ports were raised dark blocks; plain flat slab): antennas are straight
paddles standing on hinge knuckles carried by brackets on the rear edge; the vents are thin
dark slots almost flush with the cover; LEDs are tiny lit dots on a gloss strip on the front
face; each Ethernet port is a metal rim around a dark opening, flush with the back; the body is
a two-part moulding (dark base, inset rounded top cover) on rubber feet.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.tableware import material_variant

Q=math.pi/2


def _ax(c,axis):
 if axis=="y":c.rotation_euler[0]=Q
 elif axis=="x":c.rotation_euler[1]=Q
 return c


def tabletop(p):
 o=root("router_tabletop");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 material_variant("glass_opal","router_status_led_r11",color="#7ED79A",rough=.2)
 hx,hy=w/2,d/2
 # ---- moulded body on rubber feet
 for sx in (-1,1):
  for sy in (-1,1):
   cylinder(o,"rubber_foot_%d_%d"%(sx,sy),.9,.5,(sx*(hx-3),sy*(hy-2.5),.25),"rubber_black",24,.8)
 cube(o,"router_chassis",(w,d,3.0),(0,0,1.9),"vinyl_charcoal",8,4)
 cube(o,"top_cover",(w-.6,d-.6,1.8),(0,0,4.1),b,10,4)
 # ---- flush vent slots in the top cover
 for j in range(12):
  cube(o,"top_cooling_slot_%02d"%j,(.4,d*.38,.1),(-5.5+j,1.5,4.99),"rubber_black",.15)
 # ---- front status strip with small lit LEDs
 cube(o,"status_strip",(w*.55,.3,.9),(0,-hy-.05,1.9),"display_gloss_black",.8)
 for j in range(5):
  _ax(cylinder(o,"status_led_%d"%j,.16,.1,(-5.6+j*2.8,-hy-.22,1.9),"router_status_led_r11",16,.3),"y")
 # ---- back: recessed sockets (metal rim around a dark opening), DC jack, power button
 for j,x in enumerate((-8.6,-6.9,-5.2,-.9,.9)):
  cube(o,"ethernet_port_rim_%d"%j,(1.5,.12,1.15),(x,hy+.04,1.9),"metal_light",.2)
  cube(o,"ethernet_port_opening_%d"%j,(1.2,.1,.8),(x,hy+.08,1.85),"rubber_black",.15)
 _ax(cylinder(o,"dc_jack_rim",.55,.14,(5.6,hy+.05,1.9),"metal_light",24,.3),"y")
 _ax(cylinder(o,"dc_jack_opening",.3,.1,(5.6,hy+.1,1.9),"rubber_black",16,.2),"y")
 cube(o,"power_button",(.9,.2,.6),(7.6,hy+.08,1.9),"rubber_black",.3)
 # ---- antennas: rear-edge hinge bracket -> knuckle -> straight paddle
 zk=4.2;yk=hy+.3
 for j in range(4):
  x=(-1.5+j)*w*.25
  cube(o,"antenna_hinge_bracket_%d"%j,(1.8,1.0,1.4),(x,yk,3.0),t,2)
  _ax(cylinder(o,"antenna_hinge_knuckle_%d"%j,.6,1.6,(x,yk,zk),t,32,1),"x")
  z0=zk+.2;z1=h-.2
  cube(o,"articulated_antenna_%d"%j,(1.4,.6,z1-z0),(x,yk,(z0+z1)/2),"vinyl_charcoal",2.4,4)
 return o


def _measured(register):
 """install_form reports the nominal box; report the built envelope at the default parameters
 (LEDs 0.27 cm proud of the front, antenna knuckles 0.9 cm behind the back)."""
 def reg(family,form,fn,params,md,*a,**k):
  md=dict(md,bbox_cm={"min":[-14.0,-9.77,0.0],"max":[14.0,10.4,21.8],"size":[28.0,20.17,21.8]})
  return register(family,form,fn,params,md,*a,**k)
 return reg


def install(register):install_form(_measured(register),"router","tabletop",tabletop,(28,19,22),"Tabletop wireless router with four angled antennas, Ethernet ports, vent channels and status LEDs",role="equipment")
