"""Wall-mounted garden hose reel: back plate, rotating drum, crank and coiled hose.

r19: the reel axis runs out from the wall (Y). A full-height welded steel wall frame with X braces
and a screwed mounting plate carries a gusseted axle boss with a brass water swivel; two spoked steel wheels (tubular rim, flat spokes, hub) sit on a winding
drum; a helically wound green hose (5 layers) ends in a hanging brass nozzle; a front crank arm
carries a spinning rubber grip. Overall extent equals the registered w x d x h bbox.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.tableware import material_variant

# r20: smooth powder-coat (tight colour ramp, near-zero bump) for painted wheel bodies, and a
# smooth semi-gloss PVC hose; the stock grains read as stucco / sandpaper at reel scale.
_POWDER={"lacquer_sage":("#8C9882","#919C87"),"lacquer_cream":("#E6DDCC","#EAE2D2"),"metal_dark":("#45443E","#4A4943")}
def _body_mat(b):
 if b not in _POWDER:return b
 key="hose_reel_powder_r20_"+b
 m=material_variant(b,key,ramp=_POWDER[b],rough=.38,noise_scale=60,noise_detail=0,bump_strength=.02,bump_distance=.00001)
 p=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
 p.inputs["Coat Weight"].default_value=.15;p.inputs["Coat Roughness"].default_value=.3
 return key
def _hose_mat():
 key="hose_reel_pvc_hose_r20"
 m=material_variant("vinyl_charcoal",key,color="#4F6A3A",ramp=("#4C6638","#526D3D"),rough=.27,noise_scale=40,noise_detail=0,bump_strength=.01,bump_distance=.00001)
 p=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
 p.inputs["Coat Weight"].default_value=.35;p.inputs["Coat Roughness"].default_value=.18
 return key

def _ring(o,name,radius,y,cz,tube_mm,mat,n=72):
 pts=[(radius*math.cos(k*math.tau/n),y,cz+radius*math.sin(k*math.tau/n)) for k in range(n)]
 return line(o,name,pts+[pts[0]],tube_mm,mat)

def _ycyl(o,name,radius,y0,y1,x,z,mat,verts=48,bevel=1):
 c=cylinder(o,name,radius,y1-y0,(x,(y0+y1)/2,z),mat,verts,bevel);c.rotation_euler[0]=math.pi/2
 return c

def wall(p):
 o=root("hose_reel_wall");w,d,h=p["width"],p["depth"],p["height"];b,t=_body_mat(p["body"]),p["trim"]
 # r19: the reel no longer spans the full height; a full-size welded steel wall frame carries it,
 # so the frame (not the reel rim) defines the w x h footprint and the reel reads as wall-hung.
 R=min(w,h)*.5-2.0;cz=h*.5;yf,yb=-d/2,d/2
 # Y layout (front = -Y, wall = +Y), scaled from the 27 cm default depth.
 s=d/27.0
 wb=yb-7.0*s            # back wheel plane
 wf=yb-18.5*s           # front wheel plane
 bar=2.5
 # perimeter wall frame of flat steel bar (sides full height; rails tuck between them, offset in Y
 # so no faces are coplanar)
 for sx in (-1,1):
  cube(o,"wall_frame_side_%d"%sx,(bar,1.6,h),(sx*(w/2-bar/2),yb-.8,cz),t,1.5)
 for nm,zz in (("bottom",bar/2),("top",h-bar/2)):
  cube(o,"wall_frame_rail_%s"%nm,(w-2*bar+.4,1.7,bar),(0,yb-.9,zz),t,1.5)
 # X braces from the frame corners into the central mounting plate
 for sx in (-1,1):
  for sz in (-1,1):
   cx,czz=sx*(w/2-bar/2),cz+sz*(h/2-bar/2)
   a=math.atan2(czz-cz,cx);Ls=math.hypot(cx,czz-cz)-.6
   st=cube(o,"wall_frame_brace_%d_%d"%(sx,sz),(Ls,1.4,2.2),(math.cos(a)*Ls/2,yb-.8,cz+math.sin(a)*Ls/2),t,1.2)
   st.rotation_euler[1]=-a
 ps=min(w,h)*.42
 plate0=yb-2.4
 cube(o,"wall_anchor_plate",(ps,yb-plate0,ps),(0,(yb+plate0)/2,cz),t,2)
 # wall screws: frame corners and mounting plate corners
 for sx in (-1,1):
  for sz in (-1,1):
   _ycyl(o,"frame_screw_%d_%d"%(sx,sz),.75,yb-1.75-.35,yb-1.4,sx*(w/2-bar/2),cz+sz*(h/2-bar/2),"stainless",16,.5)
   _ycyl(o,"plate_screw_%d_%d"%(sx,sz),.75,plate0-.35,plate0+.2,sx*ps*.38,cz+sz*ps*.38,"stainless",16,.5)
 # axle boss bearing straight into the back wheel hub, braced by four welded gusset fins
 _ycyl(o,"axle_boss",4.5,wb+1.0,plate0+.2,0,cz,t)
 sc0,sc1=wb+2.1,wb+3.3      # brass rotary water swivel on the boss
 fy0,fy1=sc1,plate0+.15
 for k in range(4):
  a=math.pi/4+k*math.pi/2
  g=cube(o,"axle_gusset_%d"%k,(5.0,fy1-fy0,1.0),(6.5*math.cos(a),(fy0+fy1)/2,cz+6.5*math.sin(a)),t,1.0)
  g.rotation_euler[1]=-a
 _ycyl(o,"water_swivel_collar",5.1,sc0,sc1,0,cz,"brass",48,.8)
 # brass water inlet dropping from the swivel to a downward tap connector (stays inside the frame)
 iy=(sc0+sc1)/2
 line(o,"water_inlet_pipe",[(0,iy,cz-4.9),(0,iy,cz-13.2)],9,"brass")
 cylinder(o,"inlet_tap_connector",1.35,3.2,(0,iy,cz-14.6),"brass",24,.8)
 # spoked steel wheels
 for nm,wy in (("back",wb),("front",wf)):
  _ring(o,"drum_flange_%s_rim"%nm,R-.9,wy,cz,9,b,96)
  _ycyl(o,"drum_flange_%s_hub"%nm,5.5,wy-1.5,wy+1.5,0,cz,b)
  inner,outer=5.0,R-.9
  for k in range(6):
   a=k*math.tau/6+(math.pi/6 if nm=="front" else 0)
   m=(inner+outer)/2
   sp=cube(o,"drum_flange_%s_spoke_%d"%(nm,k),(outer-inner,1.0,2.4),(m*math.cos(a),wy,cz+m*math.sin(a)),b,1.5)
   sp.rotation_euler[1]=-a
 # winding drum between the wheels
 _ycyl(o,"central_winding_core",8.0,wf-.3,wb-.2,0,cz,t,64,1.5)
 # helically wound hose, densely sampled with a small clearance between neighbouring turns and
 # layers (touching/interpenetrating tubes read as lumpy melted rubber), ending at the bottom
 hr=.85;pitch=1.78;step=1.75
 ya,yz=wb-.5-hr-.1,wf+.5+hr+.1         # back-most / front-most hose centre
 turns=(ya-yz)/pitch;layers=max(2,min(5,int((R-4.5-8.0-2*hr)/step)+1));per=96
 total=layers*turns;n=int(total*per)
 a0=-math.pi/2-total*math.tau
 pts=[]
 for i in range(n+1):
  u=i/n*total;L=min(int(u/turns),layers-1);f=u/turns-L
  y=ya+(yz-ya)*f if (layers-1-L)%2==0 else yz+(ya-yz)*f   # last layer ends at the front
  e=0.0
  if f>.85 and L<layers-1:
   q=(f-.85)/.15;e=q*q*(3-2*q)
  r=8.0+hr+.05+L*step+step*e
  ang=a0+u*math.tau
  pts.append((r*math.cos(ang),y,cz+r*math.sin(ang)))
 # inner end dives into the winding core (no exposed cut end at the back wheel)
 lead=[((8.0+hr+.05-k*1.2)*math.cos(a0-k*.3),ya,cz+(8.0+hr+.05-k*1.2)*math.sin(a0-k*.3)) for k in (3,2,1)]
 pts=lead+pts
 x0,y0,z0=pts[-1]
 yt=y0+1.2   # the hanging tail drifts inward so the nozzle clears the front rim
 zd=z0-6.2  # monotone drop from the coil bottom into the nozzle collar
 pts+= [(2.5,y0+.2,z0-zd*.04),(5,y0+.6,z0-zd*.19),(6.8,yt,z0-zd*.42),(7.9,yt,z0-zd*.69),(8.3,yt,6.2)]
 hose=line(o,"coiled_hose",pts,hr*10,_hose_mat())
 hose.data.bevel_resolution=6
 cylinder(o,"hose_nozzle_collar",1.3,2.0,(8.3,yt,5.5),"brass",24,.6)
 cylinder(o,"hose_nozzle_barrel",1.0,3.6,(8.3,yt,2.9),"brass",24,.6)
 cylinder(o,"hose_nozzle_tip",.6,1.0,(8.3,yt,1.1),"brass",16,.3)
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
