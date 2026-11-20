"""Freestanding suspended hammock chair with tripod support, hanging ropes and cloth sling."""
import math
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
 for r,z in _catmull(POD_CTRL,5):
  s=min(1.0,max(0.0,(z-58.0)/79.0));zz=34.0+(z-34.0)*sc;rr=r*(k+(1-k)*s)
  L=R*(apex_z-zz)/(apex_z-foot_z);rows.append((min(rr,L-8.8),zz))
 return rows
def pod_gap(r,z,zt,sc):
 """Half-angle (rad) of the front entry opening at height z: a round-bottomed oval from the
 front lip up to the spreader ring, narrowing to a short slit under the ring."""
 z0=34.0+15.0*sc
 if z<=z0:return 0.0
 gb=math.asin(min(1.0,math.sqrt(2*35.0*(z-z0))/max(r,1e-6)))
 gt=.45+.8*_smooth((zt-z)/35.0)
 g=min(gb,gt,1.25);return 0.0 if g<.12 else g
def pod_mesh(w,zt,R,apex_z,foot_z,NU=97):
 """Closed thick shell of the pod. Returns V,F and the outer/inner index grids, per-row
 normals, gaps and profile rows. Columns run round from the left edge of the opening, past the
 back (beta=0, +y) to its right edge; rows that are closed (below the lip) weld the seam."""
 rows=pod_rows(w,zt,R,apex_z,foot_z);M=len(rows);sc=(zt-34.0)/103.0;T=POD_T
 nrm=[]
 for j in range(M):
  a=rows[max(j-1,0)];b=rows[min(j+1,M-1)];dr=b[0]-a[0];dz=b[1]-a[1];L=math.hypot(dr,dz) or 1
  nrm.append((dz/L,-dr/L))
 gaps=[pod_gap(r,z,zt,sc) for r,z in rows]
 V=[];O=[[0]*NU for _ in range(M)];I=[[0]*NU for _ in range(M)]
 for j,(r,z) in enumerate(rows):
  nr,nz=nrm[j];g=gaps[j]
  for i in range(NU):
   if g==0.0 and i==NU-1:O[j][i]=O[j][0];I[j][i]=I[j][0];continue
   u=-1+2*i/(NU-1);be=u*(math.pi-g)
   d=.8*_smooth((z-(zt-30))/30)*(1-.6*_smooth((z-(zt-5))/5))*math.sin(20*be)  # gathers under the ring
   d+=.45*math.sin(5*be+1.1)*math.exp(-((z-(34+46*sc))/(22*sc))**2)  # soft drape folds
   d*=_smooth(abs(be)/.6) if g==0.0 else 1.0
   for G,off in ((O,d),(I,d-T)):
    G[j][i]=len(V);V.append(((r+off*nr)*math.sin(be),(r+off*nr)*math.cos(be),z+off*nz))
 F=[]
 for j in range(M-1):
  for i in range(NU-1):
   F.append((O[j][i],O[j+1][i],O[j+1][i+1],O[j][i+1]))
   F.append((I[j][i],I[j][i+1],I[j+1][i+1],I[j+1][i]))
  if gaps[j+1]>0:
   F.append((O[j][0],I[j][0],I[j+1][0],O[j+1][0]))
   F.append((O[j][NU-1],O[j+1][NU-1],I[j+1][NU-1],I[j][NU-1]))
 for i in range(NU-1):F.append((O[M-1][i],I[M-1][i],I[M-1][i+1],O[M-1][i+1]))
 z0=rows[0][1];oc=len(V);V.append((0,0,z0-.1));ic=len(V);V.append((0,0,z0+T-.1))
 for i in range(NU-1):
  F.append((oc,O[0][i],O[0][i+1]));F.append((ic,I[0][i+1],I[0][i]))
 return V,F,O,I,nrm,gaps,rows
def _interp(xs,ys,x):
 if x<=xs[0]:return ys[0]
 for q in range(1,len(xs)):
  if x<=xs[q]:
   t=(x-xs[q-1])/((xs[q]-xs[q-1]) or 1);return ys[q-1]+(ys[q]-ys[q-1])*t
 return ys[-1]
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
 V,F,O,I,nrm,gaps,rows=pod_mesh(w,zt,R,apex[2],foot_z);M=len(rows);NU=len(O[0])
 mesh_object(o,"cocoon_pod_shell",V,_oriented(V,F),[fabric])
 mid=lambda j,i:tuple((V[O[j][i]][k]+V[I[j][i]][k])/2 for k in range(3))
 out=lambda j,i,e:tuple(V[O[j][i]][k]+(V[O[j][i]][k]-V[I[j][i]][k])/POD_T*e for k in range(3))
 inn=lambda j,i,e:tuple(V[I[j][i]][k]-(V[O[j][i]][k]-V[I[j][i]][k])/POD_T*e for k in range(3))
 # rolled hem round the entry opening (one continuous U from ring to lip to ring)
 kb=max(j for j in range(M) if gaps[j]==0.0)
 hem=[mid(j,0) for j in range(M-1,kb-1,-1)]+[mid(j,NU-1) for j in range(kb+1,M)]
 line(o,"opening_rolled_hem",hem,13,fabric)
 for nm,i in (("left",3),("right",NU-4)):
  line(o,"opening_topstitch_"+nm,[inn(j,i,.08) for j in range(kb+2,M-1)],12,thread)
 # bound top edge wrapped round the walnut spreader ring
 (r1,z1),(n1r,n1z)=rows[-1],nrm[-1];rb=r1-POD_T/2*n1r;zb1=z1-POD_T/2*n1z;g1=gaps[-1]
 bind=[(rb*math.sin(u*(math.pi-g1)),rb*math.cos(u*(math.pi-g1)),zb1) for u in [-1+2*q/40 for q in range(41)]]
 line(o,"top_edge_binding",bind,13,fabric)
 rr=rows[-1][0];zr=zt+1.6
 ring=[(rr*math.sin(math.tau*q/48),rr*math.cos(math.tau*q/48),zr) for q in range(48)]
 line(o,"wooden_spreader",ring+[ring[0]],14,"walnut")
 # vertical panel seams: welted outside, top-stitched inside
 for q,u in enumerate((-.62,-.3,0.0,.3,.62)):
  i=round((u+1)*(NU-1)/2)
  line(o,"panel_seam_welt_%d"%q,[out(j,i,.1) for j in range(4,M-1)],4,fabric)
  line(o,"panel_seam_stitch_%d"%q,[inn(j,i,.08) for j in range(4,M-1)],12,thread)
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
