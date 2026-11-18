"""Three-piece cutlery set (fork, table knife, spoon) with riveted handle scales.

Round-10 repair: every steel piece is one stamped/forged blank of real flat section (a grid slab
whose outline, thickness and lift vary along its length), so the fork head runs smoothly into
four flat tapered tines with slots cut between them, the table knife has a 1.9 cm blade with a
straight spine and a rounded tip, and the spoon has a 6.8 x 4.3 cm bowl about 1 cm deep. The
handles are long (about half of each piece), meet the steel at a polished ferrule, and the short
flat necks are 0.6-0.8 cm wide. All three handles rest on z=0."""
import math
from interior_engine.catalog.modeling import root,cylinder
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items.tableware import _ellip_strip
from interior_engine.catalog.items._night14_contract import install_form

HT=.42   # half thickness of every handle scale (cm)

def _ease(u):
 u=min(1.0,max(0.0,u));return u*u*(3-2*u)

def _rows(*segs):
 """Node y values from (y_start, y_end, step) segments, without duplicates."""
 ys=[]
 for a,b,st in segs:
  n=max(1,int(math.ceil((b-a)/st-1e-9)))
  for k in range(n+1):
   y=a+(b-a)*k/n
   if not ys or y>ys[-1]+1e-6:ys.append(y)
 return ys

def _slab(ys,C,X,ZB,TH,filled):
 """Closed solid built on a node grid: rows i (y=ys[i]) x columns j (0..C). X(i,j) gives the node
 x, ZB(i,j) its bottom z and TH(i,j) its thickness; cell (i,j) between rows i,i+1 and columns
 j,j+1 exists when filled(i,j). Returns (verts, faces) wound outward."""
 V=[];T={};B={}
 def node(i,j):
  if (i,j) not in T:
   x=X(i,j);zb=ZB(i,j)
   B[(i,j)]=len(V);V.append((x,ys[i],zb))
   T[(i,j)]=len(V);V.append((x,ys[i],zb+TH(i,j)))
  return T[(i,j)],B[(i,j)]
 R=len(ys)-1;F=[]
 def has(i,j):return 0<=i<R and 0<=j<C and filled(i,j)
 for i in range(R):
  for j in range(C):
   if not filled(i,j):continue
   t00,b00=node(i,j);t01,b01=node(i,j+1);t11,b11=node(i+1,j+1);t10,b10=node(i+1,j)
   F.append((t00,t01,t11,t10));F.append((b10,b11,b01,b00))
   if not has(i,j-1):F.append((t00,t10,b10,b00))
   if not has(i,j+1):F.append((t11,t01,b01,b11))
   if not has(i-1,j):F.append((t01,t00,b00,b01))
   if not has(i+1,j):F.append((t10,t11,b11,b10))
 return V,F

def _fork(L,Lh):
 yr=L*.75                                        # tine root
 tw0,sw0=.42,.30                                 # tine / slot width at the root
 def hw(y):
  if y<Lh+.6:return .30 if y<Lh else .34
  if y<L*.6:return .34-.04*(y-Lh-.6)/(L*.6-Lh-.6)
  if y<yr:return .30+(1.25-.30)*_ease((y-L*.6)/(yr-L*.6))
  return 1.25-.15*(y-yr)/(L-yr)
 def th(y):
  if y<L*.62:return .30
  if y<yr:return .30-.06*(y-L*.62)/(yr-L*.62)
  return .24-.08*(y-yr)/(L-yr)
 def zb(y):
  if y<Lh+.6:return HT-th(y)/2
  if y<L*.68:return (HT-th(y)/2)+(.05-(HT-th(y)/2))*_ease((y-Lh-.6)/(L*.68-Lh-.6))
  if y<yr:return .05
  s=(y-yr)/(L-yr);return .05+.55*s*s
 ys=_rows((1.0,Lh+.6,.6),(Lh+.6,yr,.25),(yr,L-.6,.3),(L-.6,L,.12))
 slots=(2,5,8)
 def tw(y):
  if y<=yr:return tw0
  s=(y-yr)/(L-yr);v=tw0+(.26-tw0)*s
  return v*(1-.45*_ease((s-.88)/.12))           # rounded, narrowing tine tips
 def X(i,j):
  y=ys[i];H=hw(y);t=tw(y);sw=(2*H-4*t)/3
  if y<yr:t=2*H*tw0/(4*tw0+3*sw0);sw=2*H*sw0/(4*tw0+3*sw0)
  x=-H;k=0
  for c in range(j):
   x+=sw if c in slots else t/2
  return x
 def filled(i,j):
  return not (j in slots and (ys[i]+ys[i+1])/2>yr)
 return _slab(ys,11,X,lambda i,j:zb(ys[i]),lambda i,j:th(ys[i]),filled)

