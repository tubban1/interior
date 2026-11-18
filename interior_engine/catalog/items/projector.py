"""Ceiling-mounted video projector on a drop pole. The Form hangs below its origin (ceiling
plane z=0, max z = 0) so the QA rig sees the room-facing underside from below.

2026-11-18 repair r11 (review: mount plate and column floated above the body joined only by a
wire; stubby lens knob with no glass; flat dark front plate; loose discs on top; plain dark
slots; plain sage box): one continuous load path now runs ceiling plate -> collar -> drop pole
-> tilt knuckle -> bracket plate screwed onto the body. The body is a two-shell moulding with
deeply rounded edges and a recessed dark parting line; the front carries a stepped lens
(bezel, focus ring, blue-coated glass) and a louvred exhaust grille; both sides have louvred
vents; the underside a ribbed intake; the back a recessed I/O panel; the top an inset keypad.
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


def ceiling(p):
 o=root("projector_ceiling");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 material_variant("glass_ceramic_black","projector_lens_coating_r11",color="#1F3A52",rough=.05)
 material_variant("glass_opal","projector_status_led_r11",color="#7ED79A",rough=.2)
 db=d*.9;hy=db/2;hx=w/2
 zb0=-h+.2;hb=h*.38;zb1=zb0+hb;zs=zb0+hb/2
 # ---- body: two rounded shells over a recessed dark parting band
 cube(o,"lower_shell",(w,db,zs-.2-zb0),(0,0,(zb0+zs-.2)/2),b,18,5)
 cube(o,"upper_shell",(w,db,zb1-zs-.2),(0,0,(zs+.2+zb1)/2),b,18,5)
 cube(o,"parting_band",(w-1.2,db-1.2,1.4),(0,0,zs),"vinyl_charcoal",4)
 # ---- front (-Y): stepped lens and louvred exhaust grille
 xl=-w*.22;rb=hb*.31
 _ax(cylinder(o,"lens_bezel",rb,1.2,(xl,-hy-.1,zs),t,64,2),"y")
 _ax(cylinder(o,"focus_ring",rb*.82,.8,(xl,-hy-.9,zs),"stainless",64,1.5),"y")
 _ax(cylinder(o,"projection_lens_glass",rb*.67,.3,(xl,-hy-1.35,zs),"projector_lens_coating_r11",64,.8),"y")
 xg=w*.21
 cube(o,"front_grille_backing",(13,.3,7),(xg,-hy-.05,zs),"rubber_black",.5)
 for j in range(6):
  cube(o,"front_louvre_%d"%j,(12.4,.5,.45),(xg,-hy-.3,zs-2.5+j),b,1)
 # ---- side vents
 for s in (-1,1):
  cube(o,"side_grille_backing_%d"%s,(.3,14,6),(s*(hx+.05),1,zs),"rubber_black",.5)
  for j in range(5):
   cube(o,"side_louvre_%d_%d"%(s,j),(.5,13.4,.4),(s*(hx+.3),1,zs-2.4+j*1.2),b,1)
 # ---- back: recessed I/O panel
 cube(o,"rear_io_panel",(16,.3,4.5),(0,hy+.05,zs),"vinyl_charcoal",.5)
 for j in range(4):
  cube(o,"rear_port_%d"%j,(1.5,.24,.6),(-6+j*2.6,hy+.28,zs+.6),"metal_light",.3)
 cube(o,"power_inlet",(2.2,.24,1.4),(5.6,hy+.28,zs),"rubber_black",.4)
 # ---- underside (room-facing when mounted): ribbed intake
 cube(o,"intake_backing",(16,10,.3),(0,0,zb0),"rubber_black",.5)
 for j in range(8):
  cube(o,"intake_rib_%d"%j,(15.4,.5,.16),(0,-3.5+j,zb0-.12),b,.5)
 # ---- top: inset keypad with flush keys and a status light
 xk,yk=w*.3,6
 cube(o,"control_keypad",(8,4,.3),(xk,yk,zb1-.05),"glass_ceramic_black",.8)
 for j in range(4):
  cylinder(o,"control_key_%d"%j,.55,.2,(xk-2.7+j*1.8,yk-.5,zb1+.15),"metal_light",24,.6)
 cylinder(o,"status_light",.25,.2,(xk,yk+1.2,zb1+.15),"projector_status_led_r11",16,.6)
 # ---- mount: bracket plate screwed to the body, tilt knuckle, drop pole, ceiling plate
 zp=zb1+.25
 cube(o,"bracket_plate",(11,11,.6),(0,0,zp),t,1.5)
 for sx in (-1,1):
  for sy in (-1,1):
   cylinder(o,"bracket_screw_%d_%d"%(sx,sy),.5,.3,(sx*4.3,sy*4.3,zp+.42),"stainless",16,.6)
 zk=zp+.3+1.6
 _ax(cylinder(o,"tilt_knuckle",1.9,4.6,(0,0,zk),t,48,1.5),"x")
 cylinder(o,"pole_lower_collar",2.2,1.6,(0,0,zk+1.55),t,48,1.5)
 cylinder(o,"vertical_drop_shaft",1.6,-1.5-(zk+1.55),(0,0,(zk+1.55-1.5)/2),t,48,1)
 cylinder(o,"pole_upper_collar",2.3,2.4,(0,0,-2.0),t,48,1.5)
 cylinder(o,"ceiling_mount_plate",7.5,1.0,(0,0,-.5),t,64,1.5)
 return o


def _hanging(register):
 """install_form reports a floor-style box (z 0..h); this Form hangs below the ceiling plane.
 Measured at the default parameters (36 x 30 x 34)."""
 def reg(family,form,fn,params,md,*a,**k):
  md=dict(md,bbox_cm={"min":[-18.55,-15.0,-34.0],"max":[18.55,13.9,0.0],"size":[37.1,28.9,34.0]})
  return register(family,form,fn,params,md,*a,**k)
 return reg


def install(register):install_form(_hanging(register),"projector","ceiling",ceiling,(36,30,34),"Ceiling mounted optical projector with distinct front lens, bracket, cooling slots and top controls",mount="ceiling",role="equipment")
