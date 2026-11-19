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
 dip=min(6.4,h*.24)           # entry cut-out depth below the front rim
 def rim(x,y,off):
  t=min(1.0,max(0.0,(B*.25-y)/(B*1.15)))
  base=h-drop*(t*t*(3-2*t))
  g=0.0
  if y<0 and abs(y)>B*.6:
   ax=abs(x);x0,x1=w*.18,w*.27
   g=1.0 if ax<=x0 else (0.0 if ax>=x1 else .5+.5*math.cos(math.pi*(ax-x0)/(x1-x0)))
  return base-dip*g+off
 R=lambda off:(lambda x,y:rim(x,y,off))
 # r17 (review: separate rib band read as a skirt added at the base): the band object is gone. The
 # moulding is part of the one tub shell instead -- a rounded foot bead with a shallow release groove
 # above it, a drafted wall, and a stiffening step just under the rolled rim that follows the rim
 # line (and the entry dip) all the way round, as on an injection-moulded tray.
 rings=[(0,0,.3),(A-3.5,B-3.5,.3),(A-3.2,B-3.2,0.0),(A-2.6,B-2.6,.45),(A-2.3,B-2.3,1.25),
        (A-2.55,B-2.55,1.95),(A-2.45,B-2.45,2.6)]+[
        (A-2.45+1.1*f,B-2.45+1.1*f,(lambda f:(lambda x,y:2.6+f*(rim(x,y,-3.9)-2.6)))(f)) for f in (.5,.68,.86)]+[
        (A-1.35,B-1.35,R(-3.9)),(A-1.0,B-1.0,R(-3.45)),(A-.95,B-.95,R(-2.1)),
        (A-.9,B-.9,R(-1.6)),(A-.2,B-.2,R(-.95)),(A,B,R(-.45)),(A-.2,B-.2,R(0.0)),
        (A-1.2,B-1.2,R(-.05)),(A-1.9,B-1.9,R(-1.2)),(A-4.1,B-4.1,2.4),(A-4.9,B-4.9,1.6),(0,0,1.6)]
 # moulded finger-grip pockets in both short (+/-X) walls, tucked under the stiffening step
 pull={7:0.0,8:.26,9:.45}
 def grip(ri,x,y):
  dp=pull.get(ri,0.0)
  if not dp or abs(x)<A*.7:return x,y
  ay=abs(y);y0,y1=B*.28,B*.46
  g=1.0 if ay<=y0 else (0.0 if ay>=y1 else .5+.5*math.cos(math.pi*(ay-y0)/(y1-y0)))
  r=math.hypot(x,y);k=(r-dp*g)/r
  return x*k,y*k
 tub=_loft(o,"moulded_tray_tub",rings,b,bevel_mm=0,warp=grip)
 # matte injection-moulded finish: a fine orange-peel texture (form-local material variant)
 if b in ("lacquer_sage","lacquer_cream"):
  use_material(tub,material_variant(b,"litter_tub_r17_"+b,rough=.66,noise_scale=1500,noise_detail=4,
                                    bump_strength=.6,bump_distance=.00014))
 # Litter bed. r17 (review: flat pale plane, square pixel specks, no depth / mounding / scoop
 # texture): the bed sits ~6 cm under the sill, is a warm grey-beige clay with a visible 2-3 mm
 # granular mottle, mounds up in the middle, banks against the walls and carries two scoop furrows
 # with raised spoil ridges. Loose granules are small jittered icosahedra in close clay tones.
 zl=min(8.0,h*.3)
 rr=lambda A2,B2,a:math.hypot(*_ring_xy(A2,B2,a))
 seed=[12345]
 def rnd():
  seed[0]=(seed[0]*1103515245+12345)%2147483648
  return seed[0]/2147483648
 def hsh(i,j):
  n=(i*73856093^j*19349663^0x5bd1e995)&0xffffffff
  n=(n^(n>>13))*1274126177&0xffffffff
  return ((n^(n>>16))&0xffff)/65535.0
 NR=48;SL=256
 edge=[]
 for k in range(SL):
  a=2*math.pi*k/SL
  x1,y1=_ring_xy(A-1.9,B-1.9,a)
  zt=rim(x1,y1,-1.2)
  f=(zl-2.4)/(zt-2.4)
  edge.append((a,rr(A-4.1,B-4.1,a)+(rr(A-1.9,B-1.9,a)-rr(A-4.1,B-4.1,a))*f+.3))
 # scoop furrows: (x0,y0,x1,y1) in fractions of the half-extents
 furrows=[(-.55,.35,.05,-.15),(.15,.45,.6,-.05)]
 def seg_d(x,y,x0,y0,x1,y1):
  dx,dy=x1-x0,y1-y0;L2=dx*dx+dy*dy
  u=max(0.0,min(1.0,((x-x0)*dx+(y-y0)*dy)/L2))
  return math.hypot(x-x0-u*dx,y-y0-u*dy),u
 def base_surf(x,y,t):
  m=1.1*max(0.0,1-t*t)**1.5                              # central mound
  lump=.22*math.sin(.9*x+.5*y+.7)*math.cos(.7*y-.35*x)+.14*math.sin(1.9*x-1.4*y+1.0)*math.cos(1.6*x+1.1*y)
  bank=.8*max(0.0,(t-.82)/.18)**2                       # litter banks up against the wall
  sc=0.0
  for fx0,fy0,fx1,fy1 in furrows:
   dd,u=seg_d(x,y,fx0*A,fy0*B,fx1*A,fy1*B)
   end=math.sin(math.pi*u)**.6
   sc+=end*(-1.05*math.exp(-(dd/1.6)**2)+.45*math.exp(-((dd-2.5)/.9)**2))
  if y<-B*.55 and abs(x)<w*.24: m-=.3*(1-t)              # slight scrape-down at the entry
  return zl+m+lump+bank+sc*(1.0 if t<.9 else max(0.0,(1-t)/.1))
 def surf(x,y,t,i,k):
  amp=min(1.0,(2*math.pi*math.hypot(x,y)/SL)/.45)
  grain=amp*(.14*(hsh(i,k)-.5)+.08*(hsh(i+97,k*3+1)-.5))
  return base_surf(x,y,t)+(grain if t<.99 else 0.0)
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
 grit=material_variant("stone_light","litter_clay_bed_r17",ramp=("#544A3C","#9C8F7A"),rough=.97,
                       noise_scale=420,noise_detail=8,bump_strength=.9,bump_distance=.0018)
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
 # loose granules: jittered, slightly flattened icosahedra, half-embedded, close clay tones
 ph=(1+5**.5)/2
 IV=[(-1,ph,0),(1,ph,0),(-1,-ph,0),(1,-ph,0),(0,-1,ph),(0,1,ph),(0,-1,-ph),(0,1,-ph),(ph,0,-1),(ph,0,1),(-ph,0,-1),(-ph,0,1)]
 IV=[(x/math.hypot(x,y,z),y/math.hypot(x,y,z),z/math.hypot(x,y,z)) for x,y,z in IV]
 IF=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),
     (3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
 def outward(f):
  P=[IV[i] for i in f]
  ux,uy,uz=[P[1][j]-P[0][j] for j in range(3)];vx,vy,vz=[P[2][j]-P[0][j] for j in range(3)]
  n=(uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx);cx=sum(p[0] for p in P);cy=sum(p[1] for p in P);cz=sum(p[2] for p in P)
  return f if n[0]*cx+n[1]*cy+n[2]*cz>0 else (f[0],f[2],f[1])
 IF=[outward(f) for f in IF]
 tones=(("litter_granule_dark_r17",("#3E372F","#544B40"),.14),("litter_granule_mid_r17",("#6A6152","#807665"),.62),
        ("litter_granule_light_r17",("#9C917F","#B3A894"),1.0))
 G=[([],[]) for _ in tones]
 for _ in range(4400):
  t=.94*math.sqrt(rnd());k=int(rnd()*SL)%SL
  a,re=edge[k];x,y=re*t*math.cos(a),re*t*math.sin(a)
  r=.09+.15*rnd()**2
  z=base_surf(x,y,t)+r*.1
  u=rnd();gi=0 if u<tones[0][2] else (1 if u<tones[1][2] else 2)
  gV,gF=G[gi];c=len(gV)
  sx,sy,sz=1+.25*(rnd()-.5),1+.25*(rnd()-.5),.65+.2*rnd();rot=rnd()*2*math.pi;cr,sr=math.cos(rot),math.sin(rot)
  for vx,vy,vz in IV:
   j=.85+.3*rnd();px,py,pz=vx*sx*j,vy*sy*j,vz*sz*j
   gV.append((x+r*(px*cr-py*sr),y+r*(px*sr+py*cr),z+r*pz))
  for f in IF:
   gF.append(tuple(c+i for i in f))
 for (key,col,_),(gV,gF) in zip(tones,G):
  use_material(mesh_object(o,key,gV,gF,["stone_light"],smooth=False),
               material_variant("stone_light",key,ramp=col,rough=.95))
 return o


def install(register):
 install_form(register,"pet_litter_box","open",open,[55, 42, 27],"ChatGPT-authored distinct topology for pet_litter_box/open; geometry is a visual reference, not a safety-certified product",role="equipment")
