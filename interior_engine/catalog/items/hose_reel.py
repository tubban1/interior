"""Wall-mounted garden hose reel: back plate, rotating drum, crank and coiled hose.

r19: the reel axis runs out from the wall (Y). A full-height welded steel wall frame with X braces
and a screwed mounting plate carries a gusseted axle boss with a brass water swivel; two spoked steel wheels (tubular rim, flat spokes, hub) sit on a winding
drum; a helically wound green hose (5 layers) ends in a hanging brass nozzle; a front crank arm
carries a spinning rubber grip. Overall extent equals the registered w x d x h bbox.
r21: the hose pays off over the front rim and its nozzle is parked in a rim clip; the outer layer
is a loose partial layer with an open helical lead; riveted, orange-peel powder-coated wheels.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.tableware import material_variant

# r21: satin powder coat with a fine orange-peel bump and a soft mottled colour ramp (r20's
# near-zero bump read as flat placeholder paint; the stock grain read as stucco at reel scale).
_POWDER={"lacquer_sage":("#828E77","#9BA690"),"lacquer_cream":("#E2D8C6","#EEE6D7"),"metal_dark":("#403F3A","#4F4E48")}
def _body_mat(b):
 if b not in _POWDER:return b
 key="hose_reel_powder_r21_"+b
 m=material_variant(b,key,ramp=_POWDER[b],rough=.4,noise_scale=300,noise_detail=3,bump_strength=.22)
 p=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
 p.inputs["Coat Weight"].default_value=.2;p.inputs["Coat Roughness"].default_value=.28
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

def _catmull(ext,per=12):
 out=[]
 for k in range(1,len(ext)-2):
  p0,p1,p2,p3=ext[k-1],ext[k],ext[k+1],ext[k+2]
  for j in range(1,per+1):
   t=j/per;t2=t*t;t3=t2*t
   out.append(tuple(.5*(2*p1[c]+(-p0[c]+p2[c])*t+(2*p0[c]-5*p1[c]+4*p2[c]-p3[c])*t2+(-p0[c]+3*p1[c]-3*p2[c]+p3[c])*t3) for c in range(3)))
 return out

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
   # r21: riveted spoke-to-rim and spoke-to-hub joints on the outer face of each wheel
   ry0,ry1=(wy-.75,wy-.45) if nm=="front" else (wy+.45,wy+.75)
   for rk,rad in (("rim",outer-1.8),("hub",inner+1.6)):
    _ycyl(o,"drum_flange_%s_rivet_%s_%d"%(nm,rk,k),.42,ry0,ry1,rad*math.cos(a),cz+rad*math.sin(a),"stainless",12,.3)
 # winding drum between the wheels
 _ycyl(o,"central_winding_core",8.0,wf-.3,wb-.2,0,cz,t,64,1.5)
 # r21: helically wound hose. Full layers reverse direction at the flanges and climb onto the next
 # layer over most of a turn (visible crossover); the outer layer is a loose partial layer with an
 # open 2.5 cm lead, so the helix and the step down to the layer beneath read clearly. The hose
 # pays off the top of the coil on a taut tangent, bends forward OVER the front flange rim, hangs
 # down in front of it and its nozzle is parked in a spring clip on the rim (well above the floor).
 hr=.85;pitch=1.78;step=1.75;per=96;r0=8.0+hr+.05
 ya,yz=wb-.5-hr-.1,wf+.5+hr+.1         # back-most / front-most hose centre
 layers=max(2,min(5,int((R-4.5-8.0-2*hr)/step)+1));full=layers-1
 tf=(ya-yz)/pitch;pitch_o=2.5;to=max(.8,min(2.6,(ya-yz-1.5)/pitch_o))
 a_e=math.radians(81)                 # coil end = tangent point of the pay-off line
 total=full*tf+to;a0=a_e+total*math.tau  # winding runs clockwise in the front view
 pts=[];u0=0.0
 for L in range(full):
  fwd=(full-1-L)%2==0                 # the last full layer finishes at the back flange
  y_s,y_t=(yz,ya) if fwd else (ya,yz)
  n=int(tf*per)
  for i in range(n):
   f=i/n;u=u0+f*tf;rem=(1-f)*tf
   e=0.0
   if rem<.75:
    q=1-rem/.75;e=q*q*(3-2*q)
   r=r0+L*step+step*e;ang=a0-u*math.tau
   pts.append((r*math.cos(ang),y_s+(y_t-y_s)*f,cz+r*math.sin(ang)))
  u0+=tf
 n=int(to*per);r=r0+full*step
 for i in range(n+1):
  f=i/n;ang=a0-(u0+f*to)*math.tau
  pts.append((r*math.cos(ang),ya-pitch_o*to*f,cz+r*math.sin(ang)))
 x_e,y_e,z_e=pts[-1]
 # inner end: dives into a brass barb fitting on the core (water path from the hollow axle)
 l0y=pts[0][1]
 lead=[((r0-k*1.0)*math.cos(a0+k*.12),l0y,cz+(r0-k*1.0)*math.sin(a0+k*.12)) for k in (2,1)]
 pts=lead+pts
 fa=a0+.12
 fit=cylinder(o,"drum_outlet_fitting",1.15,1.8,(8.3*math.cos(fa),l0y,cz+8.3*math.sin(fa)),"brass",24,.5)
 fit.rotation_euler[1]=math.atan2(math.cos(fa),math.sin(fa))
 # pay-off tail: Catmull-Rom through control points; over-rim points keep r >= 23.2 so the
 # hose clears the 22.0 cm outer edge of the front rim while it crosses the rim plane
 def P(rr,deg,y):return (rr*math.cos(math.radians(deg)),y,cz+rr*math.sin(math.radians(deg)))
 yh=wf-2.0                            # hanging run plane, in front of the front rim
 Px,Py,Pz=P(23.3,38,-2.2)
 # v2: one wide bend over the rim (no corner control point where the pay-off line meets it)
 xs=[(x_e,y_e,z_e),((x_e+Px)/2,(y_e+Py)/2,(z_e+Pz)/2),P(23.7,33,-3.0),P(23.4,22,yh)]
 E=(18.0,yh,cz-14.0)
 xs+=[(22.25,yh,cz+2.5),(22.3,yh,cz-3.5),(21.2,yh,cz-8.8),(19.4,yh,cz-12.3),E]
 dx,dz=E[0]-19.4,E[2]-(cz-12.3);dl=math.hypot(dx,dz);dx,dz=dx/dl,dz/dl
 pts+=_catmull([pts[-2]]+xs+[(E[0]+dx,yh,E[2]+dz)])
 hose=line(o,"coiled_hose",pts,hr*10,_hose_mat())
 hose.data.bevel_resolution=6
 # nozzle parked along the rim: brass coupling, rubber-armoured body, brass bezel and spray tip
 beta=math.atan2(dx,dz)
 def along(nm,rad,s0,s1,mat,vv=24,bv=.6):
  sm=(s0+s1)/2
  c=cylinder(o,nm,rad,s1-s0,(E[0]+dx*sm,yh,E[2]+dz*sm),mat,vv,bv);c.rotation_euler[1]=beta
  return c
 along("hose_nozzle_coupling",1.2,-.3,1.9,"brass")
 along("hose_nozzle_body",1.05,1.8,6.4,"rubber_black",24,1.5)
 along("hose_nozzle_bezel",.95,6.3,7.0,"brass",24,.4)
 along("hose_nozzle_tip",.62,6.9,8.0,"brass",16,.3)
 # spring clip: ring around the nozzle body plus a strap welded to the front rim
 cs=4.1;cx,czc=E[0]+dx*cs,E[2]+dz*cs
 vx,vz=dz,-dx
 ring=[(cx+1.25*math.sin(tt)*vx,yh+1.25*math.cos(tt),czc+1.25*math.sin(tt)*vz) for tt in (k*math.tau/32 for k in range(32))]
 line(o,"nozzle_clip_ring",ring+[ring[0]],2.8,"stainless")
 ra=math.atan2(czc-cz,cx);rr=R-.9
 line(o,"nozzle_clip_strap",[(rr*math.cos(ra),wf-.3,cz+rr*math.sin(ra)),(cx,yh+1.1,czc)],4.0,"stainless")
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
