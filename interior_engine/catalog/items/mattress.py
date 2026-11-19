"""Single spring/foam mattress: upholstered border, quilted heightfield pillow top with tufting, edge piping and side handles."""
import math
import bmesh
from interior_engine.catalog.modeling import root,soft,cube,line,cylinder
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items.tableware import material_variant,use_material
def _woven(base,key,ramp=None,pitch=.5,bump=.9,rough=None):
 """Form-local woven ticking: a variant of a woven pbr fabric whose thread bands are coarser
 (wave scale x pitch) and whose bump is stronger, so the weave reads at catalog distance."""
 import bpy
 done=bpy.data.materials.get("Interior/"+key) is not None
 m=material_variant(base,key,ramp=ramp,bump_strength=bump,rough=rough)
 if not done:
  for n in m.node_tree.nodes:
   if n.type=="TEX_WAVE":n.inputs["Scale"].default_value*=pitch
 return m
def _rr_ring(a,b,r,pitch=None,spc=8,nc=10):
 """Counter-clockwise rounded-rectangle outline (half sizes a,b, corner radius r) as
 (x,y,nx,ny,rib) samples. With `pitch`, each straight side carries whole vertical quilt channels
 (rib 0 at every stitch line and at the corners, 1 exactly on a sampled channel crown)."""
 cx,cy=a-r,b-r;P=[]
 sides=(((-cx,-b),(1,0),(0,-1),2*cx,(cx,-cy),-math.pi/2),((a,-cy),(0,1),(1,0),2*cy,(cx,cy),0.0),
        ((cx,b),(-1,0),(0,1),2*cx,(-cx,cy),math.pi/2),((-a,cy),(0,-1),(-1,0),2*cy,(-cx,-cy),math.pi))
 for (sx,sy),(dx,dy),(nx,ny),L,(ox,oy),a0 in sides:
  nch=max(1,int(round(L/pitch))) if pitch else 1;M=nch*spc if pitch else max(2,int(L/4))
  for i in range(M):
   u=i/M;rib=abs(math.sin(math.pi*nch*u))**.6 if pitch else 0.0
   P.append((sx+dx*L*u,sy+dy*L*u,nx,ny,rib))
  for k in range(nc):
   t=a0+math.pi/2*k/nc;P.append((ox+r*math.cos(t),oy+r*math.sin(t),math.cos(t),math.sin(t),0.0))
 return P
def _recalc(ob):
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(ob.data);bm.free();ob.data.update()
 return ob
def _border(o,part,w,l,hb,rc,amp,mat):
 """Upholstered side border as one closed body: rounded plan corners, a soft 1.5 cm bottom roll,
 a 0.8 cm top roll and vertical stitched quilt channels (amp cm deep) on every straight side."""
 ring=_rr_ring(w/2-amp,l/2-amp,rc,pitch=5.5)
 rb,rt=1.5,.8;prof=[]
 for k in range(5):
  f=math.pi/2*k/4;prof.append((rb*(1-math.sin(f)),rb*(1-math.cos(f)),1.0 if k==4 else 0.0))
 for k in range(1,7):prof.append((0.0,rb+(hb-rt-rb)*k/6,1.0))
 for k in range(1,5):
  f=math.pi/2*k/4;prof.append((rt*(1-math.cos(f)),hb-rt+rt*math.sin(f),0.0))
 N=len(ring);V=[];F=[]
 for dr,z,wt in prof:
  for x,y,nx,ny,rib in ring:
   e=-dr+amp*rib*wt;V.append((x+nx*e,y+ny*e,z))
 for k in range(len(prof)-1):
  for i in range(N):
   j=(i+1)%N;F.append((k*N+i,k*N+j,(k+1)*N+j,(k+1)*N+i))
 for k,z in ((0,0.0),(len(prof)-1,hb)):
  c=len(V);V.append((0.0,0.0,z))
  for i in range(N):F.append((c,k*N+(i+1)%N,k*N+i))
 ob=_recalc(mesh_object(o,part,V,F,["linen_oat"],smooth=True))
 use_material(ob,mat)
 return ob