def _knife(L,Lh):
 yb0=Lh+1.4;W=1.9;Rt=2.6
 def side(y):
  if y<Lh:return -.30,.30
  if y<Lh+.6:return -.34,.34
  if y<yb0:return -.32,.32
  u=_ease((y-yb0)/.9)
  xr=.32+(.45-.32)*u;xl=-.32+(.45-W+.32)*u
  e=L-y
  if e<Rt:
   f=math.sqrt(max(0.0,1-(1-e/Rt)**2))
   xr=.45-(1-f)*.6;xl=xr-W*f
  return xl,xr
 def th(y):
  if y<yb0:return .30
  return .24-.10*(y-yb0)/(L-yb0)
 def zb(y):
  if y<Lh+.6:return HT-th(y)/2
  return (HT-th(y)/2)+(.04-(HT-th(y)/2))*_ease((y-Lh-.6)/(yb0+.6-Lh-.6))
 ys=_rows((1.0,Lh+.6,.6),(Lh+.6,L-Rt,.3),(L-Rt,L-.4,.15),(L-.4,L-.03,.06))
 C=8
 def X(i,j):
  xl,xr=side(ys[i]);return xl+(xr-xl)*j/C
 def TH(i,j):
  y=ys[i];t=th(y)
  if y<yb0:return t
  return max(.07,t*(.4+.6*j/C))                    # thin cutting edge, full-thickness spine
 def ZB(i,j):
  return zb(ys[i])+(th(ys[i])-TH(i,j))/2
 return _slab(ys,C,X,ZB,TH,lambda i,j:True)

def _spoon(L,Lh):
 a=3.4;wb=2.15;D=.95;yc=L-a;zr=D+.02
 def neck(y):
  if y<Lh:return .30
  if y<Lh+.6:return .34
  return .34-.06*min(1.0,(y-Lh-.6)/(yc-a-Lh))
 def bowl(y):
  v=(y-yc)/a
  if abs(v)>=1:return 0.0
  return wb*math.sqrt(1-v*v)*(1+.12*v)
 def hw(y):return max(neck(y),bowl(y))
 def th(y):
  if y<yc-a:return .28
  return .28-.12*_ease((y-yc+a)/1.2)
 def zc(y):                                       # bottom of the steel along the centre line
  if y<Lh+.6:return HT-th(y)/2
  return (HT-th(y)/2)+(zr-(HT-th(y)/2))*_ease((y-Lh-.6)/(yc-a+.4-Lh-.6))
 ys=_rows((1.0,Lh+.6,.6),(Lh+.6,yc-a,.3),(yc-a,L-.5,.2),(L-.5,L-.04,.08))
 C=12
 def X(i,j):
  H=hw(ys[i]);return -H+2*H*j/C
 def ZB(i,j):
  y=ys[i];x=X(i,j);v=(y-yc)/a
  r2=(x/wb)**2+v*v
  return zc(y)-(D*(1-r2) if r2<1 else 0.0)
 return _slab(ys,C,X,ZB,lambda i,j:th(ys[i]),lambda i,j:True)

