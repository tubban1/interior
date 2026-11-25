"""Freestanding suspended hammock chair with tripod support, hanging ropes and cloth sling."""
import bisect
import math
import bpy
from interior_engine.catalog.modeling import root,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import mesh_object
def _catmull(pts,n):
 """Uniform Catmull-Rom through (y,z) control points, n samples per segment (endpoints kept)."""
 P=[pts[0]]+list(pts)+[pts[-1]];out=[]
 for k in range(1,len(P)-2):
  p0,p1,p2,p3=P[k-1],P[k],P[k+1],P[k+2]
  for s in range(n):
   t=s/n;t2=t*t;t3=t2*t
   out.append(tuple(.5*(2*p1[c]+(-p0[c]+p2[c])*t+(2*p0[c]-5*p1[c]+4*p2[c]-p3[c])*t2+(-p0[c]+3*p1[c]-3*p2[c]+p3[c])*t3) for c in (0,1)))
 out.append(tuple(pts[-1]));return out
def _norm(v):
 L=math.sqrt(sum(c*c for c in v)) or 1.0;return tuple(c/L for c in v)
def _sub(a,b):return tuple(x-y for x,y in zip(a,b))
def _cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def pillow_mesh(center,xhat,lhat,nhat,a,b,c,bend=0.0,bendl=0.0,crown=.14,nphi=18,nth=44,e2=.35):
 """Soft cushion: superellipsoid (rounded seams) with a crowned top and a bend that follows the
 sling's U. a: half width (xhat), b: half length (lhat), c: half thickness (nhat)."""
 sp=lambda x,e:math.copysign(abs(x)**e,x)
 e1=.55;V=[];F=[]
 def put(X,Lc,T):
  T=T*(1+crown*max(0.0,1-(X/a)**2)*max(0.0,1-(Lc/b)**2))+bend*(X/a)**2+bendl*(Lc/b)**2
  V.append(tuple(center[k]+xhat[k]*X+lhat[k]*Lc+nhat[k]*T for k in range(3)));return len(V)-1
 bot=put(0,0,-c);rings=[]
 for r in range(1,nphi):
  ph=-math.pi/2+math.pi*r/nphi;ring=[]
  for k in range(nth):
   th=math.tau*k/nth
   ring.append(put(a*sp(math.cos(ph),e1)*sp(math.cos(th),e2),b*sp(math.cos(ph),e1)*sp(math.sin(th),e2),c*sp(math.sin(ph),e1)))
  rings.append(ring)
 tp=put(0,0,c)
 for k in range(nth):
  k2=(k+1)%nth
  F.append((bot,rings[0][k2],rings[0][k]))
  F.append((tp,rings[-1][k],rings[-1][k2]))
 for r in range(len(rings)-1):
  for k in range(nth):
   k2=(k+1)%nth;F.append((rings[r][k],rings[r][k2],rings[r+1][k2],rings[r+1][k]))
 return V,F
def signed_volume(V,F):
 s=0.0
 for f in F:
  a=V[f[0]]
  for q in range(1,len(f)-1):
   b=V[f[q]];c=V[f[q+1]];s+=a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
 return s/6
def _oriented(V,F):
 return F if signed_volume(V,F)>0 else [tuple(reversed(f)) for f in F]
# 2026-11-20 repair r27 (review f16: bridle/spreader ends clipped the tripod legs because a 95 cm
# flat sling was nearly as wide as the leg spread; thin plain sheet; no bracing; plain apex).
# Rebuilt as a real hanging cocoon/pod chair: a padded canvas pod (1.5 cm shell) that is widest at
# the seat (radius = width/2) and tapers to a small walnut spreader ring under the apex, so its
# outline always stays inside the legs (every row is clamped to the leg radius at that height
# minus the tube and a swing margin). Four ropes converge on one swivel under the apex hook.
# Symmetric tripod (feet on a circle round the apex), side stretchers, bolted apex sockets.
POD_T=1.5
POD_CTRL=[(4,34.2),(14,35),(28,38.5),(39,44),(45.5,51),(47.5,58),(46,68),(42,77),(36,90),(29,104),(22,118),(16,129.5),(12,137)]
def _smooth(x):
 x=min(1.0,max(0.0,x));return x*x*(3-2*x)
def pod_rows(w,zt,R,apex_z,foot_z):
 """Side profile rows (r,z) of the pod's outer surface, scaled to width/height and clamped so
 the pod clears every leg (leg axis radius at height z minus 2.8 cm tube minus 6 cm)."""
 k=w/95.0;sc=(zt-34.0)/103.0;rows=[]
 for r,z in _catmull(POD_CTRL,7):
  s=min(1.0,max(0.0,(z-58.0)/79.0));zz=34.0+(z-34.0)*sc;rr=r*(k+(1-k)*s)
  # r29: smooth minimum (never above the hard clamp): a hard min() put a sharp corner in the
  # profile at wide seats on short/narrow stands, and the 1.5 cm inner wall folded through it
  L=R*(apex_z-zz)/(apex_z-foot_z)-8.8;rows.append(((rr+L-math.sqrt((rr-L)**2+16.0))/2,zz))
 return rows
