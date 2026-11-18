"""Three-piece cutlery set (fork, table knife, spoon): polished stainless forgings swept with an
elliptical section (tapered knife blade, four curved tapered fork tines, concave spoon bowl) and
matching riveted handle scales. All three handles have the same thickness and rest on z=0."""
import math
from interior_engine.catalog.modeling import root,cylinder
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items.tableware import knife,fork,_ellip_strip,_stations,_lerp
from interior_engine.catalog.items._night14_contract import install_form

HT=.46   # half thickness of every handle scale (cm)

def _scale(V,F,FM,L):
 """Rounded handle scale from y=-0.6 to y=L, centred on z=HT, wider at the butt."""
 n=20;st=[]
 for i in range(n+1):
  u=i/n;e=min(1.0,u/.1,(1-u)/.07)
  k=math.sqrt(max(.06,1-(1-e)**2))
  st.append((0,-.6+u*(L+.6),HT,(.95+(.72-.95)*u)*k,HT*k))
 _ellip_strip(V,F,FM,0,st,14)

def _spoon(V,F,FM,L=20.0):
 """Spoon: tableware-style handle and neck, plus a real concave bowl with a 1.2 mm wall."""
 def spec(u):
  if u<.62:return (0,0,.48+.3*(1-u/.62)**2,.22)
  return (0,.6*(u-.62)/.08,_lerp(.42,.3,(u-.62)/.08),.15)
 _ellip_strip(V,F,FM,0,_stations(L*.7,lambda u:spec(u*.7),36))
 half=L*.165;hw=2.1;depth=.85;t=.12;zr=.75;yc=L*.7+half-.25
 nr,ns=7,28
 def pt(rho,k,dz):
  a=2*math.pi*k/ns
  return (rho*hw*(1-.12*math.sin(a))*math.cos(a),yc+rho*half*math.sin(a),zr-depth*(1-rho*rho)+dz)
 top_c=len(V);V.append(pt(0,0,0));bot_c=len(V);V.append(pt(0,0,-t))
 tops=[];bots=[]
 for i in range(1,nr+1):
  tr=[];br=[]
  for k in range(ns):
   tr.append(len(V));V.append(pt(i/nr,k,0))
   br.append(len(V));V.append(pt(i/nr,k,-t))
  tops.append(tr);bots.append(br)
 for k in range(ns):
  j=(k+1)%ns
  F.append((top_c,tops[0][k],tops[0][j]));FM.append(0)
  F.append((bot_c,bots[0][j],bots[0][k]));FM.append(0)
  for a,b in zip(tops,tops[1:]):
   F.append((a[k],b[k],b[j],a[j]));FM.append(0)
  for a,b in zip(bots,bots[1:]):
   F.append((a[j],b[j],b[k],a[k]));FM.append(0)
  F.append((tops[-1][k],bots[-1][k],bots[-1][j],tops[-1][j]));FM.append(0)

def _orient(V,F):
 """Return F with every closed shell wound outward. The shared swept strip closes its start end
 with an inward-wound fan; that is fixed here, locally, so the shared tableware forgings stay
 untouched. Winding is made consistent across shared edges, then each shell is flipped if its
 signed volume is negative."""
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
     if (a,b) in zip(h,h[1:]+h[:1]):F[g]=h[::-1]   # same direction on a shared edge: neighbour is flipped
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
 for j,(name,gen,L,ht,x) in enumerate((("fork",fork,Lf,.22,-w*.36),("knife",knife,Lk,.32,0.0),("spoon",_spoon,Lf,.22,w*.36))):
  V,F,FM=[],[],[];gen(V,F,FM,L)
  dz=HT-ht   # the forging runs through the middle of its handle scale
  mesh_object(o,name,[(vx+x,vy+y0,vz+dz) for vx,vy,vz in V],_orient(V,F),["stainless"],FM)
  Ls=L*.42
  V,F,FM=[],[],[];_scale(V,F,FM,Ls)
  mesh_object(o,"handle_%d"%j,[(vx+x,vy+y0,vz) for vx,vy,vz in V],_orient(V,F),[b],FM)
  for k,f in enumerate((.22,.62)):
   cylinder(o,"handle_rivet_%d_%d"%(j,k),.2,.16,(x,y0+f*Ls,2*HT-.05),t,16,.3)
 return o

def install(register):
 install_form(register,"cutlery_set","fork_knife_spoon",fork_knife_spoon,[24, 26, 3],"ChatGPT-authored distinct topology for cutlery_set/fork_knife_spoon; geometry is a visual reference, not a safety-certified product",role="equipment")
