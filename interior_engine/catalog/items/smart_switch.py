"""Flush wall switch: slim soft-edged cover plate on the wall, a dark switch insert and two
independent rockers shown in opposite positions (one pressed at the top, one at the bottom),
each with a small lit status LED and a printed mark. Front faces -Y, back on the wall (y=d/2).

2026-11-18 repair r11 (review: oversized black screw discs on the face; rockers and field in the
same sage as the plate with no visible travel or label; a 4.4 cm deep solid backplate with a
dark frame reading as a separate plate): the visible product is now what a flush switch shows -
a 0.9 cm plate (the in-wall mechanism is not modelled), no exposed screws, a dark insert whose
edge reads as the shadow gap around contrasting rockers that visibly rock about their axle.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.tableware import material_variant

Q=math.pi/2


def _on(c,th,lx,ly,lz):
 """World position of a point (lx,ly,lz) of a part centred at c and rotated th about X."""
 return (c[0]+lx,c[1]+ly*math.cos(th)-lz*math.sin(th),c[2]+ly*math.sin(th)+lz*math.cos(th))


def flush(p):
 o=root("smart_switch_flush");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 material_variant("glass_opal","smart_switch_led_r11",color="#9FE0B4",rough=.2)
 rk="lacquer_sage" if b=="lacquer_cream" else "lacquer_cream"
 hy=d/2;pt=.9
 cube(o,"flush_mount_backplate",(w,pt,h),(0,hy-pt/2,h/2),b,2.5,3)
 fw=w*.7;fh=h*.7
 cube(o,"inner_recessed_switch_field",(fw,.3,fh),(0,hy-pt-.1,h/2),"vinyl_charcoal",.6)
 rw=(fw-.3)/2;rh=fh-.3;yr=hy-pt-.3
 for s,th in ((-1,-.06),(1,.06)):
  c=(s*(rw/2+.05),yr,h/2)
  r=cube(o,"independent_rocker_"+str(s),(rw,.5,rh),c,rk,1,3);r.rotation_euler[0]=th
  led=cylinder(o,"status_indicator_"+str(s),.16,.06,_on(c,th,0,-.27,rh*.38),"smart_switch_led_r11",24,.2)
  led.rotation_euler[0]=Q+th
  m=cube(o,"rocker_mark_"+str(s),(.8,.04,.12),_on(c,th,0,-.26,-rh*.33),"rubber_black",0)
  m.rotation_euler[0]=th
 return o


def _measured(register):
 """install_form reports the nominal box; the plate stands 1.65 cm off the wall."""
 def reg(family,form,fn,params,md,*a,**k):
  md=dict(md,bbox_cm={"min":[-4.5,0.353,0.0],"max":[4.5,2.0,9.0],"size":[9.0,1.647,9.0]})
  return register(family,form,fn,params,md,*a,**k)
 return reg


def install(register):install_form(_measured(register),"smart_switch","flush",flush,(9,4,9),"Flush dual rocker wall switch with recessed backplate, two separate controls and status LEDs",mount="wall",role="equipment")
