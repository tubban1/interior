"""Low garden utility cart with open cargo tray, four wheels and bent push handle."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form


def _ycyl(o,name,r,depth,c,mat,verts=32,bev=1):
 """Cylinder whose axis runs along Y (axles, wheels, pins, grip)."""
 ob=cylinder(o,name,r,depth,c,mat,verts,bev);ob.rotation_euler[0]=math.pi/2
 return ob


def utility(p):
 # 2026-11-19 r18 QA (floating wheels, hidden slab chassis, handle through the tray wall,
 # plasticky tray, double-stacked wheels): rebuilt as a real wagon. Wheels (tyre, rim, hub)
 # ride on through-axles hung from the chassis by drop brackets; the chassis is two rails on
 # two bolsters; the tray is slatted boards with corner posts, straps and wooden cap rails; the
 # handle pivots in a clevis on a drawbar in front of the tray. The overall envelope fills the
 # contract bbox exactly: x -w/2..w/2, y -d/2..d/2, z 0..h.
 o=root("garden_cart_utility");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cap_wood="walnut" if b=="oak" else "oak"
 R=h*.17                      # wheel radius; tyres touch z=0
 c=d/2-3.5                    # wheel centre plane; hub outer face at d/2
 X0=-w/2;X1=w/2-11            # tray rear / front outer faces
 Y=d/2-2.5                    # tray side outer face (posts)
 xc=(X0+X1)/2;L=X1-X0
 xw=(xc-L*.33,xc+L*.33)       # rear, front axle x
 zf0=2*R+3.5                  # tray floor underside
 zr=zf0-1.4                   # chassis rail centre (3 cm square)
 zb=zr-2.9                    # bolster centre (3 cm tall)
 yr=d*.28                     # chassis rail / bracket plane
 # --- wheels and axles
 for i,x in enumerate(xw):
  _ycyl(o,"axle_%d"%i,1.1,2*(c+2),(x,0,R),t,20,.3)
  cube(o,"bolster_%d"%i,(4.5,2*(yr+2.2),3),(x,0,zb),t,.6)
  for sy in (-1,1):
   ztop=zb-1.3;zbot=R-2.4
   cube(o,"axle_bracket_%d_%s"%(i,sy),(4.2,.8,ztop-zbot),(x,sy*yr,(ztop+zbot)/2),t,.3)
   cy=sy*c
   _ycyl(o,"tyre_%d_%s"%(i,sy),R,4.4,(x,cy,R),"rubber_black",48,6)
   _ycyl(o,"rim_%d_%s"%(i,sy),R-2.8,5.0,(x,cy,R),"metal_light",40,2)
   _ycyl(o,"hub_%d_%s"%(i,sy),R*.26,7.0,(x,cy,R),t,24,1.5)
   # five raised spoke ribs pressed into the rim face, both faces
   for face in (-1,1):
    for k in range(5):
     a=2*math.pi*k/5+math.pi/2
     rr=(R*.26+R-3.2)/2;ln=R-3.2-R*.26
     rib=cube(o,"rim_rib_%d_%s_%d_%d"%(i,sy,face,k),(1.4,.6,ln),
              (x+math.cos(a)*rr,cy+face*2.65,R+math.sin(a)*rr),t,.2)
     rib.rotation_euler[1]=-(a-math.pi/2)
 # --- chassis rails (rest on bolsters, carry the tray)
 for sy in (-1,1):
  cube(o,"chassis_rail_%s"%sy,(L-10,3,3),(xc,sy*yr,zr),t,.6)
 # --- slatted tray
 bt=2.0;Hs=h*.30;gap=.7;bh=(Hs-2*gap)/3;zbot=zf0-.4;zt=zbot+Hs
 ns=5;fy=Y-.6-bt+.3;sg=.6;sw=(2*fy-(ns-1)*sg)/ns
 for k in range(ns):
  y=-fy+sw/2+k*(sw+sg)
  cube(o,"floor_slat_%d"%k,(L-1.2-2*bt+.6,sw,2.2),(xc,y,zf0+1.1),b,.8)
 for sy in (-1,1):
  cube(o,"floor_batten_%s"%sy,(L-8,3.2,1.6),(xc,sy*(fy-4),zf0-.7),b,.5)
 for k in range(3):
  z=zbot+bh/2+k*(bh+gap)
  for sy in (-1,1):
   cube(o,"side_board_%d_%s"%(k,sy),(L-1.2,bt,bh),(xc,sy*(Y-.6-bt/2),z),b,.8)
  for sx,xe in ((-1,X0),(1,X1)):
   cube(o,"end_board_%d_%s"%(k,sx),(bt,2*(Y-.6-bt)+.4,bh),(xe-sx*(.6+bt/2),0,z),b,.8)
 # corner posts and mid straps (metal), wooden cap rails
 for sx,xe in ((-1,X0),(1,X1)):
  for sy in (-1,1):
   cube(o,"corner_post_%s_%s"%(sx,sy),(3.2,3.2,Hs+2.7),(xe-sx*1.6,sy*(Y-1.6),(zf0-1.5+zt+1.6)/2),t,.6)
 for sy in (-1,1):
  for fx in (-.17,.17):
   cube(o,"side_strap_%s_%s"%(sy,fx),(3,.6,Hs+.6),(xc+fx*L,sy*(Y-.5),zbot+Hs/2-.1),t,.2)
  cube(o,"cap_rail_side_%s"%sy,(L-6,3.0,1.2),(xc,sy*(Y-1.6),zt+.4),cap_wood,.5)
 for sx,xe in ((-1,X0),(1,X1)):
  cube(o,"cap_rail_end_%s"%sx,(3.0,2*Y-6,1.2),(xe-sx*1.6,0,zt+.4),cap_wood,.5)
 # --- drawbar, clevis and pull handle (in front of the tray, never through it)
 xp=w/2-7;zp=zb+2
 cube(o,"drawbar",(xp+2.5-xw[1],4,2.6),((xp+2.5+xw[1])/2,0,zb),t,.5)
 for sy in (-1,1):
  cube(o,"handle_clevis_%s"%sy,(4,.7,5.5),(xp,sy*2.2,zp),t,.3)
 _ycyl(o,"clevis_pin",.8,6.2,(xp,0,zp),t,16,.2)
 gx=w/2-1.8;gz=h-1.8
 line(o,"pull_handle",[(xp,0,zp),(xp+(gx-xp)*.25,0,zp+(gz-zp)*.55),(gx,0,gz)],13,t)
 _ycyl(o,"handle_grip",1.8,16,(gx,0,gz),"rubber_black",24,4)
 return o


def install(register):
 install_form(register,"garden_cart","utility",utility,[110,62,74],"Low garden utility cart with open cargo tray, four wheels and bent push handle",role="storage")
