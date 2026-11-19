"""Soft-sided pet crate pet_crate/soft.

2026-11-18 repair r11 (review: a bare wire cage with loose roof rods and rails stopping short,
no fabric, flat sage base, lone latch block): rebuilt as a real soft crate. Padded fabric panels
(base, roof, two sides, back and a front frame) overlap at every corner and are edged with piping;
mesh windows with bound edges sit in both sides, the back and the roof. The front has a zipped
door opening (zip tape + pulls) whose mesh door is rolled up above the opening and held by two
strap loops with toggles; through it a fleece cushion is visible on the floor. Two webbing carry
straps arch over the roof into a padded grip wrap. Body/trim map to fabric/webbing finishes.
Same params/defaults/bbox (84 x 60 x 62).

2026-11-19 repair r15 (review: rigid box with flat panels and hard seams; mesh windows render as
opaque grey slabs; roof window an unfinished hole; plain roll with no ties): every wall and the
roof are ONE seamless padded frame mesh each (puffy cross-section, panels bow outward / the roof
sags slightly), with topstitching and a round bound edge around each window; the windows are
real woven mesh (fine crossing strands, see-through); the roof vent has a zip track and pull; the
rolled front door shows its spiral roll ends and is held by two webbing ties with side-release
buckles sewn into the front wall.
"""
import math
import bpy, bmesh
from interior_engine.catalog.modeling import root,cube,cylinder,soft as soft_box,line,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._night14_contract import install_form

FABRIC={"lacquer_sage":"sofa_fabric","lacquer_cream":"linen_oat","oak":"fabric_ochre","metal_dark":"wool_knit_charcoal"}
WEB={"metal_dark":"woven_binding_ink","brass":"leather_brown","oak":"leather_brown"}
MESH_MAT="vinyl_charcoal"


def _rounded(points,r,steps=5):
 out=[points[0]]
 for a,b,c in zip(points,points[1:],points[2:]):
  u=[b[i]-a[i] for i in range(3)];v=[c[i]-b[i] for i in range(3)]
  lu=math.sqrt(sum(x*x for x in u));lv=math.sqrt(sum(x*x for x in v))
  u=[x/lu for x in u];v=[x/lv for x in v]
  t=min(r,lu/2,lv/2)
  p0=[b[i]-u[i]*t for i in range(3)];p1=[b[i]+v[i]*t for i in range(3)]
  for k in range(steps+1):
   s=k/steps
   out.append(tuple((1-s)**2*p0[i]+2*(1-s)*s*b[i]+s*s*p1[i] for i in range(3)))
 out.append(points[-1])
 return out


def _dedupe(pts,eps=1e-3):
 out=[pts[0]]
 for q in pts[1:]:
  if max(abs(a-b) for a,b in zip(q,out[-1]))>eps:out.append(q)
 return out


def _mesh(o,part,verts,faces,mat,smooth=True):
 """Closed mesh from cm vertices; normals recomputed outward per connected shell."""
 me=bpy.data.meshes.new(part)
 me.from_pydata([tuple(c/100 for c in v) for v in verts],[],faces);me.validate()
 bm=bmesh.new();bm.from_mesh(me)
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
 for poly in me.polygons:poly.use_smooth=smooth
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
 attach(ob,o,part);me.materials.append(create(mat))
 return ob


def _P(axis,u,v,n):
 if axis=="x":return (n,u,v)
 if axis=="y":return (u,n,v)
 return (u,v,n)


def _box(verts,faces,c,s):
 """Append an axis-aligned box (centre c, size s) to a vertex/face list."""
 b=len(verts)
 for dx in (-.5,.5):
  for dy in (-.5,.5):
   for dz in (-.5,.5):verts.append((c[0]+dx*s[0],c[1]+dy*s[1],c[2]+dz*s[2]))
 faces+= [(b,b+1,b+3,b+2),(b+4,b+6,b+7,b+5),(b,b+4,b+5,b+1),(b+2,b+3,b+7,b+6),(b,b+2,b+6,b+4),(b+1,b+5,b+7,b+3)]


def _ribbon(o,part,pts,wvec,width,thick,mat):
 """Flat webbing strap swept along pts; its width lies along the unit vector wvec."""
 pts=_dedupe(pts);verts=[];faces=[];n=len(pts)
 for i,p in enumerate(pts):
  a=pts[max(i-1,0)];b=pts[min(i+1,n-1)]
  t=[b[k]-a[k] for k in range(3)];l=math.sqrt(sum(x*x for x in t));t=[x/l for x in t]
  nn=(t[1]*wvec[2]-t[2]*wvec[1],t[2]*wvec[0]-t[0]*wvec[2],t[0]*wvec[1]-t[1]*wvec[0])
  ln=math.sqrt(sum(x*x for x in nn));nn=[x/ln for x in nn]
  for sw,sn in ((-1,-1),(1,-1),(1,1),(-1,1)):
   verts.append(tuple(p[k]+sw*wvec[k]*width/2+sn*nn[k]*thick/2 for k in range(3)))
 for i in range(n-1):
  for j in range(4):
   a,b=4*i+j,4*i+(j+1)%4
   faces.append((a,b,b+4,a+4))
 faces.append((0,1,2,3));faces.append(tuple(4*(n-1)+j for j in (3,2,1,0)))
 return _mesh(o,part,verts,faces,mat,False)


