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
 # 2026-11-19 r15 (review: wall height read inconsistently between back and back_threequarter):
 # the rim is now a real high-back splash-guard tray -- full height h along the back wall, the
 # side walls ease down towards the front, and the front wall carries the low entry cut-out. The
 # far front rim therefore sits well below the near back rim in the back view (no "dip").
 drop=min(5.5,h*.2)           # front-corner rim height below the back rim
 dip=min(8.5,h*.32)           # entry cut-out depth below the front rim
 def rim(x,y,off):
  t=min(1.0,max(0.0,(B*.25-y)/(B*1.15)))
  base=h-drop*(t*t*(3-2*t))
  g=0.0
  if y<0 and abs(y)>B*.6:
   ax=abs(x);x0,x1=w*.18,w*.27
   g=1.0 if ax<=x0 else (0.0 if ax>=x1 else .5+.5*math.cos(math.pi*(ax-x0)/(x1-x0)))
  return base-dip*g+off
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
 # r15: band lowered to the foot (it was swallowed by the steeper wall under the entry sill)
 zb0,zb1=h*.15,h*.15+2.0;zm=(zb0+zb1)/2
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
 # Litter bed (r15: review said pale plaster slab, pits read as holes, sat low with a hard edge at
 # the sill). Now filled to ~3 cm under the entry sill; the edge follows the sloping inner wall
 # exactly at every angle (buried 3 mm in the wall) and banks up against it; the surface is a
 # dense mesh with real granular relief; loose granules in three clay tones sit half-embedded.
 zl=min(9.6,h*.355)
 rr=lambda A2,B2,a:math.hypot(*_ring_xy(A2,B2,a))
 seed=[12345]
 def rnd():
  seed[0]=(seed[0]*1103515245+12345)%2147483648
  return seed[0]/2147483648
 def hsh(i,j):
  n=(i*73856093^j*19349663^0x5bd1e995)&0xffffffff
  n=(n^(n>>13))*1274126177&0xffffffff
  return ((n^(n>>16))&0xffff)/65535.0
 NR=34;SL=256
 edge=[]
 for k in range(SL):
  a=2*math.pi*k/SL
  x1,y1=_ring_xy(A-1.9,B-1.9,a)
  zt=rim(x1,y1,-1.2)
  f=(zl-2.4)/(zt-2.4)
  edge.append((a,rr(A-4.1,B-4.1,a)+(rr(A-1.9,B-1.9,a)-rr(A-4.1,B-4.1,a))*f+.3))
 def surf(x,y,t,i,k):
  m=.5*max(0.0,1-t*t)                                   # gentle central mound
  rake=.12*math.sin(1.7*x+.6*y)*math.cos(1.3*y-.4*x)+.08*math.sin(3.1*x-2.3*y+1.0)
  bank=.55*max(0.0,(t-.86)/.14)**2                      # litter banks up against the wall
  # granular relief, 1-3 mm; faded where the rings get dense near the centre so no sliver flips
  amp=min(1.0,(2*math.pi*math.hypot(x,y)/SL)/.45)
  grain=amp*(.16*(hsh(i,k)-.5)+.09*(hsh(i+97,k*3+1)-.5))
  if y<-B*.55 and abs(x)<w*.24: m-=.35*(1-t)            # slight scrape-down at the entry
  return zl+m+rake+bank+(grain if t<.99 else 0.0)
 V=[(0.0,0.0,surf(0,0,0,0,0))];F=[]
 rings=[]
 for i in range(1,NR+1):
  t=i/NR;ring=[]
  for k,(a,re) in enumerate(edge):
   c,s_=math.cos(a),math.sin(a);x,y=re*t*c,re*t*s_
   ring.append(len(V));V.append((x,y,surf(x,y,t,i,k)))
  rings.append(ring)
 F+=[(0,rings[0][k],rings[0][(k+1)%SL]) for k in range(SL)]
 for r0,r1 in zip(rings,rings[1:]):
  F+=[(r0[k],r1[k],r1[(k+1)%SL],r0[(k+1)%SL]) for k in range(SL)]
 lit=mesh_object(o,"litter_bed",V,F,["stone_light"],smooth=True)
 grit=material_variant("stone_light","litter_clay_bed_r15c",ramp=("#57534A","#9E998C"),rough=.97,
                       noise_scale=2200,noise_detail=6,bump_strength=.7,bump_distance=.0006)
 use_material(lit,grit)
 # buried skirt + base (flat-shaded separate mesh, so the fold at the wall does not bend normals)
 sV=[];sF=[]
 for (a,re),vi in zip(edge,rings[-1]):
  sV.append(V[vi])
 for a,re in edge:
  sV.append(((re-1.0)*math.cos(a),(re-1.0)*math.sin(a),1.5))
 sV.append((0.0,0.0,1.5));bot=len(sV)-1
 sF+=[(k,SL+k,SL+(k+1)%SL,(k+1)%SL) for k in range(SL)]
 sF+=[(SL+k,bot,SL+(k+1)%SL) for k in range(SL)]
 use_material(mesh_object(o,"litter_bed_base",sV,sF,["stone_light"],smooth=False),grit)
 # loose granules: irregular octahedra, half-embedded, three clay tones
 tones=(("litter_granule_dark_r15b",("#2F2A25","#4A433B"),.32),("litter_granule_mid_r15b",("#625949","#7E7462"),.72),("litter_granule_light_r15b",("#968B77","#B0A590"),1.0))
 G=[([],[]) for _ in tones]
 for _ in range(2400):
  t=.93*math.sqrt(rnd());k=int(rnd()*SL)%SL
  a,re=edge[k];x,y=re*t*math.cos(a),re*t*math.sin(a)
  r=.18+.26*rnd()**1.5
  z=surf(x,y,t,0,0)-.03+r*.25
  u=rnd();gi=0 if u<tones[0][2] else (1 if u<tones[1][2] else 2)
  gV,gF=G[gi];c=len(gV);j=rnd()
  gV+=[(x+r,y+r*.2*j,z),(x-r*.9,y,z),(x,y+r*.95,z),(x+r*.1,y-r,z),(x,y,z+r*(.5+.4*j)),(x,y,z-r*.8)]
  for f in ((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)):
   gF.append(tuple(c+i for i in f))
 for (key,col,_),(gV,gF) in zip(tones,G):
  use_material(mesh_object(o,key,gV,gF,["stone_light"],smooth=False),
               material_variant("stone_light",key,ramp=col,rough=.95))
 return o


def install(register):
 install_form(register,"pet_litter_box","open",open,[55, 42, 27],"ChatGPT-authored distinct topology for pet_litter_box/open; geometry is a visual reference, not a safety-certified product",role="equipment")
