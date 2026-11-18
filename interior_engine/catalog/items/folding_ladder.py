"""A-frame household two-step ladder with hinged upper bridge and tread platforms."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._night14_contract import install_form


def _bar(o,part,size_xy,x,p0,p1,mat,extend=0.0,bev=.8):
 """Rectangular steel section from p0=(y,z) towards p1 (optionally extended past p1), in the YZ plane."""
 dy,dz=p1[0]-p0[0],p1[1]-p0[1];L=math.hypot(dy,dz);ux,uz=dy/L,dz/L;n=L+extend
 ob=cube(o,part,(size_xy[0],size_xy[1],n),(x,p0[0]+ux*n/2,p0[1]+uz*n/2),mat,bev)
 ob.rotation_euler[0]=-math.atan2(dy,dz);return ob


def _rod(o,part,r,length,center,mat,vert=24):
 c=cylinder(o,part,r,length,center,mat,vert,.2);c.rotation_euler[1]=math.pi/2;return c


def two_step(p):
 # Round-10 repair: a real steel step stool. Front frame = two rectangular rails carrying two
 # pressed-sheet treads (nose + rear flanges, ribbed rubber mat) on welded brackets; rear frame =
 # two legs with two cross braces. Both frames hang on cross hinge rods held by side brackets under
 # the top platform; a two-piece riveted spreader bar links them each side; rubber feet on all
 # four legs. Front and rear frames mirror each other (symmetric A in side view, no splay in X).
 o=root("folding_ladder_two_step");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 xf=w/2-4;xr=xf-2.5                    # front rail / rear leg centre x
 Fy=-(d/2-3.5);Ry=-Fy;fz=2.0           # feet
 Ty=d*.125;Tz=h-6                      # hinge axes at (-Ty,Tz) front and (+Ty,Tz) rear
 def yf(z):return Fy+(-Ty-Fy)*(z-fz)/(Tz-fz)
 def yr(z):return Ry+(Ty-Ry)*(z-fz)/(Tz-fz)
 for s,n in ((-1,"left"),(1,"right")):
  _bar(o,"front_rail_"+n,(2.6,4.0),s*xf,(Fy,fz),(-Ty,Tz),t,3)
  _bar(o,"rear_rail_"+n,(2.4,3.6),s*xr,(Ry,fz),(Ty,Tz),t,3)
  cube(o,"front_rubber_foot_"+n,(3.6,6.5,3),(s*xf,Fy,1.5),"rubber_black",.6)
  cube(o,"rear_rubber_foot_"+n,(3.4,6.5,3),(s*xr,Ry,1.5),"rubber_black",.6)
  # hinge side bracket under the platform, both hinge rods pass through it
  xb=xf+1.3+.25
  cube(o,"hinge_bracket_"+n,(.6,2*Ty+6,6.6),(s*xb,0,Tz+.3),t,.2)
  for k,y in enumerate((-Ty,Ty)):_rod(o,"hinge_rivet_%s_%d"%(n,k),1.1,.5,(s*(xb+.55),y,Tz),t)
  _rod(o,"hinge_spacer_"+n,1.0,2.6,(s*((xr+1.2)+(xf-1.3+2.6))/2,Ty,Tz),t)
  # two-piece spreader bar with end and centre rivets
  zs=h*.47;a,c=yf(zs),yr(zs)
  cube(o,"spread_limit_bar_front_"+n,(.5,-a+.5,2.5),(s*(xf-1.24),(a+.5)/2,zs),t,.2)
  cube(o,"spread_limit_bar_rear_"+n,(.5,c+.5,2.5),(s*(xr+.74),(c-.5)/2,zs),t,.2)
  _rod(o,"spread_rivet_front_"+n,.5,1.4,(s*(xf-1.2),a,zs),t,16)
  _rod(o,"spread_rivet_mid_"+n,.5,1.2,(s*(xf-1.5),0,zs),t,16)
  _rod(o,"spread_rivet_rear_"+n,.5,1.4,(s*(xr+.9),c,zs),t,16)
 for k,y in enumerate((-Ty,Ty)):_rod(o,"hinge_rod_%d"%k,.7,2*(xf+1.9),(0,y,Tz),t)
 for k,z in enumerate((h*.235,h*.59)):
  cube(o,"rear_cross_brace_%d"%k,(2*(xr+1.2),2.0,2.5),(0,yr(z),z),t,.4)
 # treads: pressed sheet deck with folded flanges, rubber mat with raised ribs, rail brackets
 tw=2*(xf-1.3)+.2
 for i,zt in enumerate((h/3,2*h/3)):
  yc=yf(zt-1.5);y0=yc-6;y1=yc+14;ym=(y0+y1)/2
  cube(o,"nonslip_tread_%d"%i,(tw,y1-y0,1.2),(0,ym,zt-.6),b,.4)
  cube(o,"tread_nose_flange_%d"%i,(tw,1.0,3.5),(0,y0+.5,zt-1.75),b,.3)
  cube(o,"tread_rear_flange_%d"%i,(tw,1.0,3.5),(0,y1-.5,zt-1.75),b,.3)
  cube(o,"tread_rubber_mat_%d"%i,(tw-3.6,y1-y0-3,.3),(0,ym,zt+.12),"vinyl_charcoal",.1)
  for j in range(5):
   cube(o,"tread_grip_%d_%d"%(i,j),(tw-5,1.0,.25),(0,ym+(j-2)*3.2,zt+.37),"vinyl_charcoal",.08)
  for s in (-1,1):
   cube(o,"tread_bracket_%d_%d"%(i,s),(1.0,16,3),(s*(xf-1.75),ym,zt-2.65),t,.3)
 # top platform with rubber top mat (third standing surface)
 py0,py1=-d*.25,d*.22
 cube(o,"hinged_top_platform",(2*(xf+1.9),py1-py0,2.5),(0,(py0+py1)/2,h-1.55),b,.8)
 cube(o,"platform_rubber_mat",(2*(xf+1.9)-3.6,py1-py0-3.6,.35),(0,(py0+py1)/2,h-.18),"vinyl_charcoal",.1)
 return o
def install(register):install_form(register,"folding_ladder","two_step",two_step,(46,64,85),"Two-step A-frame folding ladder with independent rails, hinged bridge and anti-slip treads",role="equipment")
