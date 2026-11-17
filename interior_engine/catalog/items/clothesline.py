"""Rotary clothesline with telescoping mast, four radial arms and multiple concentric drying cords."""
import math
from interior_engine.catalog.modeling import root,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def rotary(p):
 o=root("clothesline_rotary");w,d,h=p["width"],p["depth"],p["height"];t=p["trim"]
 cylinder(o,"ground_socket",5,h*.10,(0,0,h*.05),t,32,.5)
 cylinder(o,"telescoping_central_mast",3.7,h*.85,(0,0,h*.48),t,32,.5)
 cylinder(o,"upper_locking_collar",5,7,(0,0,h*.82),t,32,.5)
 r=min(w,d)*.46;z=h*.88
 for j in range(4):
  a=math.pi*j/2
  x,y=r*math.cos(a),r*math.sin(a)
  line(o,"folding_radial_arm_%d"%j,[(0,0,h*.83),(x,y,z)],12,t)
  line(o,"diagonal_support_%d"%j,[(0,0,h*.53),(x*.72,y*.72,h*.86)],6,t)
 for k in range(1,7):
  r0=r*k/6
  pts=[(r0*math.cos(2*math.pi*j/4),r0*math.sin(2*math.pi*j/4),z) for j in range(5)]
  line(o,"square_drying_cord_ring_%d"%k,pts,1.8,"linen_oat")
 cylinder(o,"top_weather_cap",6,4,(0,0,h*.95),t,24,.6)
 return o
def install(register):install_form(register,"clothesline","rotary",rotary,(250,250,210),"Rotary umbrella clothesline with central telescoping pole, four radial arms, diagonal braces and six separate closed drying cord rings",role="outdoor")