# r28 (review f30: stepped/angular opening from min() of three gap laws + 1.7 cm rows): the gap
# is ONE C1-smooth law: a quarter ellipse (round bottom, vertical tangent at the lip) up to the
# widest point, then a cosine ease (zero slope at the join) narrowing to the slit under the ring
# (r29: evaluated inside pod_mesh, which builds the opening boundary from grid lines).
GAP_MAX=1.15;GAP_TOP=.42
def _chaikin(pts,it=2):
 """Corner-cutting smoothing of an open polyline (endpoints kept): seams and trims follow the
 shell as soft curves instead of row-to-row polylines."""
 pts=[tuple(p) for p in pts]
 for _ in range(it):
  q=[pts[0]]
  for a,b in zip(pts,pts[1:]):
   q.append(tuple(.75*a[k]+.25*b[k] for k in range(3)));q.append(tuple(.25*a[k]+.75*b[k] for k in range(3)))
  q.append(pts[-1]);pts=q
 return pts
# Form-local heavy cotton canvas (r28, review f30: stock sofa_fabric read as smooth vinyl on the
# large pod shell). Plain weave at a real 3.1 mm pitch with over/under thread crowns, dark
# interstices, lengthwise weft/warp slubs (2-6 cm streaks), fibre fuzz and +-7 % mottling; strong
# 0.8 mm weave bump; matte (roughness .92, low specular, soft cotton sheen). Object-space XY
# coordinates so the export bake plane gets one physical tile (0.20 m: the first noise node is
# 1500/m) that wraps seamlessly (pitch divides the half tile exactly).
CANVAS={"sofa_fabric":("#5D6B54","#9AA78B"),"linen_oat":("#A39077","#D6C7AB"),"fabric_clay":("#8E523B","#C4886A")}
def _nd(nt,typ,**kw):
 n=nt.nodes.new(typ)
 for k,v in kw.items():setattr(n,k,v)
 return n
def _op(nt,op,a,b=None):
 m=_nd(nt,"ShaderNodeMath",operation=op)
 for i,x in enumerate((a,b)):
  if x is None:continue
  if isinstance(x,(int,float)):m.inputs[i].default_value=x
  else:nt.links.new(x,m.inputs[i])
 return m.outputs[0]
def _rng(nt,val,a,b,c,d):
 m=_nd(nt,"ShaderNodeMapRange");m.clamp=True
 m.inputs["From Min"].default_value=a;m.inputs["From Max"].default_value=b
 m.inputs["To Min"].default_value=c;m.inputs["To Max"].default_value=d
 nt.links.new(val,m.inputs["Value"]);return m.outputs["Result"]
def _noise(nt,vec,scale,detail=2.0):
 n=_nd(nt,"ShaderNodeTexNoise");n.inputs["Scale"].default_value=scale;n.inputs["Detail"].default_value=detail
 nt.links.new(vec,n.inputs["Vector"]);return n.outputs["Fac"]
