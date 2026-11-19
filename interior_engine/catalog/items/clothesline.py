"""Rotary clothesline with telescoping mast, four radial arms and multiple concentric drying cords."""
import math
from interior_engine.catalog.modeling import root,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def rotary(p):
 o=root("clothesline_rotary");w,d,h=p["width"],p["depth"],p["height"];t=p["trim"];b=p["body"]
 f=h/210.0;tube="metal_light"
 # Ground sleeve: flanged socket with a lipped mouth and a side thumb screw (not a plain can).
 cylinder(o,"ground_socket_flange",7.5,1.2,(0,0,.9),b,48,.4)
 cylinder(o,"ground_socket",4.2,22*f,(0,0,.3+11*f),t,32,.5)
 cylinder(o,"ground_socket_lip",5.0,2.4,(0,0,22*f-.6),t,32,.6)
 line(o,"ground_socket_thumb_screw",[(3.6,0,15*f),(8.2,0,15*f)],6,t)
 line(o,"ground_socket_thumb_knob",[(7.6,0,15*f),(9.6,0,15*f)],16,b)
 # Telescoping mast: wide lower tube, narrower upper tube, clamp collar where they overlap.
 lo0,lo1=6*f,121*f;up0,up1=110*f,196*f
 cylinder(o,"telescoping_central_mast",2.8,lo1-lo0,(0,0,(lo0+lo1)/2),tube,40,.5)
 cylinder(o,"telescoping_upper_mast",2.3,up1-up0,(0,0,(up0+up1)/2),tube,40,.5)
 cylinder(o,"telescoping_clamp_collar",3.5,6*f,(0,0,lo1),t,32,.6)
 line(o,"clamp_lever",[(3.0,0,lo1),(8.5,0,lo1-3*f)],7,t)
 cylinder(o,"top_weather_cap",3.7,4,(0,0,up1+.5),t,32,1.0)
 # Rotor head hub that the arms plug into, and the brace slider collar lower down.
 hz=.83*h
 cylinder(o,"upper_locking_collar",4.8,8,(0,0,hz),t,40,.8)
 bz=.53*h
 cylinder(o,"brace_slider_collar",3.8,6,(0,0,bz),t,32,.6)
 r=min(w,d)*.46;zt=.88*h;s0=3.0
 def arm_z(s):return hz+(s-s0)/(r-s0)*(zt-hz)
 for j in range(4):
  a=math.pi*j/2;c,sn=math.cos(a),math.sin(a)
  line(o,"folding_radial_arm_%d"%j,[(s0*c,s0*sn,hz),(r*c,r*sn,zt)],14,tube)
  e=r+3.0;line(o,"arm_end_cap_%d"%j,[((r-.5)*c,(r-.5)*sn,zt-.05),(e*c,e*sn,zt+(e-r)*(zt-hz)/(r-s0))],17,t)
  sb=r*.62
  line(o,"diagonal_support_%d"%j,[(3.2*c,3.2*sn,bz),(sb*c,sb*sn,arm_z(sb)-.4)],8,tube)
  line(o,"brace_arm_clip_%d"%j,[((sb-1.6)*c,(sb-1.6)*sn,arm_z(sb-1.6)),((sb+1.6)*c,(sb+1.6)*sn,arm_z(sb+1.6))],19,t)
 # Six closed cord rings, each threaded through the arms at that arm's own height.
 out=r-6.0
 for k in range(1,7):
  s=s0+4.0+(out-s0-4.0)*k/6;z=arm_z(s)+.9
  pts=[(s*math.cos(math.pi*j/2),s*math.sin(math.pi*j/2),z) for j in range(5)]
  line(o,"square_drying_cord_ring_%d"%k,pts,4.0,"vinyl_charcoal")
 return o
def install(register):install_form(register,"clothesline","rotary",rotary,(250,250,210),"Rotary umbrella clothesline with central telescoping pole, four radial arms, diagonal braces and six separate closed drying cord rings",role="outdoor")
