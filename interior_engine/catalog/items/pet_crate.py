"""Soft-sided pet crate pet_crate/soft.

2026-11-18 repair r11 (review: a bare wire cage with loose roof rods and rails stopping short,
no fabric, flat sage base, lone latch block): rebuilt as a real soft crate. Padded fabric panels
(base, roof, two sides, back and a front frame) overlap at every corner and are edged with piping;
mesh windows with bound edges sit in both sides, the back and the roof. The front has a zipped
door opening (zip tape + pulls) whose mesh door is rolled up above the opening and held by two
strap loops with toggles; through it a fleece cushion is visible on the floor. Two webbing carry
straps arch over the roof into a padded grip wrap. Body/trim map to fabric/webbing finishes.
Same params/defaults/bbox (84 x 60 x 62).
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft as soft_box,line
from interior_engine.catalog.items._night14_contract import install_form

FABRIC={"lacquer_sage":"sofa_fabric","lacquer_cream":"linen_oat","oak":"fabric_ochre","metal_dark":"wool_knit_charcoal"}
WEB={"metal_dark":"woven_binding_ink","brass":"leather_brown","oak":"leather_brown"}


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


def _lbox(o,part,axis,u0,u1,v0,v1,n0,n1,mat,r=None):
 """Box given in a wall's local frame: axis 'x' (u=y,v=z), 'y' (u=x,v=z) or 'z' (u=x,v=y)."""
 su,sv,sn=u1-u0,v1-v0,n1-n0;cu,cv,cn=(u0+u1)/2,(v0+v1)/2,(n0+n1)/2
 if axis=="x":size,c=(sn,su,sv),(cn,cu,cv)
 elif axis=="y":size,c=(su,sn,sv),(cu,cn,cv)
 else:size,c=(su,sv,sn),(cu,cv,cn)
 if r is None:return cube(o,part,size,c,mat,.4)
 return soft_box(o,part,size,c,mat,r)


def _framed_wall(o,tag,axis,U,V,N,opening,F,web,screen=True,outer=1):
 """Padded wall panel with a REAL opening: two rails + two stiles (puffy rounded edges) around
 opening=(ou0,ou1,ov0,ov1); an alpha-blended insect screen spans the opening inside the wall,
 so the interior / the far wall is seen through it, and the opening edge is bound with webbing.
 outer = +1 / -1: which side of the wall (N[1] / N[0]) faces outward."""
 (u0,u1),(v0,v1),(n0,n1)=U,V,N
 ou0,ou1,ov0,ov1=opening
 r=min(1.1,(n1-n0)/3)
 _lbox(o,tag+"_rail_low",axis,u0,u1,v0,ov0,n0,n1,F,r)
 _lbox(o,tag+"_rail_high",axis,u0,u1,ov1,v1,n0,n1,F,r)
 # stiles a hair thinner than the rails (no coplanar faces where they overlap)
 _lbox(o,tag+"_stile_a",axis,u0,ou0,ov0-.4,ov1+.4,n0+.12,n1-.12,F,r)
 _lbox(o,tag+"_stile_b",axis,ou1,u1,ov0-.4,ov1+.4,n0+.12,n1-.12,F,r)
 nm=(n0+n1)/2
 if screen:
  _lbox(o,tag+"_mesh_screen",axis,ou0-1.0,ou1+1.0,ov0-1.0,ov1+1.0,nm-.1,nm+.1,"insect_screen")
 face=n1 if outer>0 else n0;sg=1 if outer>0 else -1
 bw=1.5;f0,f1=sorted((face-sg*.1,face+sg*.3))
 _lbox(o,tag+"_binding_low",axis,ou0-bw,ou1+bw,ov0-bw/2,ov0+bw/2,f0,f1,web)
 _lbox(o,tag+"_binding_high",axis,ou0-bw,ou1+bw,ov1-bw/2,ov1+bw/2,f0,f1,web)
 _lbox(o,tag+"_binding_a",axis,ou0-bw/2,ou0+bw/2,ov0+bw/2-.1,ov1-bw/2+.1,f0+.02*sg,f1-.02*sg,web)
 _lbox(o,tag+"_binding_b",axis,ou1-bw/2,ou1+bw/2,ov0+bw/2-.1,ov1-bw/2+.1,f0+.02*sg,f1-.02*sg,web)