def canvas_material(fabric):
 """Returns the material name (usable with create()) of the pod canvas for this fabric colour."""
 from interior_engine.materials.pbr import rgba
 key="hammock_canvas_"+fabric;name="Interior/"+key
 if bpy.data.materials.get(name) is not None:return key
 dark,light=CANVAS[fabric]
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
 out=_nd(nt,"ShaderNodeOutputMaterial");p=_nd(nt,"ShaderNodeBsdfPrincipled")
 nt.links.new(p.outputs["BSDF"],out.inputs["Surface"])
 vec=_nd(nt,"ShaderNodeTexCoord").outputs["Object"]
 fib=_noise(nt,vec,1500.0,2.0)                      # first noise node: sets the 0.20 m bake tile
 sep=_nd(nt,"ShaderNodeSeparateXYZ");nt.links.new(vec,sep.inputs[0])
 u=_op(nt,"MULTIPLY",sep.outputs["X"],320.0);v=_op(nt,"MULTIPLY",sep.outputs["Y"],320.0)
 pw=_op(nt,"SINE",_op(nt,"MULTIPLY",_op(nt,"FRACT",u),math.pi))   # warp thread crown across u
 pf=_op(nt,"SINE",_op(nt,"MULTIPLY",_op(nt,"FRACT",v),math.pi))   # weft thread crown across v
 par=_op(nt,"MULTIPLY",_op(nt,"FRACT",_op(nt,"MULTIPLY",_op(nt,"ADD",_op(nt,"FLOOR",u),_op(nt,"FLOOR",v)),.5)),2.0)
 h=_op(nt,"ADD",pf,_op(nt,"MULTIPLY",par,_op(nt,"SUBTRACT",pw,pf)))  # over/under plain weave
 h=_op(nt,"POWER",_op(nt,"MAXIMUM",h,0.0),.7)
 def stretched(sx,sy):
  vm=_nd(nt,"ShaderNodeVectorMath",operation="MULTIPLY");nt.links.new(vec,vm.inputs[0])
  vm.inputs[1].default_value=(sx,sy,1.0);return _noise(nt,vm.outputs["Vector"],1.0,2.0)
 slub_w=stretched(25.0,260.0);slub_v=stretched(260.0,25.0)
 slub=_op(nt,"ADD",_op(nt,"MULTIPLY",slub_w,_op(nt,"SUBTRACT",1.0,par)),_op(nt,"MULTIPLY",slub_v,par))
 tone=_op(nt,"ADD",_op(nt,"MULTIPLY",h,.55),_op(nt,"MULTIPLY",_rng(nt,slub,.3,.7,0.0,1.0),.33))
 tone=_op(nt,"ADD",tone,_op(nt,"MULTIPLY",_rng(nt,fib,.35,.65,-.08,.08),1.0))
 mix=_nd(nt,"ShaderNodeMixRGB",blend_type="MIX");nt.links.new(_rng(nt,tone,.1,.95,0.0,1.0),mix.inputs["Fac"])
 mix.inputs["Color1"].default_value=rgba(dark);mix.inputs["Color2"].default_value=rgba(light)
 mot=_nd(nt,"ShaderNodeMixRGB",blend_type="MULTIPLY");mot.inputs["Fac"].default_value=1.0
 nt.links.new(mix.outputs["Color"],mot.inputs["Color1"])
 mv=_rng(nt,_noise(nt,vec,14.0,3.0),.3,.7,.93,1.07)
 cm=_nd(nt,"ShaderNodeCombineXYZ")
 for k in ("X","Y","Z"):nt.links.new(mv,cm.inputs[k])
 nt.links.new(cm.outputs["Vector"],mot.inputs["Color2"])
 nt.links.new(mot.outputs["Color"],p.inputs["Base Color"])
 hb=_op(nt,"ADD",_op(nt,"MULTIPLY",h,.8),_op(nt,"MULTIPLY",slub,.25))
 bump=_nd(nt,"ShaderNodeBump");bump.inputs["Strength"].default_value=.75;bump.inputs["Distance"].default_value=.0008
 nt.links.new(hb,bump.inputs["Height"]);nt.links.new(bump.outputs["Normal"],p.inputs["Normal"])
 p.inputs["Roughness"].default_value=.92;p.inputs["Metallic"].default_value=0.0
 p.inputs["Specular IOR Level"].default_value=.22
 p.inputs["Sheen Weight"].default_value=.22;p.inputs["Sheen Roughness"].default_value=.6
 p.inputs["Sheen Tint"].default_value=rgba(light)
 m.diffuse_color=rgba(light);m.roughness=.92
 return key
# r29 (f31 machine gate: 9 opposed-normal faces at the opening's round bottom). Root cause: the
# old shell shifted every row's front columns sideways by the opening half-angle, so where the
# oval's bottom is horizontal one row step moved the edge column ~16 cm sideways over 1.7 cm of
# height (folded slivers that a flat-shading face search tried to hide). The shell is now a
# structured grid WITH A HOLE whose boundary is made of grid lines: the lower part of the oval
# (bottom centre up to the 45-degree point) is row kb itself, bent along the oval, and the
# steeper sides are one fixed column per side (index i0 / NU-1-i0) that runs up the oval to the
# ring. Rows meet the side edge and columns meet the bottom edge at >= 45 degrees, so every
# boundary cell is a well-shaped quad; the grid map (u,row) -> (angle,height) is monotone in both
# directions, so no cell can fold. All faces are smooth-shaded.
def _pod_disp(be,z,zt,sc):
 """Canvas surface relief (cm along the profile normal) at angle be and height z."""
 d=.8*_smooth((z-(zt-30))/30)*(1-.6*_smooth((z-(zt-5))/5))*math.sin(20*be)  # gathers under the ring
 d+=.45*math.sin(5*be+1.1)*math.exp(-((z-(34+46*sc))/(22*sc))**2)  # soft drape folds
 # r28: tension creases radiating down from the ring and fading into the belly, plus shallow sag
 # ripples on the flanks at seat height (integer harmonics of be, so the front weld is continuous)
 zf=(z-34.0)/max(zt-34.0,1e-6)
 d+=.5*_smooth((zf-.3)/.4)*(1-_smooth((zf-.88)/.1))*math.sin(9*be+2.4*zf)
 d+=.3*math.sin(2*be)*math.sin(math.tau*(z-34.0)/(10*sc))*math.exp(-((z-(34+28*sc))/(13*sc))**2)
 return d
