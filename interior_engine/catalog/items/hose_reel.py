"""Wall-mounted garden hose reel: back plate, rotating drum, crank and coiled hose.

r18 rebuild: the reel axis runs out from the wall (Y). A screwed wall plate carries a cross
bracket and axle boss; two spoked steel wheels (tubular rim, flat spokes, hub) sit on a winding
drum; a helically wound green hose (5 layers) ends in a hanging brass nozzle; a front crank arm
carries a spinning rubber grip. Overall extent equals the registered w x d x h bbox.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form

def _ring(o,name,radius,y,cz,tube_mm,mat,n=72):
 pts=[(radius*math.cos(k*math.tau/n),y,cz+radius*math.sin(k*math.tau/n)) for k in range(n)]
 return line(o,name,pts+[pts[0]],tube_mm,mat)

def _ycyl(o,name,radius,y0,y1,x,z,mat,verts=48,bevel=1):
 c=cylinder(o,name,radius,y1-y0,(x,(y0+y1)/2,z),mat,verts,bevel);c.rotation_euler[0]=math.pi/2
 return c

def wall(p):
 o=root("hose_reel_wall");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 R=min(w,h)*.5;cz=h*.5;yf,yb=-d/2,d/2
 # Y layout (front = -Y, wall = +Y), scaled from the 27 cm default depth.
 s=d/27.0
 plate0=yb-1.4*s
 boss0=yb-6.1*s
 wb=yb-7.0*s            # back wheel plane
 wf=yb-18.5*s           # front wheel plane
 # wall plate with four screw heads
 cube(o,"wall_anchor_plate",(w*.42,yb-plate0,h*.92),(0,(yb+plate0)/2,cz),t,2)
 for sx in (-1,1):
  for sz in (-1,1):
   _ycyl(o,"plate_screw_%d_%d"%(sx,sz),.75,plate0-.35,plate0+.2,sx*w*.15,cz+sz*h*.4,"stainless",16,.5)
 # cross bracket + axle boss joining the plate to the reel hub
 by0=boss0;by1=plate0+.15
 cube(o,"bracket_arm",(3.2,by1-by0,h*.7),(0,(by0+by1)/2,cz),t,1.5)
 cube(o,"bracket_cross_arm",(w*.38,by1-by0,3.2),(0,(by0+by1)/2,cz),t,1.5)
 _ycyl(o,"axle_boss",4.5,boss0-.4,plate0+.2,0,cz,t)
 # brass water inlet leaving the boss, with a tap connector
 iy=(boss0+plate0)/2
 line(o,"water_inlet_pipe",[(-2.8,iy,cz-2.8),(-8.5,iy,cz-8.5),(-9.5,iy,cz-10),(-9.8,iy,cz-12.6)],9,"brass")
 cylinder(o,"inlet_tap_connector",1.35,3.2,(-9.8,iy,cz-13.8),"brass",24,.8)
 # spoked steel wheels
 for nm,wy in (("back",wb),("front",wf)):
  _ring(o,"drum_flange_%s_rim"%nm,R-.9,wy,cz,9,b)
  _ycyl(o,"drum_flange_%s_hub"%nm,5.5,wy-1.5,wy+1.5,0,cz,b)
  inner,outer=5.0,R-.9
  for k in range(6):
   a=k*math.tau/6+(math.pi/6 if nm=="front" else 0)
   m=(inner+outer)/2
   sp=cube(o,"drum_flange_%s_spoke_%d"%(nm,k),(outer-inner,1.0,2.4),(m*math.cos(a),wy,cz+m*math.sin(a)),b,1.5)
   sp.rotation_euler[1]=-a
 # winding drum between the wheels
 _ycyl(o,"central_winding_core",8.0,wf-.3,wb-.2,0,cz,t,64,1.5)
 # helically wound hose (5 layers at default), ping-ponging between the wheels, ending at the bottom
 hr=.85;pitch=1.7
 ya,yz=wb-.5-hr-.1,wf+.5+hr+.1         # back-most / front-most hose centre
 # outer layer stays high enough that the hanging tail only falls into the nozzle (no fold)
 turns=(ya-yz)/pitch;layers=max(2,min(5,int((cz-8.7-8.0-hr)/1.6)+1));per=28
 total=layers*turns;n=int(total*per)
 a0=-math.pi/2-total*math.tau
 pts=[]
 for i in range(n+1):
  u=i/n*total;L=min(int(u/turns),layers-1);f=u/turns-L
  y=ya+(yz-ya)*f if (layers-1-L)%2==0 else yz+(ya-yz)*f   # last layer ends at the front
  r=8.0+hr+L*1.6+(1.6*(f-.9)/.1 if f>.9 and L<layers-1 else 0)
  ang=a0+u*math.tau
  pts.append((r*math.cos(ang),y,cz+r*math.sin(ang)))
 x0,y0,z0=pts[-1]
 yt=y0+1.2   # the hanging tail drifts inward so the nozzle clears the front rim
 zd=z0-6.2  # monotone drop from the coil bottom into the nozzle collar
 pts+= [(2.5,y0+.2,z0-zd*.04),(5,y0+.6,z0-zd*.19),(6.8,yt,z0-zd*.42),(7.9,yt,z0-zd*.69),(8.3,yt,6.2)]
 line(o,"coiled_hose",pts,hr*10,"leaf_green")
 cylinder(o,"hose_nozzle_collar",1.3,2.0,(8.3,yt,5.5),"brass",24,.6)
 cylinder(o,"hose_nozzle_barrel",1.0,3.6,(8.3,yt,2.8),"brass",24,.6)
 cylinder(o,"hose_nozzle_tip",.6,1.2,(8.3,yt,.6),"brass",16,.3)
 # crank: hub cap, flat arm, spindle and rubber grip
 cap1=wf-1.0;cap0=cap1-2.5
 _ycyl(o,"crank_hub_cap",3.5,cap0,cap1,0,cz,t)
 ca=math.radians(35);L=13.0
 arm=cube(o,"crank_arm",(L+4,1.0,2.8),((L/2)*math.cos(ca),cap0-.4,cz+(L/2)*math.sin(ca)),t,1.5)
 arm.rotation_euler[1]=-ca
 gx,gz=L*math.cos(ca),cz+L*math.sin(ca)
 _ycyl(o,"crank_spindle",.6,cap0-2.0,cap0+.1,gx,gz,"stainless",16,.3)
 _ycyl(o,"crank_grip",1.5,yf,cap0-1.0,gx,gz,"rubber_black",24,2)
 return o
def install(register):install_form(register,"hose_reel","wall",wall,(48,27,48),"Wall-anchored circular hose reel with structural drum flanges, winding core, hose and offset crank",mount="wall",role="equipment")