def soft(p):
 """2026-11-19 r13 (review: rigid cabinet-like panels, opaque painted-on windows, flat handle,
 black interior): every window and the door are real openings in padded walls, filled with a
 see-through insect screen, so the cushion and the far windows show through; all 12 body edges
 carry round piping and the panels have deep puffy roundovers, so the body reads as sewn,
 padded fabric; the carry handle is two webbing straps standing in an arch over the roof,
 closed by a round padded grip."""
 o=root("pet_crate_soft")
 w,d,h=p["width"],p["depth"],p["height"]
 F=FABRIC.get(p["body"],"sofa_fabric");Wb=WEB.get(p["trim"],"woven_binding_ink")
 hw="brass" if p["trim"]=="brass" else "metal_dark"
 T=3.0;rr=2.4
 W=w/2-.75;yb=d/2-.75
 yf=-d/2+2*rr+.2              # front wall outer face; the rolled door hangs in front of it
 hb=h-8.0                     # body top; the standing carry handle reaches h
 cy=(yf+yb)/2
 # padded base
 soft_box(o,"padded_base",(2*W,yb-yf,T),(0,cy,T/2),F,1.1)
 # roof with a mesh window over its rear half
 _framed_wall(o,"roof","z",(-W,W),(yf,yb),(hb-T,hb),(-w*.26,w*.26,cy+1.5,yb-7.0),F,Wb)
 z0,z1=T-1.0,hb-T+1.0
 for s in (-1,1):
  N=(W-T-.15,W-.15) if s>0 else (-W+.15,-W+T+.15)
  _framed_wall(o,"side_%d"%s,"x",(yf+.3,yb-.3),(z0,z1),N,(cy-(yb-yf)*.3,cy+(yb-yf)*.3,z0+12.0,z1-9.0),F,Wb,outer=s)
 _framed_wall(o,"back","y",(-W+T-.2,W-T+.2),(z0,z1),(yb-T-.15,yb-.15),(-w*.25,w*.25,z0+12.0,z1-9.0),F,Wb)
 # front frame around the large zipped door opening (no screen: the door is rolled up)
 dw=w*.3;zo0=T+1.5;zo1=hb-11.0
 _framed_wall(o,"front","y",(-W+T-.2,W-T+.2),(z0,z1),(yf+.15,yf+T+.15),(-dw,dw,zo0,zo1),F,Wb,screen=False,outer=-1)
 # zip tape and pulls round the opening
 for s in (-1,1):
  cube(o,"door_zip_tape_%d"%s,(.8,.3,zo1-zo0),(s*(dw+1.3),yf+.05,(zo0+zo1)/2),"rubber_black",.2)
  cube(o,"door_zip_pull_%d"%s,(1.0,.6,2.4),(s*(dw+1.3),yf-.3,zo0+4),hw,.3)
 # rolled-up mesh door above the opening, held by two strap loops with toggles
 ry=yf-rr+.45;rz=zo1+rr+.4
 roll=cylinder(o,"rolled_door",rr,2*dw+2,(0,ry,rz),F,48,4)
 roll.rotation_euler[1]=math.pi/2
 for s in (-1,1):
  x=s*dw*.6;R=rr+.2
  pts=[(x,ry+R*math.cos(2*math.pi*i/40),rz+R*math.sin(2*math.pi*i/40)) for i in range(41)]
  line(o,"roll_strap_loop_%d"%s,pts,2.5,Wb)
  cube(o,"roll_strap_toggle_%d"%s,(2.4,.6,1.6),(x,ry-R,rz),hw,.3)
 # piping along all 12 body edges (rounds the silhouette like a sewn soft crate)
 px,pyf,pyb=W-.25,yf+.25,yb-.25
 for sx in (-1,1):
  for yy in (pyf,pyb):
   line(o,"piping_v_%d_%d"%(sx,yy>0),[(sx*px,yy,1.0),(sx*px,yy,hb-.25)],10,Wb)
 for zz in (1.0,hb-.25):
  for yy in (pyf,pyb):
   line(o,"piping_x_%d_%d"%(zz>2,yy>0),[(-px,yy,zz),(px,yy,zz)],10,Wb)
  for sx in (-1,1):
   line(o,"piping_y_%d_%d"%(zz>2,sx),[(sx*px,pyf,zz),(sx*px,pyb,zz)],10,Wb)
 # fleece cushion on the floor, seen through the door, the side and the roof screens
 ix=W-T-.6;iy0,iy1=yf+T+.6,yb-T-.6
 soft_box(o,"fleece_cushion",(2*ix,iy1-iy0,5.0),(0,(iy0+iy1)/2,T+2.4),"wool_knit_oat",2.0)
 # carry handle: two webbing straps standing in an arch, joined by a round padded grip
 ym=cy-(yb-yf)*.2;gz=h-2.0
 for k,ys in enumerate((ym-1.1,ym+1.1)):
  pts=[(-17,ys,hb-.4),(-13,ys,hb+1.2),(-8,ys,gz),(8,ys,gz),(13,ys,hb+1.2),(17,ys,hb-.4)]
  line(o,"carry_strap_%d"%k,_rounded(pts,3),5,Wb)
  for s in (-1,1):
   cube(o,"carry_strap_anchor_%d_%d"%(k,s),(4.0,1.6,.5),(s*16,ys,hb+.1),Wb,.2)
 grip=cylinder(o,"carry_grip",1.9,13,(0,ym,gz),"leather_black",40,5)
 grip.rotation_euler[1]=math.pi/2
 return o


def install(register):
 install_form(register,"pet_crate","soft",soft,[84, 60, 62],"ChatGPT-authored distinct topology for pet_crate/soft; geometry is a visual reference, not a safety-certified product",role="equipment")