class _Pad:
 """Seamless padded frame (or panel) in a wall's local frame: a puffy, rounded cross-section
 between the outer rectangle and the window opening, the whole panel bowed outward (sag for a
 negative bow). axis 'x' (u=y,v=z), 'y' (u=x,v=z) or 'z' (u=x,v=y); outer=+1/-1 is the side of
 the panel facing out of the crate."""
 def __init__(s,o,tag,axis,U,V,N,opening,mat,outer=1,puff=.5,bow=.9,K=18,M=8):
  s.axis,s.outer,s.bow,s.puff=axis,outer,bow,puff
  s.u0,s.u1=U;s.v0,s.v1=V;s.nm=(N[0]+N[1])/2;s.h0=(N[1]-N[0])/2
  s.op=opening;s.K=K
  verts=[];L=4*K
  for i in range(M+1):
   for side in (1,-1):
    verts+= s.loop(i/M,side)
  faces=[]
  F=lambda i,j:(2*i)*L+j%L
  B=lambda i,j:(2*i+1)*L+j%L
  for i in range(M):
   for j in range(L):
    faces.append((F(i,j),F(i,j+1),F(i+1,j+1),F(i+1,j)))
    faces.append((B(i,j),B(i+1,j),B(i+1,j+1),B(i,j+1)))
  for j in range(L):
   faces.append((F(0,j),B(0,j),B(0,j+1),F(0,j+1)))
   faces.append((F(M,j),F(M,j+1),B(M,j+1),B(M,j)))
  s.ob=_mesh(o,tag+"_padded_panel",verts,faces,mat)
  # the thin edge strips are flat-shaded so their split normals never average with the
  # opposite front/back faces
  for poly in s.ob.data.polygons[2*M*L:]:poly.use_smooth=False
 def half(s,t):
  return .6*s.h0+(.4*s.h0+s.puff)*math.sin(math.pi*t)
 def bowv(s,u,v):
  a=(u-s.u0)/(s.u1-s.u0);b=(v-s.v0)/(s.v1-s.v0)
  return s.bow*math.sin(math.pi*min(max(a,0),1))*math.sin(math.pi*min(max(b,0),1))
 def n_at(s,u,v,t,side):
  return s.nm+s.outer*s.bowv(u,v)+side*s.half(t)
 def rect(s,t):
  ou0,ou1,ov0,ov1=s.op
  return (s.u0+t*(ou0-s.u0),s.u1+t*(ou1-s.u1),s.v0+t*(ov0-s.v0),s.v1+t*(ov1-s.v1))
 def loop(s,t,side,lift=0.0,rc=0.0):
  """Loop at parameter t on one face. rc>0 rounds its corners (for tubes swept along it: a
  sharp 90 degree corner folds a thick tube inside out)."""
  a0,a1,b0,b1=s.rect(t)
  cs=((a0,b0),(a1,b0),(a1,b1),(a0,b1));out=[]
  if rc<=0:
   uv=[]
   for c in range(4):
    p,q=cs[c],cs[(c+1)%4]
    for k in range(s.K):
     f=k/s.K;uv.append((p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f))
  else:
   cc=((a0+rc,b0+rc),(a1-rc,b0+rc),(a1-rc,b1-rc),(a0+rc,b1-rc))
   a_start=(math.pi,1.5*math.pi,0.0,.5*math.pi)
   uv=[]
   for c in range(4):
    for k in range(7):          # corner arc
     a=a_start[c]+.5*math.pi*k/6
     uv.append((cc[c][0]+rc*math.cos(a),cc[c][1]+rc*math.sin(a)))
    p=uv[-1];d=cc[(c+1)%4];a=a_start[(c+1)%4];q=(d[0]+rc*math.cos(a),d[1]+rc*math.sin(a))
    for k in range(1,s.K):      # straight side to the next arc
     f=k/s.K;uv.append((p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f))
  for u,v in uv:
   out.append(_P(s.axis,u,v,s.n_at(u,v,t,side)+side*lift))
  return out
 def surf(s,u,v,side):
  ou0,ou1,ov0,ov1=s.op
  f=[(u-s.u0)/(ou0-s.u0),(s.u1-u)/(s.u1-ou1),(v-s.v0)/(ov0-s.v0),(s.v1-v)/(s.v1-ov1)]
  t=min(max(min(f),0),1)
  return s.n_at(u,v,t,side)


