"""Freestanding suspended hammock chair with tripod support, hanging ropes and cloth sling."""
import math
from interior_engine.catalog.modeling import root,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import mesh_object
# 2026-11-19 repair r14 (visual review: moulded-bowl sling, thin ropes, floating slab cushions,
# bowed legs with a floating apex cap). Rebuilt: a thin 0.8 cm cloth that hangs from a fabric
# sleeve wrapped round the walnut spreader and drapes to the seat with a catenary U across,
# gathered pleats under the sleeve and soft diagonal tension wrinkles; 1.4 cm ropes in one clean
# symmetric bridle (carabiner -> spreader ends -> front hem corners); pillowy cushions sunk into
# the cloth; straight tripod legs in welded sockets on a solid apex hub with an attached cap,
# drop rod, eye and carabiner; booted feet.
FABRIC_T=1.2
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
def sling_mesh(w,zb,zs):
 """Pure geometry of the cloth (cm). Returns V, F, top/bot index grids and top normals.
 Side profile (y,z): top row tucked inside the spreader sleeve, back panel bowing back under
 load, seat trough, front lip. Across x a catenary U (u^2) whose depth peaks mid-seat."""
 ctrl=[(0,zb-2.0),(1.5,zb-12),(4.5,zs+21),(6,zs+11),(3,zs+3),(-5,zs-1),(-15,zs-1),(-25,zs+2.5),(-33,zs+8)]
 C=_catmull(ctrl,7);M=len(C);NU=61;t=FABRIC_T
 S=[0.0]
 for j in range(1,M):S.append(S[-1]+math.hypot(C[j][0]-C[j-1][0],C[j][1]-C[j-1][1]))
 n2=[]
 for j in range(M):
  a=C[max(j-1,0)];b=C[min(j+1,M-1)];ty=b[0]-a[0];tz=b[1]-a[1];L=math.hypot(ty,tz) or 1
  n2.append((tz/L,-ty/L))     # profile normal toward the sitter
 # the deep U is pushed along a broad-chord normal (+-10 samples, ~18 cm): its direction turns
 # slowly through the seat bend, so the edges curling 10 cm toward the sitter never fold over
 ns=[]
 for j in range(M):
  a=C[max(j-10,0)];b=C[min(j+10,M-1)];ty=b[0]-a[0];tz=b[1]-a[1];L=math.hypot(ty,tz) or 1
  ns.append((tz/L,-ty/L))
 P=[[None]*NU for _ in range(M)]
 for j in range(M):
  v=j/(M-1);hw=w*(.235+.09*math.sin(math.pi*v)**.6)
  curl=10*math.sin(math.pi*v)**.8+5*v**3
  for i in range(NU):
   u=-1+2*i/(NU-1)
   dc=curl*u*u;d=0.0
   # gathered pleats where the wider cloth is sewn into the narrower sleeve
   d+=0.55*math.sin(5*math.pi*u)*math.exp(-S[j]/9.0)
   # soft diagonal tension wrinkles running from the hung corners into the seat
   d+=0.6*math.sin(2*math.pi*(2.6*v+1.3*u*u))*math.sin(math.pi*v)*(1-.6*u*u)
   # long vertical drape folds down the back panel, fading out in the seat
   d+=0.7*math.sin(4.5*math.pi*u+.6)*math.exp(-((S[j]-18.0)/14.0)**2)
   P[j][i]=(u*hw,C[j][0]+n2[j][0]*d+ns[j][0]*dc,C[j][1]+n2[j][1]*d+ns[j][1]*dc)
 V=[];top=[[0]*NU for _ in range(M)];bot=[[0]*NU for _ in range(M)];N3=[[None]*NU for _ in range(M)]
 for j in range(M):
  for i in range(NU):
   du=_sub(P[j][min(i+1,NU-1)],P[j][max(i-1,0)]);dv=_sub(P[min(j+1,M-1)][i],P[max(j-1,0)][i])
   n=_norm(_cross(dv,du));N3[j][i]=n
   top[j][i]=len(V);V.append(P[j][i])
   bot[j][i]=len(V);V.append(tuple(P[j][i][k]-n[k]*t for k in range(3)))
 F=[]
 for j in range(M-1):
  for i in range(NU-1):
   F.append((top[j][i],top[j+1][i],top[j+1][i+1],top[j][i+1]))
   F.append((bot[j][i],bot[j][i+1],bot[j+1][i+1],bot[j+1][i]))
  F.append((top[j][0],bot[j][0],bot[j+1][0],top[j+1][0]))
  F.append((top[j][NU-1],top[j+1][NU-1],bot[j+1][NU-1],bot[j][NU-1]))
 for i in range(NU-1):
  F.append((top[0][i],top[0][i+1],bot[0][i+1],bot[0][i]))
  F.append((top[M-1][i],bot[M-1][i],bot[M-1][i+1],top[M-1][i+1]))
 return V,F,top,bot,N3,C
