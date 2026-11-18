"""Open litter tray pet_litter_box/open.

2026-11-18 repair r11 (review: front dark rectangle looked stuck on; dark rails stuck out past the
walls; grille-like floor slats; flat sage walls with no moulded rim, read as a drawer): one
moulded plastic tub. Its rounded-rectangle section (superellipse) tapers from the foot ring to a
flared, rolled rim; the wall has a real 1 cm thickness, and the rim dips smoothly to a low
cut-out entry in the front (-Y) wall. A level bed of litter fills the bottom. No rails, slats or
patches. Same params/defaults/bbox (55 x 42 x 27).
"""
import math
from interior_engine.catalog.modeling import root
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items._decor import mesh_object

N_EXP=5.0
SEG=128


def _ring_xy(A,B,a):
 c,s=math.cos(a),math.sin(a)
 rr=(abs(c/A)**N_EXP+abs(s/B)**N_EXP)**(-1.0/N_EXP)
 return rr*c,rr*s


def _loft(o,part,rings,mat,bevel_mm=0):
 """Lathe-like loft of superellipse rings. rings: list of (A,B,zfun) or (0,0,z) poles, traced
 like a lathe profile (bottom centre -> outside up -> rim -> inside down -> top centre) so the
 same face winding as lamp.lathe gives outward normals. zfun(x,y) -> z, or a constant."""
 V=[];idx=[]
 for A,B,zf in rings:
  if A<=0:
   idx.append([len(V)]);V.append((0.0,0.0,zf));continue
  ring=[]
  for k in range(SEG):
   x,y=_ring_xy(A,B,2*math.pi*k/SEG)
   z=zf(x,y) if callable(zf) else zf
   ring.append(len(V));V.append((x,y,z))
  idx.append(ring)
 F=[]
 for a,b in zip(idx,idx[1:]):
  if len(a)==1:F+=[(a[0],b[(k+1)%SEG],b[k]) for k in range(SEG)]
  elif len(b)==1:F+=[(a[k],a[(k+1)%SEG],b[0]) for k in range(SEG)]
  else:F+=[(a[k],a[(k+1)%SEG],b[(k+1)%SEG],b[k]) for k in range(SEG)]
 return mesh_object(o,part,V,F,[mat],smooth=True,bevel_mm=bevel_mm)


def open(p):
 o=root("pet_litter_box_open")
 w,d,h=p["width"],p["depth"],p["height"]
 b=p["body"]
 A,B=w/2,d/2                  # rim outline (bbox)
 dip=min(11.0,h*.42)          # front entry depth below the rim
 def rim(x,y,off):
  # smooth dip only on the front (-Y) wall, flat over |x| < 0.18w, eased out by 0.27w
  g=0.0
  if y<0 and abs(y)>B*.6:
   ax=abs(x);x0,x1=w*.18,w*.27
   g=1.0 if ax<=x0 else (0.0 if ax>=x1 else .5+.5*math.cos(math.pi*(ax-x0)/(x1-x0)))
  return h-dip*g+off
 R=lambda off:(lambda x,y:rim(x,y,off))
 rings=[(0,0,.3),(A-3.5,B-3.5,.3),(A-3.2,B-3.2,0.0),(A-2.5,B-2.5,.6),
        (A-.9,B-.9,R(-1.6)),(A-.2,B-.2,R(-.95)),(A,B,R(-.45)),(A-.2,B-.2,R(0.0)),
        (A-1.2,B-1.2,R(-.05)),(A-1.9,B-1.9,R(-1.2)),(A-4.1,B-4.1,2.4),(A-4.9,B-4.9,1.6),(0,0,1.6)]
 _loft(o,"moulded_tray_tub",rings,b,bevel_mm=0)
 # Litter bed: level fill sitting on the tray floor, edges tucked into the inner wall.
 zl=min(6.0,h*.24)
 frac=(zl-2.4)/((h-1.2)-2.4)
 Ai=(A-4.1)+((A-1.9)-(A-4.1))*frac+.35
 Bi=(B-4.1)+((B-1.9)-(B-4.1))*frac+.35
 litter=[(0,0,1.5),(Ai-1.0,Bi-1.0,1.5),(Ai,Bi,zl),(Ai-3.0,Bi-3.0,zl+.25),(0,0,zl+.3)]
 _loft(o,"litter_bed",litter,"stone_light")
 return o


def install(register):
 install_form(register,"pet_litter_box","open",open,[55, 42, 27],"ChatGPT-authored distinct topology for pet_litter_box/open; geometry is a visual reference, not a safety-certified product",role="equipment")