class PodSurface:
 """Profile rows as a continuous surface: v is a fractional row index."""
 def __init__(self,rows,nrm,zt,sc):
  self.rows=rows;self.nrm=nrm;self.zt=zt;self.sc=sc;self.M=len(rows);self.zs=[z for r,z in rows]
 def prof(self,v):
  M=self.M;v=min(M-1.0,max(0.0,v));j=min(M-2,int(v));t=v-j
  (r0,z0),(r1,z1)=self.rows[j],self.rows[j+1];(a0,b0),(a1,b1)=self.nrm[j],self.nrm[j+1]
  nr=a0+(a1-a0)*t;nz=b0+(b1-b0)*t;L=math.hypot(nr,nz) or 1.0
  return r0+(r1-r0)*t,z0+(z1-z0)*t,nr/L,nz/L
 def v_of_z(self,z):
  zs=self.zs
  if z<=zs[0]:return 0.0
  if z>=zs[-1]:return self.M-1.0
  q=bisect.bisect_left(zs,z);return q-1+(z-zs[q-1])/((zs[q]-zs[q-1]) or 1.0)
 def point(self,be,v,off=0.0):
  r,z,nr,nz=self.prof(v);o=_pod_disp(be,z,self.zt,self.sc)+off
  return ((r+o*nr)*math.sin(be),(r+o*nr)*math.cos(be),z+o*nz)