def pillow_mesh(center,xhat,lhat,nhat,a,b,c,bend=0.0,bendl=0.0,crown=.14,nphi=18,nth=44):
 """Soft cushion: superellipsoid (rounded seams) with a crowned top and a bend that follows the
 sling's U. a: half width (xhat), b: half length (lhat), c: half thickness (nhat)."""
 sp=lambda x,e:math.copysign(abs(x)**e,x)
 e1,e2=.55,.35;V=[];F=[]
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
def cushion_frames(w,zs,zb,C):
 """Seat cushion lying in the trough and back cushion leaning on the back panel, both resting
 on the cloth and sunk only a few mm (checked against sling_mesh offline, so nothing pokes
 through the 0.8 cm cloth). C: the sling's side profile (y,z)."""
 seat=dict(center=(0,-11.5,zs+4.4),xhat=(1,0,0),lhat=(0,-1,0),nhat=(0,0,1),a=w*.19,b=13.5,c=4.6,bend=3.2,bendl=1.6)
 zc=zs+.62*(zb-zs);half=len(C)//2
 j=min(range(3,half),key=lambda k:abs(C[k][1]-zc))
 lh=_norm((0,C[j-3][0]-C[j+3][0],C[j-3][1]-C[j+3][1]));nh=(0,-lh[2],lh[1]);c=4.4;off=c*1.14+1.5
 back=dict(center=(0,C[j][0]+nh[1]*off,C[j][1]+nh[2]*off),xhat=(1,0,0),lhat=lh,nhat=nh,a=w*.175,b=min(15.5,.31*(zb-zs)),c=c,bend=2.2)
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
 # r16: the footprint is set back (cy) under the apex, so the two front legs flank the
 # spreader plane instead of crossing it and the long rear leg rakes back like a C-stand;
 # the hook still hangs well inside the footprint (front grips ~20 cm ahead of it).
 cy=.28*R;apex=(0.0,0.0,h-6.0);zbr=28.0
 feet=[];thread="linen_oat" if fabric!="linen_oat" else "sofa_fabric"
 for i,A in enumerate((math.pi/2,math.pi/2+math.tau/3,math.pi/2+2*math.tau/3)):
  x=R*math.cos(A);y=R*math.sin(A)+cy;foot=(x,y,foot_z)
  d=_norm(_sub(foot,apex));hd=_norm((x,y,0.0));perp=(-hd[1],hd[0],0.0)
  at=lambda s,d=d:tuple(apex[k]+d[k]*s for k in range(3))
  Lleg=math.dist(apex,foot)
  # straight powder-coated 5.6 cm tube from the hub to the booted foot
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
 # side stretchers: each front leg is braced to the rear leg by a tube at 28 cm (clamped collars)
 bk,bat,bs,_=feet[0]
 line(o,"rear_brace_collar",[bat(bs-3.0),bat(bs+3.0)],36,m)
 for i in (1,2):
  fp,fat,fs,_=feet[i]
  line(o,"front_brace_collar_%d"%i,[fat(fs-3.0),fat(fs+3.0)],36,m)
  line(o,"side_stretcher_%d"%i,[fp,bk],15,m)
 # solid apex hub with stainless bands, domed cap, drop rod with nut, forged eye and carabiner
 cylinder(o,"top_suspension_eye",7.5,13.5,(0,0,h-9.25),m,40,2.0)
 for q,z in (("upper",h-4.2),("lower",h-14.6)):cylinder(o,"apex_hub_band_"+q,7.9,1.1,(0,0,z),"stainless",48,.3)
 cylinder(o,"apex_cap",8.2,3.0,(0,0,h-1.5),m,40,8.0)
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
 lz=cz-4.6
 loop=[(1.6*math.sin(math.tau*k/20),0,lz+1.6*math.cos(math.tau*k/20)) for k in range(20)]
 line(o,"rope_bridle_loop",loop+[loop[0]],7,rope)
 bz=lz-1.6-1.2
 cylinder(o,"rope_gather_lashing",1.6,3.5,(0,0,bz),rope,24,.5)
 # spreader bar (sized to clear the front legs) with the cloth sleeve wrapped round it
 zb=h*.50;zs=h*.30;xr=w*.268;xe=w*.285
 line(o,"wooden_spreader",[(-xe,0,zb),(xe,0,zb)],20,"walnut")
 for side,sx in (("left",-1),("right",1)):
  cylinder(o,"spreader_end_cap_"+side,2.5,1.6,(sx*(xe+.5),0,zb),"walnut",24,.5).rotation_euler=(0,math.pi/2,0)
 line(o,"hammock_back_sling",[(-w*.25,0,zb),(w*.25,0,zb)],29,fabric)
 for side,sx in (("left",-1),("right",1)):
  sl=[(sx*w*.25,3.05*math.sin(math.tau*k/28),zb+3.05*math.cos(math.tau*k/28)) for k in range(28)]
  line(o,"sleeve_stitch_"+side,sl+[sl[0]],10,thread)
 V,F,top,bot,N3,C=sling_mesh(w,zb,zs);M=len(top);NU=len(top[0]);t=FABRIC_T
 mesh_object(o,"curved_seat_sling",V,F,[fabric])
 mid=lambda j,i:tuple(V[top[j][i]][k]-N3[j][i][k]*t/2 for k in range(3))
 up=lambda j,i:tuple(V[top[j][i]][k]+N3[j][i][k]*.05 for k in range(3))
 dn=lambda j,i:tuple(V[bot[j][i]][k]-N3[j][i][k]*.05 for k in range(3))
 # rolled hems: rope channel along the front lip, rolled hems along both free sides
 line(o,"front_lip_hem",[mid(M-1,i) for i in range(NU)],9,fabric)
 for nm,i in (("left",0),("right",NU-1)):
  line(o,"side_hem_"+nm,[mid(j,i) for j in range(M)],5,fabric)
 # contrast top-stitching on both faces: inside the side hems and front hem, under the sleeve
 # and on both sides of the welted seam where the back panel is joined to the seat panel
 S=[0.0]
 for j in range(1,M):S.append(S[-1]+math.hypot(C[j][0]-C[j-1][0],C[j][1]-C[j-1][1]))
 js=min(range(M),key=lambda j:abs(S[j]-6.0));jm=min(range(M//3,M),key=lambda j:abs(C[j][1]-(zs+12)))
 for fn,f in (("face",up),("back",dn)):
  for nm,i in (("left",3),("right",NU-4)):line(o,"side_stitch_%s_%s"%(nm,fn),[f(j,i) for j in range(js,M-2)],6,thread)
  line(o,"front_stitch_"+fn,[f(M-3,i) for i in range(3,NU-3)],6,thread)
  if fn=="face":
   for q,jj in (("a",jm-1),("b",jm+1)):line(o,"panel_seam_stitch_%s_%s"%(q,fn),[f(jj,i) for i in range(3,NU-3)],6,thread)
 line(o,"panel_seam_welt",[mid(jm,i) for i in range(NU)],7.5,fabric)
 for side,sx,i in (("left",-1,0),("right",1,NU-1)):
  x=sx*xr;corner=mid(M-1,i)
  line(o,"suspension_rope_"+side,[(sx*.6,0,bz-1.0),(x,0,zb+1.0)],7,rope)
  cylinder(o,"spreader_rope_knot_"+side,1.5,3.0,(x,0,zb-3.3),rope,20,.5)
  line(o,"side_fabric_tension_"+side,[(x,0,zb-4.0),corner],7,rope)
  cylinder(o,"hem_knot_"+side,1.5,2.6,corner,rope,20,.5)
 # loose seat and back cushions sunk into the cloth (contrasting woven fabric)
 cf="linen_oat" if fabric!="linen_oat" else "sofa_fabric"
 for nm,fr in zip(("seat_cushion","back_cushion"),cushion_frames(w,zs,zb,C)):
  cv,cfaces=pillow_mesh(**fr);mesh_object(o,nm,cv,_oriented(cv,cfaces),[cf])
 set_dynamic(o,component_rules={"fixed_parts":["top_suspension_eye","wooden_spreader","seat_cushion","back_cushion"],"repeat_modules":["angled_tripod_leg_%d"%i for i in range(3)],"material_slots":{"stand":"metal_or_wood","sling":"fabric","ropes":"rope"},"anchor_rules":{"occupant_load_test_required":True,"swivel_not_animated":True}})
 return o
def install(register):
 p={"width":number("width",95,80,118,"Hammock seat occupied width"),"height":number("height",192,170,215,"Tripod overall height"),"span":number("span",165,145,195,"Tripod outer ground footprint across (widest, incl. floor grips)"),"frame":choice("metal_dark",("metal_dark","stainless","brass"),"Standalone mast material"),"fabric":choice("sofa_fabric",("sofa_fabric","linen_oat","fabric_clay"),"Suspended sling"),"rope":choice("linen_oat",("linen_oat","fabric_ink"),"Rope approximation")}
 md={"bbox_cm":{"min":[-82.5,-34.26,0],"max":[82.5,119.068,192],"size":[165,153.328,192]},"mount":"floor","role":"seating","clearance_cm":{"perimeter":85},"support_surfaces":[],"description":"Independent three-leg hanging chair with ropes, spreader and curved upholstered sling. Structural safety load must be tested by real manufacturer."}
 register("hammock_chair","stand",stand,p,md,[{"relation":"floor","description":"Dedicated level space and large swing clearance; this 3D design is non-load-rated."}],catalog_label_params=["height","width","fabric"])
