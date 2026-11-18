"""Raised single-bowl pet feeder pet_feeder/single.

2026-11-18 repair r11 (review: 'single' had two bowls; bowls were closed discs on thin stilts,
interior invisible; pins floated; a loose centre divider): one stainless bowl with a real turned
wall, open interior and a rolled flange hangs in a round hole cut through a rounded wooden top
board (the flange rests on the board). The board sits on four tapered legs joined by two side
aprons, with rubber feet. Lacquer bodies are painted wood (Form-local oak-grain variant tinted to
the lacquer colour). Same params/defaults/bbox (45 x 29 x 24).
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,tapered_leg
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.lamp import lathe
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items.tableware import material_variant

PAINT={"lacquer_sage":("#93A188","#B9C4AD"),"lacquer_cream":("#E6DDCB","#F7F1E6")}


def _paint(b):
 if b not in PAINT:return b
 key="pet_feeder_painted_%s_r11"%b
 material_variant("oak",key,ramp=PAINT[b],rough=.5)
 return key


def _board_with_hole(o,part,A,B,R,zb,zt,mat,n=8,seg=96):
 """Rounded-rectangle (superellipse |x/A|^n+|y/B|^n=1) slab from zb to zt with a round hole of
 radius R at the centre. Outer and hole rings share the angular sampling, so every face is a
 clean quad; normals point out of the solid."""
 V=[]
 for k in range(seg):
  a=2*math.pi*k/seg;c,s=math.cos(a),math.sin(a)
  rr=(abs(c/A)**n+abs(s/B)**n)**(-1.0/n)
  for z in (zt,zb):
   V.append((rr*c,rr*s,z))          # outer top / outer bottom
  for z in (zt,zb):
   V.append((R*c,R*s,z))            # hole top / hole bottom
 To=lambda k:4*(k%seg);Bo=lambda k:4*(k%seg)+1;Ti=lambda k:4*(k%seg)+2;Bi=lambda k:4*(k%seg)+3
 F=[]
 for k in range(seg):
  j=k+1
  F.append((Ti(k),To(k),To(j),Ti(j)))       # top, +Z
  F.append((Bi(k),Bi(j),Bo(j),Bo(k)))       # bottom, -Z
  F.append((Bo(k),Bo(j),To(j),To(k)))       # outer wall, outward
  F.append((Bi(k),Ti(k),Ti(j),Bi(j)))       # hole wall, towards the hole centre
 return mesh_object(o,part,V,F,[mat],smooth=False,bevel_mm=2.5)


def single(p):
 o=root("pet_feeder_single")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=_paint(p["body"]),p["trim"]
 bt=2.4                       # board thickness
 zt=h-.25                     # board top (bowl flange rests on it)
 zb=zt-bt
 R=min(10.0,d*.345)           # hole radius
 # Stainless bowl: outside up -> flange -> rolled edge -> inside down (closed section).
 rb=R-.15                     # bowl wall radius in the hole
 zf=zt-.05                    # flange underside (sunk 0.5 mm into the board)
 dep=min(7.4,zb-3.0)
 z0=zt-dep
 fl=R+1.85
 prof=[(0,z0),(rb*.77,z0),(rb*.85,z0+.4),(rb*.945,z0+2.9),(rb,zf),(fl-.35,zf),(fl,zf+.15),(fl-.35,h),
       (rb-.25,h),(rb*.945-.25,z0+3.0),(rb*.85-.25,z0+.65),(rb*.77-.2,z0+.25),(0,z0+.25)]
 lathe(o,"stainless_bowl",prof,"stainless",64)
 _board_with_hole(o,"top_board",w/2,d/2,R,zb,zt,b)
 # Legs, aprons, feet.
 lx,ly=w/2-5.5,d/2-5.0
 for sx in (-1,1):
  for sy in (-1,1):
   tapered_leg(o,"leg_%d_%d"%(sx,sy),3.6,2.8,zb+.3-.5,(sx*lx,sy*ly,(zb+.3+.5)/2),b,16)
   cylinder(o,"rubber_foot_%d_%d"%(sx,sy),1.5,.6,(sx*lx,sy*ly,.3),"rubber_black",24,.2)
  cube(o,"side_apron_%d"%sx,(1.8,2*ly,4.0),(sx*lx,0,zb-2.0+.05),b,1)
 return o


def install(register):
 install_form(register,"pet_feeder","single",single,[45, 29, 24],"ChatGPT-authored distinct topology for pet_feeder/single; geometry is a visual reference, not a safety-certified product",role="equipment")