def _window(o,tag,pad,Wb,screen=True,zip_track=False):
 """Bound window edge (round binding), topstitching and a woven see-through mesh screen."""
 out=pad.outer
 # topstitch near the outer seam and round binding on the window edge
 st=pad.loop(.13,out,.04,1.5);line(o,tag+"_topstitch",st+[st[0]],.55,Wb)
 bd=[]
 for q in pad.loop(1.0,out,0.0,1.8):
  u,v=_uv(pad,q);bd.append(_P(pad.axis,u,v,pad.nm+out*pad.bowv(u,v)))
 line(o,tag+"_bound_edge",bd+[bd[0]],.62*pad.h0*10+3.5,Wb)
 if zip_track:
  zt=pad.loop(.86,out,.03,2.0);line(o,tag+"_zip_track",zt+[zt[0]],2.6,"rubber_black")
 if not screen:return
 ou0,ou1,ov0,ov1=pad.op;uc,vc=(ou0+ou1)/2,(ov0+ov1)/2
 ns=pad.nm+out*(pad.bowv(ou0,vc)+pad.bowv(ou1,vc)+pad.bowv(uc,ov0)+pad.bowv(uc,ov1))/4
 sp,th=.9,.16;e=1.0;verts=[];faces=[]
 nu=int((ou1-ou0)/sp);nv=int((ov1-ov0)/sp)
 for i in range(1,nv+1):            # strands along u
  v=ov0+(ov1-ov0)*i/(nv+1)
  c=_P(pad.axis,uc,v,ns+.06);sz=_P(pad.axis,ou1-ou0+2*e,th,th)
  _box(verts,faces,c,sz)
 for i in range(1,nu+1):            # strands along v
  u=ou0+(ou1-ou0)*i/(nu+1)
  c=_P(pad.axis,u,vc,ns-.06);sz=_P(pad.axis,th,ov1-ov0+2*e,th)
  _box(verts,faces,c,sz)
 _mesh(o,tag+"_woven_mesh_screen",verts,faces,MESH_MAT,False)


def _uv(pad,p):
 if pad.axis=="x":return (p[1],p[2])
 if pad.axis=="y":return (p[0],p[2])
 return (p[0],p[1])


