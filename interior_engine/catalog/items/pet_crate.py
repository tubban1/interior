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


def _bound_window(o,tag,axis,plane,c1,c2,s1,s2,web):
 """Mesh window + 4 binding strips lying on an outer wall face. axis: 'x' or 'y' (face normal),
 or 'z' (roof). plane: outer face coordinate; (c1,c2) centre and (s1,s2) size in the face plane."""
 bw=1.6
 def box(part,a,b,sa,sb,off,th,mat,bev):
  if axis=="x":cube(o,part,(th,sa,sb),(plane+off,a,b),mat,bev)
  elif axis=="y":cube(o,part,(sa,th,sb),(a,plane+off,b),mat,bev)
  else:cube(o,part,(sa,sb,th),(a,b,plane+off),mat,bev)
 sg=1 if plane>0 else -1
 box(tag+"_mesh_window",c1,c2,s1,s2,sg*.075,.35,"insect_screen",.3)
 box(tag+"_binding_a",c1,c2-s2/2,s1+bw,bw,sg*.15,.4,web,.6)
 box(tag+"_binding_b",c1,c2+s2/2,s1+bw,bw,sg*.15,.4,web,.6)
 box(tag+"_binding_c",c1-s1/2,c2,bw,s2-bw+.2,sg*.15,.4,web,.6)
 box(tag+"_binding_d",c1+s1/2,c2,bw,s2-bw+.2,sg*.15,.4,web,.6)


def soft(p):
 o=root("pet_crate_soft")
 w,d,h=p["width"],p["depth"],p["height"]
 F=FABRIC.get(p["body"],"sofa_fabric");Wb=WEB.get(p["trim"],"woven_binding_ink")
 hw="brass" if p["trim"]=="brass" else "metal_dark"
 yfw=-d/2+3.0                 # front wall outer face (rolled door sits in front of it)
 yb=d/2
 cy=(yfw+yb)/2;sd=yb-yfw
 # base and roof (define the X / +Y outline)
 soft_box(o,"padded_base",(w,sd,3),(0,cy,1.5),F,1.0)
 soft_box(o,"padded_roof",(w,sd,2.2),(0,cy,h-3.3),F,1.0)
 z0,z1=2.5,h-4.0;zc=(z0+z1)/2;zh=z1-z0
 xo=w/2-.4                    # side wall outer face
 for s in (-1,1):
  soft_box(o,"side_wall_"+str(s),(2,yb-.4-yfw,zh),(s*(xo-1),(yfw+yb-.4)/2,zc),F,.8)
  _bound_window(o,"side_%d"%s,"x",s*xo,(yfw+yb)/2,zc+2,sd*.6,zh*.5,Wb)
 soft_box(o,"back_wall",(2*xo-4+.4,2,zh),(0,yb-.4-1,zc),F,.8)
 _bound_window(o,"back","y",yb-.4,0,zc+2,w*.5,zh*.5,Wb)
 # front frame around the door opening
 dw=w*.28;zo0=7.0;zo1=h*.8
 xs=xo-2+.2
 for s in (-1,1):
  soft_box(o,"front_wall_%d"%s,(xs-dw,2,zh),(s*(xs+dw)/2,yfw+1,zc),F,.8)
 soft_box(o,"front_wall_sill",(2*dw+.4,2,zo0-z0),(0,yfw+1,(z0+zo0)/2),F,.6)
 soft_box(o,"front_wall_header",(2*dw+.4,2,z1-zo1),(0,yfw+1,(zo1+z1)/2),F,.6)
 # zip tape + pulls around the opening
 for s in (-1,1):
  cube(o,"door_zip_tape_%d"%s,(1.0,.3,zo1-zo0),(s*(dw+.5),yfw-.05,(zo0+zo1)/2),"rubber_black",.2)
  cube(o,"door_zip_pull_%d"%s,(1.0,.6,2.2),(s*(dw+.5),yfw-.3,zo0+3),hw,.3)
 cube(o,"door_zip_tape_sill",(2*dw+2,.3,1.0),(0,yfw-.05,zo0-.5),"rubber_black",.2)
 # rolled-up mesh door above the opening, held by two strap loops with toggles
 rr=3.0;ry=-d/2+3.35;rz=zo1+2.2
 roll=cylinder(o,"rolled_door",rr,2*dw+1,(0,ry,rz),F,48,4)
 roll.rotation_euler[1]=math.pi/2
 for s in (-1,1):
  x=s*dw*.55;R=rr+.15
  pts=[(x,ry+R*math.cos(2*math.pi*i/40),rz+R*math.sin(2*math.pi*i/40)) for i in range(41)]
  line(o,"roll_strap_loop_%d"%s,pts,2,Wb)
  cube(o,"roll_strap_toggle_%d"%s,(2.4,.5,1.6),(x,-d/2+.25,rz),hw,.3)
 # corner piping
 for sx in (-1,1):
  for yy in (yfw+.2,yb-.6):
   line(o,"corner_piping_%d_%d"%(sx,int(yy)),[(sx*(w/2-.6),yy,z0+.5),(sx*(w/2-.6),yy,z1-.2)],6,Wb)
 # fleece cushion visible through the open door
 soft_box(o,"fleece_cushion",(2*xo-4-.4,(yb-.4-2)-(yfw+2)-.4,5.5),(0,((yb-.4-2)+(yfw+2))/2,5.55),"wool_knit_oat",2.0)
 # roof mesh window (rear half) and carry straps with grip wrap (front half)
 rt=h-2.2
 _bound_window(o,"roof","z",rt,0,cy+sd*.22,w*.55,sd*.3,Wb)
 ym=cy-sd*.2
 for k,ys in enumerate((ym-2.5,ym+2.5)):
  pts=[(-15,ys,rt-.3),(-11,ys,h-.6),(11,ys,h-.6),(15,ys,rt-.3)]
  line(o,"carry_strap_%d"%k,_rounded(pts,3),6,Wb)
  for s in (-1,1):
   cube(o,"carry_strap_anchor_%d_%d"%(k,s),(3.4,2.6,.5),(s*15,ys,rt+.2),Wb,.2)
 soft_box(o,"carry_grip_wrap",(8,8,1.4),(0,ym,h-.7),Wb,.5)
 return o


def install(register):
 install_form(register,"pet_crate","soft",soft,[84, 60, 62],"ChatGPT-authored distinct topology for pet_crate/soft; geometry is a visual reference, not a safety-certified product",role="equipment")
