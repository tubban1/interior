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


def _loft(o,part,rings,mat,bevel_mm=0,warp=None):
 """Lathe-like loft of superellipse rings. rings: list of (A,B,zfun) or (0,0,z) poles, traced
 like a lathe profile (bottom centre -> outside up -> rim -> inside down -> top centre) so the
 same face winding as lamp.lathe gives outward normals. zfun(x,y) -> z, or a constant."""
 V=[];idx=[]
 for A,B,zf in rings:
  if A<=0:
   idx.append([len(V)]);V.append((0.0,0.0,zf));continue
  ring=[];ri=len(idx)
  for k in range(SEG):
   x,y=_ring_xy(A,B,2*math.pi*k/SEG)
   z=zf(x,y) if callable(zf) else zf
   if warp:x,y=warp(ri,x,y)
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
 # 2026-11-19 r15: high-back splash-guard tray -- full height h along the back wall, the side walls
 # ease down towards the front, and the front wall carries the low entry cut-out.
 # r17 (review: litter level with the entry sill, would spill): the cut-out is shallower, so the sill
 # stands ~6 cm above the litter as a real threshold lip.
 drop=min(5.5,h*.2)           # front-corner rim height below the back rim
 dip=min(5.6,h*.21)           # entry cut-out depth below the front rim (r20: shallower, higher sill)
 def rim(x,y,off):
  t=min(1.0,max(0.0,(B*.25-y)/(B*1.15)))
  base=h-drop*(t*t*(3-2*t))
  return base-dip*notch(x,y)+off
 def notch(x,y):
  if y<0 and abs(y)>B*.6:
   ax=abs(x);x0,x1=w*.18,w*.27
   return 1.0 if ax<=x0 else (0.0 if ax>=x1 else .5+.5*math.cos(math.pi*(ax-x0)/(x1-x0)))
  return 0.0
 def inset(x,y):
  # r20 (review: kink/bulge in the front-corner silhouette): the wall rings step out a fixed 2.4 cm
  # over the local wall height, so under the lower entry notch the wall flared faster and bulged.
  # Keep one uniform draft in z instead: the notch section is pulled in by the radius the draft has
  # not yet reached at that lower height (front wall is flat there, so a pure +y shift).
  g=notch(x,y)
  if g<=0.0:return 0.0
  t=min(1.0,max(0.0,(B*.25-y)/(B*1.15)))
  top0=h-drop*(t*t*(3-2*t))-3.4
  return 2.4*dip*g/(top0-1.0)
 R=lambda off:(lambda x,y:rim(x,y,off))
 # r19 (review: the rim band stood ~1.3 cm proud of the wall, so wherever the rim slopes -- the entry
 # notch, the side walls easing down -- it showed edge-on as a thin fin / 'ears'; foot bead, release
 # groove, grip pockets and stiffening step made the walls look lumpy and banded): one clean moulded
 # shell. Rounded foot radius, a single evenly drafted wall (many evenly spaced rings, so the smooth
 # shading stays even), then a fine stiffening line into a slim rolled rim that sits flush with
 # the wall (<1.5 mm proud) and follows the rim line (and the entry dip) all the way round. Wall 1 cm thick.
 NW=9
 wall=[(A-2.55+2.4*f,B-2.55+2.4*f,(lambda f:(lambda x,y:1.0+f*(rim(x,y,-3.4)-1.0)))(f))
       for f in [i/NW for i in range(1,NW+1)]]
 rings=([(0,0,.35),(A-3.6,B-3.6,.35),(A-3.3,B-3.3,.04),(A-3.0,B-3.0,0.0),(A-2.72,B-2.72,.22),
         (A-2.58,B-2.58,.6),(A-2.55,B-2.55,1.0)]+wall+
        [(A-.12,B-.12,R(-3.25)),(A-.07,B-.07,R(-3.0)),(A-.06,B-.06,R(-1.15)),(A-.02,B-.02,R(-.8)),
         (A,B,R(-.42)),(A-.14,B-.14,R(-.04)),(A-.55,B-.55,R(0.0)),(A-1.05,B-1.05,R(-.18)),
         (A-1.4,B-1.4,R(-.7)),(A-1.5,B-1.5,R(-1.5)),(A-1.52,B-1.52,R(-3.4)),
         (A-3.55,B-3.55,2.3),(A-3.85,B-3.85,1.85),(A-4.4,B-4.4,1.6),(0,0,1.6)])
 # per-ring weight of the notch inset: 0 on the foot, rising with the wall, 1 on the rim band and the
 # top of the inner wall, 0 again at the inner floor.
 wts=[0.0]*7+[i/NW for i in range(1,NW+1)]+[1.0]*11+[0.0]*4
 assert len(wts)==len(rings)
 def warp(ri,x,y):
  k=wts[ri]*inset(x,y)
  return x,(y+k if k else y)
 tub=_loft(o,"moulded_tray_tub",rings,b,bevel_mm=0,warp=warp)
 # satin injection-moulded PP: lower roughness for a soft sheen and rim highlights, a fine
 # orange-peel bump and a faint tonal mottle (form-local material variant).
 if b in ("lacquer_sage","lacquer_cream"):
  rmp={"lacquer_sage":("#78856F","#A0AC96"),"lacquer_cream":("#DED4C2","#F3ECE0")}[b]
  use_material(tub,material_variant(b,"litter_tub_r19_"+b,ramp=rmp,rough=.4,noise_scale=900,noise_detail=6,
                                    bump_strength=.35,bump_distance=.00025))
 # Litter bed. r19 (review: flat speckled decal, only ~9.6 cm high so front/back/low views showed
 # no litter; GLB 15 MB from 4400 flat-shaded granules): the bed now fills to ~3 cm under the entry
 # sill, carries real per-vertex granular relief, a ragged bank where it meets the wall, two scoop
 # furrows, and a few hundred low-poly granules mostly along the wall line (~1/10 the vertices).
 sill=rim(0.0,-B,0.0)
 # r20 (review: litter top ~13 cm, flush with the lowest point of the entry notch): bed ~5 cm under
 # the sill, which also sits higher now, as on real open trays.
 zl=min(sill-6.0,h*.38)
 rr=lambda A2,B2,a:math.hypot(*_ring_xy(A2,B2,a))
 seed=[12345]
 def rnd():
  seed[0]=(seed[0]*1103515245+12345)%2147483648
  return seed[0]/2147483648
 def hsh(i,j):
  n=(i*73856093^j*19349663^0x5bd1e995)&0xffffffff
  n=(n^(n>>13))*1274126177&0xffffffff
  return ((n^(n>>16))&0xffff)/65535.0
 NR=52;SL=256
 edge=[]
 for k in range(SL):
  a=2*math.pi*k/SL
  x1,y1=_ring_xy(A-1.52,B-1.52,a)
  zt=rim(x1,y1,-3.4)
  f=(zl+.6-2.3)/(zt-2.3)          # radius of the inner wall a little above the bed (bank height)
  edge.append((a,rr(A-3.55,B-3.55,a)+(rr(A-1.52,B-1.52,a)-rr(A-3.55,B-3.55,a))*f+.25
               -inset(x1,y1)*f*abs(math.sin(a))))
 furrows=[(-.55,.35,.05,-.15),(.15,.45,.6,-.05)]
 def seg_d(x,y,x0,y0,x1,y1):
  dx,dy=x1-x0,y1-y0;L2=dx*dx+dy*dy
  u=max(0.0,min(1.0,((x-x0)*dx+(y-y0)*dy)/L2))
  return math.hypot(x-x0-u*dx,y-y0-u*dy),u
 def base_surf(x,y,t,k=0):
  m=.9*max(0.0,1-t*t)**1.5
  lump=.22*math.sin(.9*x+.5*y+.7)*math.cos(.7*y-.35*x)+.14*math.sin(1.9*x-1.4*y+1.0)*math.cos(1.6*x+1.1*y)
  rag=.75+.5*hsh(k//3,7)                                 # ragged bank line along the wall
  bank=.65*rag*max(0.0,(t-.84)/.16)**2
  sc=0.0
  for fx0,fy0,fx1,fy1 in furrows:
   dd,u=seg_d(x,y,fx0*A,fy0*B,fx1*A,fy1*B)
   end=math.sin(math.pi*u)**.6
   sc+=end*(-1.05*math.exp(-(dd/1.6)**2)+.45*math.exp(-((dd-2.5)/.9)**2))
  if y<-B*.55 and abs(x)<w*.24: m-=.3*(1-t)
  return zl+m+lump+bank+sc*(1.0 if t<.9 else max(0.0,(1-t)/.1))
 def surf(x,y,t,i,k):
  amp=min(1.0,(2*math.pi*math.hypot(x,y)/SL)/.4)
  grain=amp*(.26*(hsh(i,k)-.5)+.14*(hsh(i+97,k*3+1)-.5)+.08*(hsh(i//2+31,k//2+5)-.5))
  return base_surf(x,y,t,k)+(grain if t<.99 else 0.0)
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
 grit=material_variant("stone_light","litter_clay_bed_r19",ramp=("#4F4639","#A4977F"),rough=.97,
                       noise_scale=520,noise_detail=8,bump_strength=1.0,bump_distance=.0025)
 use_material(lit,grit)
 # buried skirt + base (flat-shaded separate mesh, so the fold at the wall does not bend normals)
 sV=[];sF=[]
 for vi in rings[-1]:
  sV.append(V[vi])
 for a,re in edge:
  sV.append(((re-1.6)*math.cos(a),(re-1.6)*math.sin(a),1.7))
 sV.append((0.0,0.0,1.7));bot=len(sV)-1
 sF+=[(k,SL+k,SL+(k+1)%SL,(k+1)%SL) for k in range(SL)]
 sF+=[(SL+k,bot,SL+(k+1)%SL) for k in range(SL)]
 use_material(mesh_object(o,"litter_bed_base",sV,sF,["stone_light"],smooth=False),grit)
 # loose granules: low-poly jittered octahedra, half-embedded; ~60% piled along the wall line
 OV=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]
 OF=[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]
 tones=(("litter_granule_dark_r19",("#3E372F","#544B40"),.16),("litter_granule_mid_r19",("#6A6152","#807665"),.6),
        ("litter_granule_light_r19",("#A39782","#BBB09C"),1.0))
 G=[([],[]) for _ in tones]
 for n_ in range(900):
  t=(.86+.12*rnd()) if n_%5<3 else .9*math.sqrt(rnd())
  k=int(rnd()*SL)%SL
  a,re=edge[k];x,y=re*t*math.cos(a),re*t*math.sin(a)
  r=.12+.18*rnd()**2
  z=base_surf(x,y,t,k)+r*.15
  u=rnd();gi=0 if u<tones[0][2] else (1 if u<tones[1][2] else 2)
  gV,gF=G[gi];c=len(gV)
  sz=.6+.25*rnd();rot=rnd()*2*math.pi;cr,sr=math.cos(rot),math.sin(rot)
  for vx,vy,vz in OV:
   j=.8+.4*rnd();px,py,pz=vx*j,vy*j,vz*sz*j
   gV.append((x+r*(px*cr-py*sr),y+r*(px*sr+py*cr),z+r*pz))
  for f in OF:
   gF.append(tuple(c+i for i in f))
 for (key,col,_),(gV,gF) in zip(tones,G):
  use_material(mesh_object(o,key,gV,gF,["stone_light"],smooth=False),
               material_variant("stone_light",key,ramp=col,rough=.95))
 return o


def install(register):
 install_form(register,"pet_litter_box","open",open,[55, 42, 27],"ChatGPT-authored distinct topology for pet_litter_box/open; geometry is a visual reference, not a safety-certified product",role="equipment")
