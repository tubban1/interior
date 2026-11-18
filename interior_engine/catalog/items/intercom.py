"""Doorbell video intercom: camera, microphone holes, bell key and speaker grille.

2026-11-18 repair r10 (review: flat black face with an empty camera ring, plain call disc,
invisible grille dots, an untextured box whose face plate overhung the body, blank back):
a softly rounded housing (10 mm radius) carries an inset gloss-black glass face that sits fully
inside the housing outline; a lens stack (trim bezel, black lens body, blue-tinted pupil) and a
status LED; a brushed call button inside an illuminated light ring; drilled speaker holes in
the housing below the glass where they contrast; on the back a dark wall mounting plate with two
screw heads and a rubber cable grommet. Front faces -Y, the back plate lies on the wall plane.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.tableware import material_variant

Q=math.pi/2


def _disc(o,name,r,depth,x,y,z,mat,seg=40,bev=.3):
    c=cylinder(o,name,r,depth,(x,y,z),mat,seg,bev);c.rotation_euler[0]=Q
    return c


def doorbell(p):
 o=root("intercom_doorbell");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 material_variant("glass_ceramic_black","intercom_lens_pupil_r10",color="#1D3550",rough=.06)
 material_variant("glass_opal","intercom_light_ring_r10",color="#A9D8F0",rough=.18)
 hy=d/2
 # wall mounting plate (back) with screws and cable grommet; its back face is the wall plane
 yp1=hy-.05;yp0=yp1-.5
 cube(o,"wall_mounting_plate",(w-1.2,.5,h-1.6),(0,(yp0+yp1)/2,h/2),"metal_dark",1.5)
 for k,z in (("upper",h-3.0),("lower",3.0)):
  _disc(o,"mounting_screw_"+k,.38,.2,0,hy-.1,z,"metal_light",16,.4)
 _disc(o,"cable_grommet",.75,.2,0,hy-.1,h*.5,"rubber_black",24,.4)
 # softly rounded housing, front face at yf
 yf=-(hy-.4);yh1=yp0+.1
 cube(o,"housing",(w,yh1-yf,h),(0,(yf+yh1)/2,h/2),b,10,5)
 # gloss-black glass face, inset inside the housing's flat front (no overhang)
 gz0,gz1=4.0,h-1.2;gw=w-2.4;yg=yf-.25
 cube(o,"glass_face",(gw,.5,gz1-gz0),(0,yg+.25,(gz0+gz1)/2),"glass_ceramic_black",3)
 # camera: trim bezel, black lens body, blue-tinted pupil, status LED
 zc=gz1-2.9
 _disc(o,"camera_bezel",w*.135,.24,0,-hy+.17,zc,t,48,.4)
 _disc(o,"camera_lens",w*.10,.22,0,-hy+.13,zc,"glass_ceramic_black",48,.4)
 _disc(o,"camera_pupil",w*.035,.06,0,-hy+.03,zc,"intercom_lens_pupil_r10",32,.1)
 _disc(o,"status_led",.14,.1,w*.24,-hy+.12,zc+.4,"intercom_light_ring_r10",16,.2)
 # call button inside an illuminated light ring
 zb=gz0+4.2
 _disc(o,"call_button_light_ring",w*.21,.14,0,-hy+.12,zb,"intercom_light_ring_r10",56,.4)
 _disc(o,"call_button",w*.17,.16,0,-hy+.09,zb,"metal_light",56,.6)
 _disc(o,"call_button_bell_mark",w*.035,.04,0,-hy+.02,zb+.2,"metal_dark",24,.1)
 # drilled speaker holes in the housing below the glass face
 for j,z in enumerate((1.8,2.8)):
  for i in range(7):
   _disc(o,"speaker_hole_%d_%d"%(j,i),.14,.3,(i-3)*.8,yf+.12,z,"rubber_black",12,.2)
 return o
def install(register):install_form(register,"intercom","doorbell",doorbell,(10,3.7,23),"Wall mounted video doorbell with sealed camera optics, call button and drilled speaker grille",mount="wall",role="equipment")