def _pillow_top(o,part,ap,bp,R,cx,cy,zb,ze,h,mat,cell=15.0,sp=12):
 """Quilted pillow top as one closed body covering the whole mattress: a soft rounded edge roll
 rises from the piping (ze) to the crown (h) over 5.5 cm; on the crown the cover is drawn down
 into straight quilt seams on a ~15 cm square grid and pinched into a deep tuft dimple at every
 inner seam crossing (where the buttons sit). Plan corners are rounded (radius R, centre cx,cy)
 by a square-to-disc remap, so no vertex is merged and the grid stays regular."""
 nx=max(3,int(round(2*ap/cell)));ny=max(5,int(round(2*bp/cell)))
 NX,NY=nx*sp,ny*sp;roll=5.5;sx,sy=2*ap/nx,2*bp/ny
 def zt(x,y):
  d=min(ap-abs(x),bp-abs(y))
  base=ze+(h-ze)*math.sqrt(max(0.0,1-(1-d/roll)**2)) if d<roll else h
  q=min(1.0,max(0.0,(d-1.0)/(roll+3.0)));q=q*q*(3-2*q)
  fx=(x+ap)/sx;fy=(y+bp)/sy
  gx=(fx-round(fx))*sx;gy=(fy-round(fy))*sy
  seam=max(math.exp(-(gx/1.1)**2),math.exp(-(gy/1.1)**2))
  ix,iy=int(round(fx)),int(round(fy))
  dim=math.exp(-(gx*gx+gy*gy)/2.3**2) if 0<ix<nx and 0<iy<ny else 0.0
  return base-q*(1.5*seam+1.4*dim)
 def plan(x,y):
  dx,dy=abs(x)-cx,abs(y)-cy
  if dx>1e-9 and dy>1e-9:
   f=max(dx,dy)/math.hypot(dx,dy);return math.copysign(cx+dx*f,x),math.copysign(cy+dy*f,y)
  return x,y
 V=[];F=[]
 for j in range(NY+1):
  for i in range(NX+1):
   x=-ap+2*ap*i/NX;y=-bp+2*bp*j/NY;px,py=plan(x,y);V.append((px,py,zt(x,y)))
 top=len(V)
 for j in range(NY+1):
  for i in range(NX+1):
   x,y,_=V[j*(NX+1)+i];V.append((x,y,zb))
 for j in range(NY):
  for i in range(NX):
   a=j*(NX+1)+i
   F.append((a,a+1,a+NX+2,a+NX+1));F.append((top+a,top+a+NX+1,top+a+NX+2,top+a+1))
 ring=[i for i in range(NX)]+[NX+j*(NX+1) for j in range(NY)]+[NY*(NX+1)+NX-i for i in range(NX)]+[(NY-j)*(NX+1) for j in range(NY)]
 for k in range(len(ring)):
  a,b=ring[k],ring[(k+1)%len(ring)];F.append((top+a,top+b,b,a))
 ob=_recalc(mesh_object(o,part,V,F,["linen_oat"],smooth=True))
 use_material(ob,mat)
 tufts=[(-ap+sx*i,-bp+sy*j,zt(-ap+sx*i,-bp+sy*j)) for i in range(1,nx) for j in range(1,ny)]
 return ob,tufts
def _strap(o,part,s,y0,zc,xw,L,bow,th,hw,mat,K=16):
 """Webbing carry handle: a flat strap (th thick, 2*hw tall) whose ends are sewn into the border
 and whose middle bows out `bow` cm (centre line) from the border face at x=s*xw."""
 V=[];F=[];pts=[]
 for i in range(K+1):
  t=i/K;pts.append((s*(xw-.3+(bow+.3)*math.sin(math.pi*t)**.8),y0+(t-.5)*L))
 for i,(x,y) in enumerate(pts):
  a=pts[max(0,i-1)];b=pts[min(K,i+1)];tx,ty=b[0]-a[0],b[1]-a[1];n=math.hypot(tx,ty);nx,ny=ty/n,-tx/n
  if nx*s<0:nx,ny=-nx,-ny
  for e,z in ((-1,-1),(1,-1),(1,1),(-1,1)):V.append((x+nx*e*th/2,y+ny*e*th/2,zc+z*hw))
 for i in range(K):
  for c in range(4):
   d=(c+1)%4;F.append((4*i+c,4*i+d,4*(i+1)+d,4*(i+1)+c))
 F.append((0,1,2,3));F.append((4*K+3,4*K+2,4*K+1,4*K))
 return _recalc(mesh_object(o,part,V,F,[mat],smooth=False,bevel_mm=.8))
