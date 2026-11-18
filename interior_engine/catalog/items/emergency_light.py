"""Ceiling-mounted dual-head emergency luminaire with two directional flood heads and indicator.

2026-11-17 repair r10: rebuilt as a real twin-spot ceiling emergency light that hangs below its
origin (ceiling plane z=0, max z=0), like the published co_alarm / camera_security ceiling Forms.
A slim recessed back plate carries a full-width battery housing; two round spot heads hang under
its ends on swivel stems and knuckles, aimed down and forward. Each head is a turned reflector cup
with a polished reflector, LED emitter and frosted lens. The housing front carries the charge LED,
test button and a rating label with pictogram; a cable gland enters at the back."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items.lamp import lathe
from interior_engine.catalog.items.tableware import material_variant,use_material
from interior_engine.catalog.items._night14_contract import install_form

TILT=math.radians(30)  # head axis tilt from straight down, toward the front (-Y)


def _head(o,sx,P,R,L,b):
 """Spot head: local +Z (lathe axis) points down/forward; P is the centre of the back cap."""
 th=math.pi-TILT
 def place(ob):
  ob.location=tuple(v/100 for v in P);ob.rotation_euler[0]=th;return ob
 tag="left" if sx<0 else "right"
 place(lathe(o,"directional_lamp_"+tag,[(0,0),(R*.55,0),(R*.8,L*.35),(R*.97,L*.8),(R,L),(R-.35,L),
   (R-.35,L*.4),(0,L*.4)],b,64))
 place(lathe(o,"reflector_"+tag,[(0,L*.42),(R-.4,L*.42),(R-.4,L*.88),(R-.55,L*.88),(R*.25,L*.5),(0,L*.5)],"stainless",64))
 place(lathe(o,"led_emitter_"+tag,[(0,L*.49),(R*.18,L*.49),(R*.18,L*.56),(0,L*.56)],"ceramic_white",32))
 lens=place(lathe(o,"diffuser_"+tag,[(0,L*.9),(R-.38,L*.9),(R-.38,L*.97),(R*.5,L*.99),(0,L)],"glass",64))
 use_material(lens,material_variant("glass","emergency_lens_frost_r10",color="#E3EAEA",rough=.32,transmission=.62,preview_alpha=.55))


def ceiling(p):
 o=root("emergency_light_ceiling");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 k=h/13.0;yd=d-1.0;zb=-6.0*k
 # Slim back plate set in from the housing edges (shadow gap at the ceiling), then the housing.
 cube(o,"ceiling_mounting_plate",(w-4,yd-2,.8),(0,0,-.4),t,.5)
 cube(o,"central_battery_housing",(w,yd,-zb-.6),(0,0,(zb-.6)/2),b,4)
 cube(o,"underside_rating_label",(w*.18,yd*.23,.2),(0,0,zb-.05),"book_paper",.3)
 # Front fascia: charge LED, test button, label with green pictogram and two text lines.
 yf=-yd/2;zm=(zb-.6)/2
 cylinder(o,"charge_status_led",.35,.6,(w*.17,yf,zm),"leaf_green",16,.1).rotation_euler[0]=math.pi/2
 cylinder(o,"test_button",.7,.8,(w*.105,yf,zm),"rubber_black",24,.2).rotation_euler[0]=math.pi/2
 cube(o,"front_rating_label",(w*.24,.2,yd*.18),(-w*.21,yf-.05,zm),"book_paper",.3)
 cube(o,"exit_pictogram",(yd*.16,.1,yd*.12),(-w*.21-w*.07,yf-.18,zm),"leaf_green",.2)
 for i,dz in enumerate((.35,-.35)):
  cube(o,"label_text_line_%d"%i,(w*.12,.06,.22),(-w*.17,yf-.16,zm+dz*k),"wick_black",0)
 cylinder(o,"rear_cable_gland",1.0,1.2,(w*.32,yd/2+.4,zm),"rubber_black",24,.2).rotation_euler[0]=math.pi/2
 # Heads: lowest rim point exactly at z=-h.
 R=3.8*min(k,d/14.0);L=4.4*k;ct,st=math.cos(TILT),math.sin(TILT)
 Pz=-h+ct*L+st*R;Py=yd*.138
 for sx in (-1,1):
  x=sx*(w/2-6.0)
  _head(o,sx,(x,Py,Pz),R,L,b)
  ky,kz=Py-st*.8,Pz-ct*.8
  cylinder(o,"swivel_stem_%s"%("left" if sx<0 else "right"),.9,(zb+.4)-(kz+.4),(x,ky,((zb+.4)+(kz+.4))/2),t,24,.2)
  cylinder(o,"adjustable_pivot_%s"%("left" if sx<0 else "right"),1.2,5.0,(x,ky,kz),b,32,.4).rotation_euler[1]=math.pi/2
 return o


def _hanging(register):
 """install_form reports a floor-style box (z 0..h); this Form hangs below the ceiling plane."""
 def reg(family,form,fn,params,md,*a,**kw):
  # Measured at the default parameters: housing 38 x 13, test button front y=-6.9, gland back
  # y=7.5, ceiling z=0, lowest lens-rim point z=-13.
  md=dict(md,bbox_cm={"min":[-19,-6.9,-13],"max":[19,7.5,0],"size":[38,14.4,13]})
  return register(family,form,fn,params,md,*a,**kw)
 return reg


def install(register):
 install_form(_hanging(register),"emergency_light","ceiling",ceiling,[38,14,13],"Ceiling-mounted dual-head emergency luminaire with two directional flood heads and indicator",mount="ceiling",role="lighting")