def _arc_pick(pts,n):
 """n+1 points evenly spaced by arc length along the dense polyline pts of (x,z,payload)."""
 cum=[0.0]
 for a,b in zip(pts,pts[1:]):cum.append(cum[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
 out=[];q=0
 for k in range(n+1):
  s=cum[-1]*k/n
  while q<len(pts)-2 and cum[q+1]<s:q+=1
  t=(s-cum[q])/((cum[q+1]-cum[q]) or 1.0);a,b=pts[q],pts[q+1]
  out.append(tuple(a[c]+(b[c]-a[c])*t for c in range(len(a))))
 return out,cum[-1]
def pod_mesh(w,zt,R,apex_z,foot_z,NU=113):
 """Closed thick shell of the pod with a round-bottomed front entry opening. Columns u in
 [-1,1] run round from the front centre (u=-1, beta=-pi) past the back (u=0, +y) to the front
 centre (u=1), welded there on the rows below the opening. Returns V,F, outer/inner index grids
 (None where the opening is), per-row normals, the opening edge (hem) path as (row,col) pairs,
 the half-angle of the opening at the ring, the profile rows and the surface evaluator."""
 rows=pod_rows(w,zt,R,apex_z,foot_z);sc=(zt-34.0)/103.0;T=POD_T;M=len(rows)
 nrm=[]
 for j in range(M):
  a=rows[max(j-1,0)];b=rows[min(j+1,M-1)];dr=b[0]-a[0];dz=b[1]-a[1];L=math.hypot(dr,dz) or 1
  nrm.append((dz/L,-dr/L))
 S=PodSurface(rows,nrm,zt,sc);H=(NU-1)//2
 # opening outline: quarter ellipse (round bottom) from the bottom centre to its widest point,
 # then a cosine ease narrowing to a short slit under the ring (same law as r28)
 zb0=34.0+15.0*sc;kb=min(range(2,M-8),key=lambda j:abs(rows[j][1]-zb0));zb=rows[kb][1]
 zm=zb+.40*(zt-zb)
 def edge_pt(g,z):
  v=S.v_of_z(z);return (g*S.prof(v)[0],z,g,v)
 low=[edge_pt(GAP_MAX*math.sin(math.pi/2*k/240),zb+(zm-zb)*(1-math.cos(math.pi/2*k/240))) for k in range(241)]
 up=[edge_pt(GAP_TOP+(GAP_MAX-GAP_TOP)*(.5+.5*math.cos(math.pi*k/240)),zm+(zt-zm)*k/240) for k in range(1,241)]
 # corner: where the lower outline reaches 45 degrees (physical lateral arc vs height)
 kc=next((k for k in range(1,241) if (low[k][1]-low[k-1][1])>=(low[k][0]-low[k-1][0])),120)
 kc=min(max(kc,40),200)
 nb=max(10,min(26,round(low[kc][2]/math.pi*H)))  # bottom cells per side: no shear at row kb
 i0=nb;u0=1-nb/H
 bottom,_=_arc_pick(low[:kc+1],nb)             # k=0 bottom centre .. k=nb corner
 side,_=_arc_pick(low[kc:]+up,M-1-kb)          # k=0 corner .. top row
 vc=bottom[-1][3]
 K=min(14,kb-1)
 Bw=lambda j:_smooth(1-(kb-j)/K) if j<kb else 1.0
 Sb=lambda a:_smooth((a-.1)/(u0-.1))           # angular take-up of the opening (back stays put)
 Sv=lambda a:_smooth((a-.3)/(u0-.3))           # rows rise towards the side edge
 us=[-1+2*i/(NU-1) for i in range(NU)]
 def be_v(j,i):
  u=us[i];a=abs(u);sg=1.0 if u>=0 else -1.0
  if j>=kb:
   g,v=side[j-kb][2],side[j-kb][3]
   return sg*(a*math.pi+Sb(a)*((math.pi-g)-u0*math.pi)),j+Sv(a)*(v-j)
  if a<=u0+1e-9:
   gk=bottom[-1][2];vk=kb+Sv(a)*(vc-kb);bek=a*math.pi+Sb(a)*((math.pi-gk)-u0*math.pi)
  else:
   s=(a-u0)/(1-u0);p=bottom[max(0,min(nb,round(nb*(1-s))))];bek=math.pi-p[2];vk=p[3]
  B=Bw(j);return sg*(a*math.pi+B*(bek-a*math.pi)),j+B*(vk-kb)
 V=[];O=[[None]*NU for _ in range(M)];I=[[None]*NU for _ in range(M)];BE=[[None]*NU for _ in range(M)]
 for j in range(M):
  cols=range(NU) if j<=kb else range(i0,NU-i0)
  for i in cols:
   if j<=kb and i==NU-1:O[j][i]=O[j][0];I[j][i]=I[j][0];BE[j][i]=math.pi;continue
   be,v=be_v(j,i);BE[j][i]=be
   O[j][i]=len(V);V.append(S.point(be,v,0.0))
   I[j][i]=len(V);V.append(S.point(be,v,-T))
 FOut=[];F=[]
 for j in range(M-1):
  cols=range(NU-1) if j+1<=kb else range(i0,NU-1-i0)
  for i in cols:
   FOut.append((O[j][i],O[j+1][i],O[j+1][i+1],O[j][i+1]))
   F.append((I[j][i],I[j][i+1],I[j+1][i+1],I[j+1][i]))
 z0=rows[0][1];oc=len(V);V.append((0,0,z0-.1));ic=len(V);V.append((0,0,z0+T-.1))
 for i in range(NU-1):
  FOut.append((oc,O[0][i],O[0][i+1]));F.append((ic,I[0][i+1],I[0][i]))
 # 1.5 cm wall round every open boundary (opening edge and the top rim), wound opposite to the
 # outer face that owns the boundary edge so the shell stays consistently oriented
 inner_of={O[j][i]:I[j][i] for j in range(M) for i in range(NU) if O[j][i] is not None}
 de=set()
 for f in FOut:
  for t in range(len(f)):de.add((f[t],f[(t+1)%len(f)]))
 for a,b in de:
  if (b,a) not in de:F.append((b,a,inner_of[a],inner_of[b]))
 F=FOut+F
 # hem path: left side top -> corner -> bottom centre -> corner -> right side top
 path=[(j,i0) for j in range(M-1,kb-1,-1)]+[(kb,i) for i in range(i0-1,-1,-1)]
 path+=[(kb,i) for i in range(NU-2,NU-1-i0,-1)]+[(j,NU-1-i0) for j in range(kb,M)]
 return V,F,O,I,nrm,path,side[-1][2],rows,S,BE,kb
def _interp(xs,ys,x):
 """Piecewise-linear lookup: first q with x<=xs[q] (bisect when xs is sorted, same result)."""
 if x<=xs[0]:return ys[0]
 if _sorted(xs):
  q=bisect.bisect_left(xs,x)
  if q>=len(xs):return ys[-1]
 else:
  q=next((k for k in range(1,len(xs)) if x<=xs[k]),None)
  if q is None:return ys[-1]
 t=(x-xs[q-1])/((xs[q]-xs[q-1]) or 1);return ys[q-1]+(ys[q]-ys[q-1])*t
_SORTED={}
def _sorted(xs):
 k=id(xs)
 if k not in _SORTED or _SORTED[k][0] is not xs:_SORTED[k]=(xs,all(xs[i]<=xs[i+1] for i in range(len(xs)-1)))
 return _SORTED[k][1]
def pod_cushions(w,rows,nrm,zt):
 """Round seat cushion bedded in the bowl and a curved lumbar cushion against the back wall,
 each sunk 3 mm into the 1.5 cm padded shell (solved against the inner profile)."""
 T=POD_T;k=w/95.0;sc=(zt-34.0)/103.0
 inner=[(r-T*nr,z-T*nz) for (r,z),(nr,nz) in zip(rows,nrm)]
 zi=[p[1] for p in inner];ri=[p[0] for p in inner]
 jm=max(range(len(inner)),key=lambda j:inner[j][0])
 lo_r=[p[0] for p in inner[:jm+1]];lo_z=[p[1] for p in inner[:jm+1]]
 rin=lambda z:_interp(zi,ri,z);zin=lambda rho:_interp(lo_r,lo_z,rho)
 seat=dict(center=(0,-3.0,0),xhat=(1,0,0),lhat=(0,1,0),nhat=(0,0,1),a=31*k,b=31*k,c=5.0,bend=5.5*k,bendl=5.5*k,e2=1.0,nth=56)
 for _ in range(60):
  seat["center"]=(0,-3.0,0);sv,_=pillow_mesh(**seat);pen=max(zin(math.hypot(x,y))-z for x,y,z in sv)
  seat["center"]=(0,-3.0,pen-.3);sv,_=pillow_mesh(**seat)
  if max(math.hypot(x,y)-rin(z) for x,y,z in sv)<=.3:break
  seat["a"]-=.5;seat["b"]-=.5
 zc=34+38*sc;j=min(range(len(inner)),key=lambda q:abs(inner[q][1]-zc));r0,z0=inner[j]
 a=rows[max(j-2,0)];b=rows[min(j+2,len(rows)-1)];L=math.hypot(b[0]-a[0],b[1]-a[1]) or 1
 lh=(0,(b[0]-a[0])/L,(b[1]-a[1])/L);nh=(0,-nrm[j][0],-nrm[j][1])
 ca=24*k;cb=13.0;cc=4.6
 back=dict(xhat=(1,0,0),lhat=lh,nhat=nh,a=ca,b=cb,c=cc,bend=.9*ca*ca/(2*r0),bendl=1.0)
 off=cc+6.0
 for _ in range(200):
  back["center"]=(0,r0+nh[1]*off,z0+nh[2]*off);bv,_=pillow_mesh(**back)
  if max(math.hypot(x,y)-rin(z) for x,y,z in bv)>=.3:break
  off-=.1
 return seat,back
def _hex_nut(o,name,center,axis,r,depth,mat):
 """Hex nut / bolt head whose axis is the horizontal unit vector `axis`."""
 nut=cylinder(o,name,r,depth,center,mat,6,.3)
 nut.rotation_euler=(math.pi/2,0,math.atan2(axis[0],-axis[1]));return nut
def stand(p):
 o=root("hammock_chair_stand");w=p["width"];h=p["height"];m=p["frame"];fabric=p["fabric"];rope=p["rope"]
 # "span" is the outer ground footprint across: one tripod side (R*sqrt(3)) plus both grips.
 grip_r=6.0;grip_h=2.0;foot_z=5.5
 R=(p["span"]-2*grip_r)/math.sqrt(3)
 apex=(0.0,0.0,h-6.0);zbr=28.0
 feet=[];thread="linen_oat" if fabric!="linen_oat" else "sofa_fabric"
 # rear leg at +y, the two front legs flank the pod's entry opening (-y)
 for i,A in enumerate((math.pi/2,math.pi/2+math.tau/3,math.pi/2+2*math.tau/3)):
  x=R*math.cos(A);y=R*math.sin(A);foot=(x,y,foot_z)
  d=_norm(_sub(foot,apex));hd=_norm((x,y,0.0));perp=(-hd[1],hd[0],0.0)
  at=lambda s,d=d:tuple(apex[k]+d[k]*s for k in range(3))
  Lleg=math.dist(apex,foot)
  line(o,"angled_tripod_leg_%d"%i,[apex,foot],28,m)
  # welded socket on the hub: stainless mouth collar, through bolt with hex head and nut
  line(o,"apex_leg_socket_%d"%i,[at(4.0),at(20.0)],38,m)
  line(o,"apex_socket_collar_%d"%i,[at(18.6),at(20.6)],43,"stainless")
  c=at(12.0);line(o,"apex_socket_bolt_%d"%i,[tuple(c[k]-perp[k]*5.2 for k in range(3)),tuple(c[k]+perp[k]*5.2 for k in range(3))],7,"stainless")
  for sg in (-1,1):_hex_nut(o,"apex_socket_nut_%d_%s"%(i,"ab"[sg>0]),tuple(c[k]+sg*perp[k]*4.3 for k in range(3)),perp,1.35,1.0,"stainless")
  # two-piece leg: coupling sleeve with chamfered stainless edges and a locking pin
  sm=Lleg*.5;c=at(sm);line(o,"leg_coupler_%d"%i,[at(sm-4.5),at(sm+4.5)],34,m)
  for q,sv in (("a",sm-4.9),("b",sm+4.9)):line(o,"leg_coupler_ring_%d%s"%(i,q),[at(sv-.5),at(sv+.5)],32,"stainless")
  line(o,"leg_coupler_pin_%d"%i,[tuple(c[k]-perp[k]*4.4 for k in range(3)),tuple(c[k]+perp[k]*4.4 for k in range(3))],6,"stainless")
  _hex_nut(o,"leg_coupler_pin_head_%d"%i,tuple(c[k]+perp[k]*3.7 for k in range(3)),perp,.95,.8,"stainless")
  cylinder(o,"foot_boot_%d"%i,4.4,6.5,(x,y,grip_h+3.25),m,32,1.5)
  cylinder(o,"foot_boot_band_%d"%i,4.6,.9,(x,y,grip_h+5.6),"stainless",32,.2)
  cylinder(o,"floor_grip_%d"%i,grip_r,grip_h,(x,y,grip_h/2),"rubber_black",32,.5)
  t=(apex[2]-zbr)/(apex[2]-foot_z);bp=tuple(apex[k]+(foot[k]-apex[k])*t for k in range(3))
  feet.append((bp,at,math.dist(apex,bp),perp))
 # side stretchers: each front leg is braced to the rear leg by a tube at 28 cm (clamped
 # collars); the front stays open so the sitter can step into the pod
 bk,bat,bs,_=feet[0]
 line(o,"rear_brace_collar",[bat(bs-3.0),bat(bs+3.0)],36,m)
 for i in (1,2):
  fp,fat,fs,_=feet[i]
  line(o,"front_brace_collar_%d"%i,[fat(fs-3.0),fat(fs+3.0)],36,m)
  line(o,"side_stretcher_%d"%i,[fp,bk],15,m)
 # solid apex hub with stainless bands, domed cap with a raised boss, drop rod, eye, carabiner
 cylinder(o,"top_suspension_eye",7.5,13.5,(0,0,h-9.25),m,40,2.0)
 for q,z in (("upper",h-4.2),("lower",h-14.6)):cylinder(o,"apex_hub_band_"+q,7.9,1.1,(0,0,z),"stainless",48,.3)
 cylinder(o,"apex_cap",8.2,2.4,(0,0,h-1.9),m,40,8.0)
 cylinder(o,"apex_cap_boss",3.2,1.0,(0,0,h-.5),"stainless",6,.3)
 cylinder(o,"hub_base_plate",5.0,1.2,(0,0,h-16.4),m,40,.4)
 cylinder(o,"hook_drop_rod",1.1,10.0,(0,0,h-20.5),"stainless",20,.3)
 cylinder(o,"hook_rod_nut",2.2,2.0,(0,0,h-17.0),"stainless",6,.3)
 ez=h-27.3
 eye=[(2.4*math.sin(math.tau*k/24),0,ez+2.4*math.cos(math.tau*k/24)) for k in range(24)]
 line(o,"hook_eye",eye+[eye[0]],5.5,"stainless")
 ct=ez-2.4+1.5;cz=ct-4.6
 cara=[(0,2.3*math.sin(math.tau*k/28),cz+4.6*math.cos(math.tau*k/28)) for k in range(28)]
 line(o,"carabiner",cara+[cara[0]],5.5,"stainless")
 cylinder(o,"carabiner_lock_sleeve",.85,3.2,(0,2.3,cz),"stainless",16,.2)
 # single swivel: top eye on the carabiner, barrel, bottom eye; all ropes gather under it
 lz=cz-4.6
 loop=[(1.6*math.sin(math.tau*k/20),0,lz+1.6*math.cos(math.tau*k/20)) for k in range(20)]
 line(o,"swivel_top_eye",loop+[loop[0]],5,"stainless")
 cylinder(o,"swivel_barrel",1.3,4.4,(0,0,lz-3.6),"stainless",24,.4)
 cylinder(o,"swivel_barrel_band",1.45,.8,(0,0,lz-3.6),m,24,.2)
 ez2=lz-7.0
 loop=[(0,1.6*math.sin(math.tau*k/20),ez2+1.6*math.cos(math.tau*k/20)) for k in range(20)]
 line(o,"swivel_bottom_eye",loop+[loop[0]],5,"stainless")
 bz=lz-9.6
 cylinder(o,"rope_gather_lashing",1.8,3.5,(0,0,bz),rope,24,.5)
 for q,dz in (("a",1.2),("b",-1.2)):cylinder(o,"rope_lashing_turn_"+q,1.95,.5,(0,0,bz+dz),thread,24,.15)
 # padded canvas pod hung from a walnut spreader ring
 zt=h-64.0
 V,F,O,I,nrm,path,g1,rows,S,BE,kb=pod_mesh(w,zt,R,apex[2],foot_z);M=len(rows);NU=len(O[0])
 canvas=canvas_material(fabric)
 FO=_oriented(V,F);mesh_object(o,"cocoon_pod_shell",V,FO,[canvas])
 mid=lambda j,i:tuple((V[O[j][i]][k]+V[I[j][i]][k])/2 for k in range(3))
 # rolled hem round the entry opening (one continuous U from ring to lip to ring)
 line(o,"opening_rolled_hem",_chaikin([mid(j,i) for j,i in path]),13,canvas)
 def at_angle(j,b,e):
  """Point at angle b on row j, e cm off the shell (>0 outside, <0 inside), interpolated
  between columns, so trims follow fixed fabric lines instead of zig-zagging row to row."""
  cols=[i for i in range(NU) if O[j][i] is not None]
  q=max(0,min(len(cols)-2,bisect.bisect_left([BE[j][i] for i in cols],b)-1));i,i2=cols[q],cols[q+1]
  b0=BE[j][i];b1=BE[j][i2];t=min(1.0,max(0.0,(b-b0)/((b1-b0) or 1)))
  po=[V[O[j][i]][k]*(1-t)+V[O[j][i2]][k]*t for k in range(3)];pi_=[V[I[j][i]][k]*(1-t)+V[I[j][i2]][k]*t for k in range(3)]
  if e>=0:return tuple(po[k]+(po[k]-pi_[k])/POD_T*e for k in range(3))
  return tuple(pi_[k]+(pi_[k]-po[k])/POD_T*(-e) for k in range(3))
 # fine topstitch on the inside face, 2.8 cm in from the opening edge, measured square to the
 # smooth outline (lateral arc, height), from the bottom centre up each side to below the ring
 for nm,half in (("left",path[:len(path)//2+1][::-1]),("right",path[len(path)//2:])):
  E=[]
  for j,i in half[:-1]:
   be=BE[j][i];p=V[O[j][i]];r,z,_,_=S.prof(S.v_of_z(p[2]));E.append(((math.pi-abs(be))*r,p[2],1.0 if be>=0 else -1.0))
  pts=[]
  for k in range(len(E)):
   a=E[max(k-1,0)];b=E[min(k+1,len(E)-1)];tx=b[0]-a[0];tz=b[1]-a[1];L=math.hypot(tx,tz) or 1.0
   X=max(0.0,E[k][0]+2.8*tz/L);Z=E[k][1]-2.8*tx/L;v=S.v_of_z(Z);r=S.prof(v)[0]
   pts.append(S.point(E[k][2]*(math.pi-X/max(r,1.0)),v,-POD_T-.1))
  line(o,"opening_topstitch_"+nm,_chaikin(pts),2.5,thread)
 # bound top edge wrapped round the walnut spreader ring
 (r1,z1),(n1r,n1z)=rows[-1],nrm[-1];rb=r1-POD_T/2*n1r;zb1=z1-POD_T/2*n1z
 bind=[(rb*math.sin(u*(math.pi-g1)),rb*math.cos(u*(math.pi-g1)),zb1) for u in [-1+2*q/40 for q in range(41)]]
 line(o,"top_edge_binding",bind,13,canvas)
 rr=rows[-1][0];zr=zt+1.6
 ring=[(rr*math.sin(math.tau*q/48),rr*math.cos(math.tau*q/48),zr) for q in range(48)]
 line(o,"wooden_spreader",ring+[ring[0]],14,"walnut")
 # vertical panel seams: welted outside, top-stitched inside
 # r28: seams at fixed angles (constant-angle meridians), clear of the opening (>= 10 cm from it)
 j0=max(4,round(M*4/61))
 for q,b in enumerate((-1.75,-.88,0.0,.88,1.75)):
  line(o,"panel_seam_welt_%d"%q,_chaikin([at_angle(j,b,.1) for j in range(j0,M-1)]),4,canvas)
  line(o,"panel_seam_stitch_%d"%q,_chaikin([at_angle(j,b,-.1) for j in range(j0,M-1)]),2.5,canvas)
 # four ropes from the ring up to the swivel, each hitched round the ring
 for side,be in (("back_left",-.7),("back_right",.7),("front_left",-2.2),("front_right",2.2)):
  px,py=rr*math.sin(be),rr*math.cos(be)
  line(o,"suspension_rope_"+side,[(0,0,bz-1.2),(px,py,zr+2.2)],7,rope)
  cylinder(o,"ring_hitch_"+side,1.75,3.4,(px,py,zr+.3),rope,20,.5)
 # loose round seat cushion and curved lumbar cushion (contrasting woven fabric)
 cf="linen_oat" if fabric!="linen_oat" else "sofa_fabric"
 for nm,fr in zip(("seat_cushion","back_cushion"),pod_cushions(w,rows,nrm,zt)):
  cv,cfaces=pillow_mesh(**fr);mesh_object(o,nm,cv,_oriented(cv,cfaces),[cf])
 set_dynamic(o,component_rules={"fixed_parts":["top_suspension_eye","wooden_spreader","seat_cushion","back_cushion"],"repeat_modules":["angled_tripod_leg_%d"%i for i in range(3)],"material_slots":{"stand":"metal_or_wood","sling":"fabric","ropes":"rope"},"anchor_rules":{"occupant_load_test_required":True,"swivel_not_animated":True}})
 return o
def install(register):
 p={"width":number("width",95,80,118,"Hammock seat occupied width"),"height":number("height",192,170,215,"Tripod overall height"),"span":number("span",165,145,195,"Tripod outer ground footprint across (widest, incl. floor grips)"),"frame":choice("metal_dark",("metal_dark","stainless","brass"),"Standalone mast material"),"fabric":choice("sofa_fabric",("sofa_fabric","linen_oat","fabric_clay"),"Suspended sling"),"rope":choice("linen_oat",("linen_oat","fabric_ink"),"Rope approximation")}
 md={"bbox_cm":{"min":[-82.5,-50.167,0],"max":[82.5,94.335,192],"size":[165,144.502,192]},"mount":"floor","role":"seating","clearance_cm":{"perimeter":85},"support_surfaces":[],"description":"Independent three-leg hanging chair with ropes, spreader and curved upholstered sling. Structural safety load must be tested by real manufacturer."}
 register("hammock_chair","stand",stand,p,md,[{"relation":"floor","description":"Dedicated level space and large swing clearance; this 3D design is non-load-rated."}],catalog_label_params=["height","width","fabric"])