def soft(p):
 """2026-11-19 r15: seamless padded fabric panels that bow/sag like a sewn soft crate, real
 woven see-through mesh windows with bound edges, a zipped roof vent, and a rolled front door
 tied up by two webbing straps with buckles; webbing carry handle with a padded grip."""
 o=root("pet_crate_soft")
 w,d,h=p["width"],p["depth"],p["height"]
 F=FABRIC.get(p["body"],"sofa_fabric");Wb=WEB.get(p["trim"],"woven_binding_ink")
 hw="brass" if p["trim"]=="brass" else "metal_dark"
 T=3.0;rr=2.4
 W=w/2-.75;yb=d/2-.75
 yf=-d/2+2*rr+.2              # front wall reference; the rolled door hangs in front of it
 hb=h-8.0                     # body top; the standing carry handle reaches h
 cy=(yf+yb)/2
 # padded base
 soft_box(o,"padded_base",(2*W,yb-yf,T),(0,cy,T/2),F,1.1)
 # roof: padded frame sagging slightly, with a zipped mesh vent over its rear half
 roof=_Pad(o,"roof","z",(-W,W),(yf,yb),(hb-T,hb),(-w*.22,w*.22,cy+2.0,yb-8.0),F,1,.9,-1.1)
 _window(o,"roof",roof,Wb,zip_track=True)
 zx,zy=-w*.22-1.6,cy+5.0
 cube(o,"roof_zip_pull",(2.6,1.0,.6),(zx,zy,roof.surf(zx,zy,1)+.2),hw,.3)
 z0,z1=T-1.0,hb-T+1.0
 for s in (-1,1):
  N=(W-T-.75,W-.75) if s>0 else (-W+.75,-W+T+.75)
  pad=_Pad(o,"side_%d"%s,"x",(yf+.3,yb-.3),(z0,z1),N,(cy-(yb-yf)*.3,cy+(yb-yf)*.3,z0+12.0,z1-9.0),F,s)
  _window(o,"side_%d"%s,pad,Wb)
 back=_Pad(o,"back","y",(-W+1.0,W-1.0),(z0,z1),(yb-T-.75,yb-.75),(-w*.25,w*.25,z0+12.0,z1-9.0),F,1)
 _window(o,"back",back,Wb)
 # front frame around the large zipped door opening (no screen: the door is rolled up)
 dw=w*.3;zo0=T+1.5;zo1=hb-11.0
 front=_Pad(o,"front","y",(-W+1.0,W-1.0),(z0,z1),(yf+.75,yf+T+.75),(-dw,dw,zo0,zo1),F,-1)
 _window(o,"front",front,Wb,screen=False,zip_track=True)
 for s in (-1,1):
  x,z=s*(dw+2.4),zo0+6.0
  cube(o,"door_zip_pull_%d"%s,(1.1,.7,2.6),(x,front.surf(x,z,-1)-.25,z),hw,.3)
 # rolled-up mesh door above the opening; spiral roll ends show the rolled fabric layers
 ry=yf-1.3;rz=zo1+rr+1.2
 roll=cylinder(o,"rolled_door",rr,2*dw+2,(0,ry,rz),F,48,4)
 roll.rotation_euler[1]=math.pi/2
 for s in (-1,1):
  xe=s*(dw+1+.08)
  sp=[(xe,ry+r*math.cos(a),rz+r*math.sin(a)) for a,r in ((2*math.pi*2.5*k/90,.45+1.45*k/90) for k in range(91))]
  line(o,"rolled_door_spiral_%d"%s,sp,.6,Wb)
 # two webbing ties: sewn into the front wall above, round the roll, back into the wall below,
 # each closed by a side-release buckle on the front of the roll
 R=rr+.1;yw=yf+1.6
 for s in (-1,1):
  x=s*dw*.62
  pts=[(x,yw,rz+R+1.4),(x,ry+.4,rz+R+.05)]
  pts+=[(x,ry+R*math.cos(a),rz+R*math.sin(a)) for a in (math.pi/2+math.pi*k/24 for k in range(25))]
  pts+=[(x,ry+.4,rz-R-.05),(x,yw,rz-R+.6)]
  _ribbon(o,"roll_tie_strap_%d"%s,pts,(1,0,0),2.5,.25,Wb)
  by=ry-R-.125-.35
  cube(o,"roll_tie_buckle_%d"%s,(3.0,.8,3.6),(x,by,rz),"rubber_black",.4)
  cube(o,"roll_tie_buckle_release_%d"%s,(1.6,.3,1.2),(x,by-.45,rz+.6),hw,.15)
  cube(o,"roll_tie_sewn_tab_%d"%s,(3.4,.5,3.0),(x,front.surf(x,rz+R+2.0,-1)-.1,rz+R+2.0),Wb,.2)
 # piping along all 12 body edges, sunk into the panel edges it covers
 px,pyf,pyb=W-1.0,yf+1.2,yb-1.2
 for sx in (-1,1):
  for yy in (pyf,pyb):
   line(o,"piping_v_%d_%d"%(sx,yy>0),[(sx*px,yy,1.0),(sx*px,yy,hb-1.0)],10,Wb)
 for zz in (1.0,hb-1.0):
  for yy in (pyf,pyb):
   line(o,"piping_x_%d_%d"%(zz>2,yy>0),[(-px,yy,zz),(px,yy,zz)],10,Wb)
  for sx in (-1,1):
   line(o,"piping_y_%d_%d"%(zz>2,sx),[(sx*px,pyf,zz),(sx*px,pyb,zz)],10,Wb)
 # fleece cushion on the floor, seen through the door, the side and the roof screens
 ix=W-4.2;iy0,iy1=yf+4.2,yb-4.2
 soft_box(o,"fleece_cushion",(2*ix,iy1-iy0,5.0),(0,(iy0+iy1)/2,T+2.4),"wool_knit_oat",2.0)
 # carry handle: a webbing strap standing in an arch, sewn to the roof, with a padded grip
 ym=cy-(yb-yf)*.2;gz=h-2.0
 za=roof.surf(17,ym,1);zb=roof.surf(-17,ym,1)
 pts=[(-17,ym,zb-.2),(-13,ym,zb+1.4),(-8,ym,gz),(8,ym,gz),(13,ym,za+1.4),(17,ym,za-.2)]
 _ribbon(o,"carry_strap",_rounded(pts,3),(0,1,0),3.0,.3,Wb)
 for s in (-1,1):
  zs=roof.surf(s*16,ym,1)
  cube(o,"carry_strap_anchor_%d"%s,(5.0,4.0,.5),(s*16,ym,zs+.1),Wb,.2)
 grip=cylinder(o,"carry_grip",1.9,13,(0,ym,gz),"leather_black",40,5)
 grip.rotation_euler[1]=math.pi/2
 return o


def install(register):
 install_form(register,"pet_crate","soft",soft,[84, 60, 62],"ChatGPT-authored distinct topology for pet_crate/soft; geometry is a visual reference, not a safety-certified product",role="equipment")