def single(p):
 # 2026-11-18 repair r11: upholstered border box + quilted heightfield top, buttons, piping, handles.
 # 2026-11-19 repair r13: Form-local woven ticking, 15 cm quilt, webbing handles.
 # 2026-11-19 repair r15 (review: buttons read as a diagonal lattice off the quilt squares; top a
 # thin scalloped crown on a hard box with a lip; flat tan border; handles like pasted plates):
 # - the pillow top now spans the whole mattress with a 5.5 cm rounded edge roll from the piping
 #   to a level crown; the quilting is drawn INTO the crown (seam channels + a deep tuft dimple
 #   at every inner seam crossing) so the silhouette is a soft roll, not scallops, and every
 #   button sits in its own dimple exactly on a square-grid crossing;
 # - the border is one rounded-corner body with vertical stitched quilt channels, soft top and
 #   bottom rolls and contrast piping covering both joins;
 # - handles are real bowed webbing straps sewn on with box-stitched end patches.
 o=root("mattress_single");w=p["width"];l=p["length"];h=p["thickness"];c=p["fabric"]
 hb=h-3.5                                   # border (side fabric) height
 amp,rc=.35,4.0                             # border channel depth; plan corner radius
 if c=="linen_oat":
  bmat=_woven("linen_oat","mattress_border_weave_r15",ramp=("#9C8A6C","#DDCDB1"),pitch=.55,bump=.9)
 else:
  bmat=_woven(c,"mattress_border_weave_r13_"+c,pitch=.55,bump=.8)
 core=_border(o,"upholstered_core",w,l,hb,rc,amp,bmat)
 if p["quilt"]=="cotton_white":
  qmat=_woven("linen_sheer","mattress_ticking_r13",ramp=("#C9BFAD","#EFEAE0"),pitch=.42,bump=1.0,rough=.9)
 else:
  qmat=_woven(p["quilt"],"mattress_quilt_weave_r13_"+p["quilt"],pitch=.5,bump=.85)
 ccx,ccy=w/2-amp-rc,l/2-amp-rc                # common plan corner centre
 top,tufts=_pillow_top(o,"quilted_pillow_top",w/2-.05,l/2-.05,rc+amp-.05,ccx,ccy,hb-.6,hb+.35,h,qmat)
 dark=p["binding"]=="linen_oat"
 pipe=material_variant("linen_oat","mattress_piping_r15",ramp=("#857258","#AE9B7C"),rough=.84) if dark else None
 strap=material_variant("linen_oat","mattress_handle_webbing_r13",ramp=("#5E5143","#8A7A64"),rough=.86) if dark else None
 k=0
 for x,y,z in tufts:
  b=cylinder(o,"tuft_button_%03d"%k,1.25,.8,(x,y,z+.2),p["binding"],16,2);k+=1
  if pipe is not None:use_material(b,pipe)
 # piping: top cord covers the pillow-top / border join, bottom cord sits on the lower roll
 for z,e,name in ((hb-.15,.5,"top"),(1.2,.45,"bottom")):
  ring=_rr_ring(w/2-e,l/2-e,rc+amp-e,nc=12)
  pts=[(x,y,z) for x,y,_,_,_ in ring];pts.append(pts[0])
  cord=line(o,"stitched_edge_"+name,pts,e*10,p["binding"])
  if pipe is not None:use_material(cord,pipe)
 for side,s in (("left",-1),("right",1)):
  for j,y in enumerate((-l/4,l/4)):
   tag=side+str(j);zc=hb*.5
   parts=[_strap(o,"carry_handle_"+tag,s,y,zc,w/2,16,1.27,.36,1.5,p["binding"])]
   for k2,dy in enumerate((-8,8)):
    parts.append(cube(o,"carry_handle_tab_%s_%d"%(tag,k2),(.8,4.0,4.4),(s*(w/2-.1),y+dy,zc),p["binding"],1.5))
    xs=s*(w/2+.33);pts=[(xs,y+dy+u*1.55,zc+v*1.75) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))]
    parts.append(line(o,"carry_handle_stitch_%s_%d"%(tag,k2),pts,.7,p["binding"]))
   if strap is not None:
    for ob in parts:use_material(ob,strap)
 set_dynamic(o,component_rules={"fixed_parts":["upholstered_core","quilted_pillow_top"],"repeat_modules":["tuft_button_%03d"%i for i in range(k)],"stretch_zone":["upholstered_core","quilted_pillow_top"],"material_slots":{"cover":"fabric","quilt":"fabric","binding":"fabric"}})
 return o
def install(register):
 p={"width":number("width",90,80,120,"Single mattress outside width"),"length":number("length",200,185,210,"Single mattress outside length"),"thickness":number("thickness",23,18,30,"Actual mattress overall thickness"),"fabric":choice("linen_oat",("linen_oat","sofa_fabric","fabric_clay"),"Side fabric"),"quilt":choice("cotton_white",("cotton_white","linen_oat","sofa_fabric"),"Quilted top fabric"),"binding":choice("linen_oat",("linen_oat","fabric_clay","fabric_ink"),"Sewn edge piping")}
 md={"bbox_cm":{"min":[-46.45,-100,0],"max":[46.45,100,23],"size":[92.9,200,23]},"mount":"floor","role":"sleeping","clearance_cm":{"perimeter":0},"support_surfaces":[],"description":"Single upholstered mattress with real quilted pillow top with tufting buttons, perimeter piping and fabric carrying handles; foam/spring type not certified."}
 register("mattress","single",single,p,md,[{"relation":"on","description":"Must lie on a suitable bed base with level support; load rating not certified."}],catalog_label_params=["width","length","thickness"])