def _handle(V,F,FM,Lh):
 """Rounded riveted handle scale from y=0 to Lh, centred on z=HT, wider at the butt."""
 n=24;st=[]
 for i in range(n+1):
  u=i/n;e=min(1.0,u/.08,(1-u)/.06)
  k=math.sqrt(max(.06,1-(1-e)**2))
  st.append((0,u*Lh,HT,(.82+(.64-.82)*u)*k,HT*k))
 _ellip_strip(V,F,FM,0,st,16)

def _ferrule(V,F,FM,Lh):
 st=[(0,Lh-.5,HT,.55,.30),(0,Lh,HT,.56,.31),(0,Lh+.35,HT,.53,.28),(0,Lh+.6,HT,.48,.24)]
 _ellip_strip(V,F,FM,0,st,16)

def _orient(V,F):
 """Return F with every closed shell wound outward (the shared swept strip closes its start end
 with an inward-wound fan). Winding is made consistent across shared edges, then each shell is
 flipped if its signed volume is negative."""
 F=[tuple(f) for f in F];edge={}
 for i,f in enumerate(F):
  for a,b in zip(f,f[1:]+f[:1]):edge.setdefault((min(a,b),max(a,b)),[]).append(i)
 seen=[False]*len(F)
 for s in range(len(F)):
  if seen[s]:continue
  seen[s]=True;comp=[s];todo=[s]
  while todo:
   i=todo.pop();f=F[i]
   for a,b in zip(f,f[1:]+f[:1]):
    for g in edge[(min(a,b),max(a,b))]:
     if seen[g]:continue
     h=F[g]
     if (a,b) in zip(h,h[1:]+h[:1]):F[g]=h[::-1]
     seen[g]=True;comp.append(g);todo.append(g)
  vol=0.0
  for i in comp:
   f=F[i];p0=V[f[0]]
   for q in range(1,len(f)-1):
    p1,p2=V[f[q]],V[f[q+1]]
    vol+=p0[0]*(p1[1]*p2[2]-p1[2]*p2[1])+p0[1]*(p1[2]*p2[0]-p1[0]*p2[2])+p0[2]*(p1[0]*p2[1]-p1[1]*p2[0])
  if vol<0:
   for i in comp:F[i]=F[i][::-1]
 return F

def fork_knife_spoon(p):
 o=root("cutlery_set_fork_knife_spoon")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 Lk,Lf=d*.885,d*.77
 y0=-Lk/2-.1
 for j,(name,gen,L,x) in enumerate((("fork",_fork,Lf,-w*.36),("knife",_knife,Lk,0.0),("spoon",_spoon,Lf,w*.36))):
  Lh=L*(.45 if name=="knife" else .48)
  V,F=gen(L,Lh)
  mesh_object(o,name,[(vx+x,vy+y0,vz) for vx,vy,vz in V],_orient(V,F),["stainless"],None,True,.4)
  V,F,FM=[],[],[];_ferrule(V,F,FM,Lh)
  mesh_object(o,"ferrule_%d"%j,[(vx+x,vy+y0,vz) for vx,vy,vz in V],_orient(V,F),["stainless"],FM)
  V,F,FM=[],[],[];_handle(V,F,FM,Lh)
  mesh_object(o,"handle_%d"%j,[(vx+x,vy+y0,vz) for vx,vy,vz in V],_orient(V,F),[b],FM)
  for k,f in enumerate((.25,.65)):
   cylinder(o,"handle_rivet_%d_%d"%(j,k),.2,.16,(x,y0+f*Lh,2*HT-.05),t,16,.3)
 return o

def install(register):
 install_form(register,"cutlery_set","fork_knife_spoon",fork_knife_spoon,[24, 26, 3],"ChatGPT-authored distinct topology for cutlery_set/fork_knife_spoon; geometry is a visual reference, not a safety-certified product",role="equipment")
