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
from interior_engine.catalog.items.tableware import material_variant,use_material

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
 tub=_loft(o,"moulded_tray_tub",rings,b,bevel_mm=0)
 # 2026-11-19 r13 (review: one smooth monolithic shell; litter a pale featureless cushion):
 # - lacquer bodies get a fine moulded-plastic grain (form-local material variant);
 # - a moulded rib band runs round the outer wall (its inner edge buried in the 1 cm wall),
 #   so the tub has a visible moulded detail under the rolled rim;
 # - the litter is a grey-beige clay-granule material with a lumpy, slightly mounded surface
 #   and a scatter of loose granules on top.
 if b in ("lacquer_sage","lacquer_cream"):
  use_material(tub,material_variant(b,"litter_tub_"+b,rough=.62,noise_scale=2600,noise_detail=3,
                                    bump_strength=.45,bump_distance=.00008))
 zb0,zb1=h*.27,h*.27+2.2;zm=(zb0+zb1)/2
 band=[(A-2.65,B-2.65,zb0-.2),(A-1.75,B-1.75,zb0),(A-1.45,B-1.45,zb0+.5),(A-1.4,B-1.4,zm),
       (A-1.45,B-1.45,zb1-.5),(A-1.75,B-1.75,zb1),(A-2.65,B-2.65,zb1+.2)]
 bV=[];bI=[]
 for A2,B2,zz in band:
  ring=[]
  for k in range(SEG):
   x,y=_ring_xy(A2,B2,2*math.pi*k/SEG);ring.append(len(bV));bV.append((x,y,zz))
  bI.append(ring)
 bF=[]
 for r0,r1 in zip(bI,bI[1:]):
  bF+=[(r0[k],r0[(k+1)%SEG],r1[(k+1)%SEG],r1[k]) for k in range(SEG)]
 bF+=[(bI[-1][k],bI[-1][(k+1)%SEG],bI[0][(k+1)%SEG],bI[0][k]) for k in range(SEG)]
 bob=mesh_object(o,"moulded_rib_band",bV,bF,[b],smooth=True)
 if b in ("lacquer_sage","lacquer_cream"):
  use_material(bob,material_variant(b,"litter_tub_"+b))
 # Litter bed: level fill sitting on the tray floor, edges tucked into the inner wall.
 zl=min(6.0,h*.24)
 frac=(zl-2.4)/((h-1.2)-2.4)
 Ai=(A-4.1)+((A-1.9)-(A-4.1))*frac+.35
 Bi=(B-4.1)+((B-1.9)-(B-4.1))*frac+.35
 def hl(x,y):
  # gentle mound (+4 mm in the middle) and deterministic raked unevenness (+-1.5 mm)
  u,v=x/Ai,y/Bi
  m=.4*max(0.0,1-(u*u+v*v))
  g=.09*math.sin(1.7*x+.6*y)*math.cos(1.3*y-.4*x)+.06*math.sin(3.1*x-2.3*y+1.0)
  return zl+.15+m+g
 litter=[(0,0,1.5),(Ai-1.0,Bi-1.0,1.5),(Ai,Bi,zl)]
 for t in (.985,.95,.88,.78,.66,.54,.42,.3,.18,.08):
  litter.append((Ai*t,Bi*t,hl))
 litter.append((0,0,hl(0,0)))
 lit=_loft(o,"litter_bed",litter,"stone_light")
 grit=material_variant("stone_light","litter_clay_granules",ramp=("#8F877A","#D6CDBD"),rough=.95,
                       noise_scale=700,noise_detail=4,bump_strength=.9,bump_distance=.0012)
 use_material(lit,grit)
 # loose granules (one mesh of small irregular octahedra resting on the bed)
 gV=[];gF=[];seed=12345
 def rnd():
  nonlocal seed
  seed=(seed*1103515245+12345)%2147483648
  return seed/2147483648
 for _ in range(260):
  t=.85*math.sqrt(rnd());ang=2*math.pi*rnd()
  x,y=_ring_xy(Ai*t,Bi*t,ang)
  r=.18+.2*rnd();z=hl(x,y)+r*.45
  c=len(gV)
  gV+=[(x+r,y,z),(x-r*.9,y,z),(x,y+r*.95,z),(x,y-r,z),(x,y,z+r*.8),(x,y,z-r*.8)]
  for f in ((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)):
   gF.append(tuple(c+i for i in f))
 use_material(mesh_object(o,"litter_granules",gV,gF,["stone_light"],smooth=False),grit)
 return o


def install(register):
 install_form(register,"pet_litter_box","open",open,[55, 42, 27],"ChatGPT-authored distinct topology for pet_litter_box/open; geometry is a visual reference, not a safety-certified product",role="equipment")
