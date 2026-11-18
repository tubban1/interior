"""Cork pinboard: rounded frame, granular natural cork sheet set into the frame rebate on a
hardboard back, assorted pinned notes and two-part pushpins. Front faces -Y, back on the wall.

2026-11-18 repair r11 (review: oak grain instead of cork; flat white notes and tiny uniform
pins; flat black metal frame with a lighter top face): the board uses a Form-local cork
material (the granular wool_rug graph recoloured to cork tones); the frame has a deep rounded
profile and, for the default dark trim, a satin black painted (non-metallic) finish so no face
turns silver; notes vary in size, colour, tilt and lift, each held by a real pushpin (barrel
plus flared cap), with a few spare pins in the cork.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.tableware import material_variant

Q=math.pi/2


def _materials():
 material_variant("wool_rug","pinboard_cork_r11",ramp=("#9A6A3D","#CFA371"))
 material_variant("lacquer_cream","pinboard_frame_black_r11",ramp=("#202023","#2C2C30"),rough=.55)
 material_variant("book_paper","pinboard_note_yellow_r11",ramp=("#E3C85E","#F1DB7E"))
 material_variant("book_paper","pinboard_note_blue_r11",ramp=("#9FBBD0","#B7CEDF"))
 material_variant("book_paper","pinboard_note_pink_r11",ramp=("#E3A9A6","#F0C0BC"))


def _pin(o,name,x,z,yf,mat):
 """Pushpin pressed into the board at face y=yf: barrel into the board, flared cap in front."""
 c=cylinder(o,name+"_barrel",.42,1.0,(x,yf-.45,z),mat,24,.6);c.rotation_euler[0]=Q
 c=cylinder(o,name+"_cap",.62,.32,(x,yf-1.0,z),mat,32,.8);c.rotation_euler[0]=Q


def cork(p):
 o=root("pinboard_cork");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 _materials()
 frame="pinboard_frame_black_r11" if t=="metal_dark" else t
 hy=d/2;fw=3.4
 # frame: verticals full height, horizontals tucked into them (no coplanar joint faces)
 for s in (-1,1):
  cube(o,"frame_vertical_"+str(s),(fw,d,h),(s*(w/2-fw/2),0,h/2),frame,7,4)
  cube(o,"frame_horizontal_"+str(s),(w-2*fw+1.2,d-.1,fw-.1),(0,0,h/2+s*(h/2-fw/2)),frame,7,4)
 # cork sheet set back 0.9 cm behind the frame face, hardboard backer behind it
 yc0=-hy+.9;yc1=yc0+2.2
 cube(o,"cork_fibre_core",(w-2*fw+1.0,yc1-yc0,h-2*fw+1.0),(0,(yc0+yc1)/2,h/2),"pinboard_cork_r11",.6)
 cube(o,"hardboard_backer",(w-2*fw+.8,.5,h-2*fw+.8),(0,hy-.35,h/2),"gift_kraft",.5)
 # pinned notes: (x, top z, width, height as fractions; in-plane tilt deg; material)
 notes=[(-.27,.86,.17,.22,-4,"book_paper"),(-.02,.88,.15,.17,3,"pinboard_note_yellow_r11"),
        (.25,.84,.20,.25,-2,"pinboard_note_blue_r11"),(-.25,.45,.15,.17,5,"pinboard_note_yellow_r11"),
        (.03,.47,.22,.28,-3,b if b in ("lacquer_sage","lacquer_cream") else "book_paper"),
        (.28,.42,.13,.16,6,"pinboard_note_pink_r11")]
 pins=["berry_red","gift_ink","ribbon_gold","balloon_cream","berry_red","balloon_sage"]
 for j,(fx,fz,fwid,fh,tilt,mat) in enumerate(notes):
  nw,nh=w*fwid,h*fh;x=fx*w;zt=fz*h;zc=zt-nh/2;a=math.radians(tilt)
  n=cube(o,"paper_note_%d"%j,(nw,.12,nh),(x,yc0-.04,zc),mat,.4,2)
  # in-plane tilt plus a slight lift of the lower edge off the cork (casts a soft shadow)
  n.rotation_euler=(math.radians(-1.5),a,0)
  k=nh/2-1.6
  _pin(o,"pushpin_%d"%j,x+k*math.sin(a),zc+k*math.cos(a),yc0-.1,pins[j])
 for j,(fx,fz,mat) in enumerate(((-.39,.16,"gift_ink"),(-.33,.12,"berry_red"),(.38,.15,"ribbon_gold"))):
  _pin(o,"spare_pin_%d"%j,fx*w,fz*h,yc0,mat)
 return o


def _measured(register):
 """install_form reports the nominal box; report the built envelope at the default parameters
 (pushpin caps stand 0.36 cm proud of the frame face)."""
 def reg(family,form,fn,params,md,*a,**k):
  md=dict(md,bbox_cm={"min":[-42.0,-2.61,0.0],"max":[42.0,2.25,65.0],"size":[84.0,4.86,65.0]})
  return register(family,form,fn,params,md,*a,**k)
 return reg


def install(register):install_form(_measured(register),"pinboard","cork",cork,(84,4.5,65),"Cork pinboard with genuine inset cork, timber border, six paper notes and individual pushpins",mount="wall",role="decor")
