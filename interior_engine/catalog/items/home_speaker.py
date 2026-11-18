"""Floorstanding loudspeaker: slim radiused cabinet on an outrigger plinth with spikes, inset front
baffle with a dome tweeter and two cone woofers (frame, rubber roll surround, cone, dust cap), and a
rear flared bass port with a binding-post terminal plate."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line,tapered_leg
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items._night14_contract import install_form

def _revolve(o,part,prof,cx,cz,mat,seg=64,smooth=True):
 """Solid of revolution about the y axis through (cx,cz). prof = [(r,y),...] in cm: either a closed
 loop (all r>0) or an open profile whose first and last points lie on the axis (r=0)."""
 axis=prof[0][0]==0 and prof[-1][0]==0
 V=[];rows=[]
 for r,y in prof:
  if r==0:rows.append(len(V));V.append((cx,y,cz));continue
  rows.append([len(V)+k for k in range(seg)])
  for k in range(seg):
   a=math.tau*k/seg;V.append((cx+r*math.cos(a),y,cz+r*math.sin(a)))
 F=[];pairs=list(zip(rows,rows[1:]))+([] if axis else [(rows[-1],rows[0])])
 for A,B in pairs:
  for k in range(seg):
   k1=(k+1)%seg
   if isinstance(A,int):F.append((A,B[k1],B[k]))
   elif isinstance(B,int):F.append((A[k],A[k1],B))
   else:F.append((A[k],A[k1],B[k1],B[k]))
 # orient outward: signed volume must be positive
 vol=0.0
 for f in F:
  for i in range(1,len(f)-1):
   a,b,c=V[f[0]],V[f[i]],V[f[i+1]]
   vol+=a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
 if vol<0:F=[tuple(reversed(f)) for f in F]
 return mesh_object(o,part,V,F,[mat],smooth=smooth)

def _ring(y,cx,cz,r,n=48):
 pts=[(cx+r*math.cos(math.tau*k/n),y,cz+r*math.sin(math.tau*k/n)) for k in range(n)]
 return pts+[pts[0]]

def floor(p):
 # 2026-11-17 repair r10: rebuilt from the reviewer's notes. Slim 0.8*width cabinet with 1.2 cm
 # radiused edges on a full-footprint plinth with four spikes (no gap); the dark baffle is let into
 # the front with an even border; drivers have real frames, roll surrounds, concave cones and dust
 # caps; the back carries a flared port and terminals. Outer size = width x depth x height.
 o=root("home_speaker_floor");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cw=w*.8;yF=-d/2+4.0;yB=d/2-2.0;z0=3.9
 cube(o,"plinth",(w,d,2.4),(0,0,2.8),t,4)
 for sx in (-1,1):
  for sy in (-1,1):
   tapered_leg(o,"floor_spike_%d_%d"%(sx>0,sy>0),2.6,.5,1.8,(sx*(w/2-2.5),sy*(d/2-2.5),.9),t)
 cube(o,"acoustic_tower_cabinet",(cw,yB-yF,h-z0),(0,(yF+yB)/2,(z0+h)/2),b,12)
 yf=yF-.2                                        # baffle front face
 cube(o,"front_baffle",(cw-2,1.2,h-z0-2),(0,yF+.4,(z0+h)/2),"vinyl_charcoal",3)
 Ro=min(9.0,(cw-2)/2-1.5)
 for j,zc in enumerate((h-32,h-52)):
  _revolve(o,"woofer_frame_%d"%j,[(Ro-1.5,yf+.3),(Ro-1.5,yf-1.8),(Ro-.6,yf-1.8),(Ro,yf-1.2),(Ro,yf+.3)],0,zc,t,64,False)
  Rs=Ro-2.0
  line(o,"woofer_surround_%d"%j,_ring(yf-1.7,0,zc,Rs),5.5,"rubber_black")
  Rc=Rs-.4
  _revolve(o,"woofer_cone_%d"%j,[(0,yf-.6),(Rc,yf-1.8),(Rc,yf-1.5),(0,yf-.3)],0,zc,"metal_light")
  _revolve(o,"woofer_dust_cap_%d"%j,[(0,yf-1.6),(1.3,yf-1.45),(2.0,yf-1.0),(2.2,yf-.55),(0,yf-.55)],0,zc,"rubber_black")
 zt=h-14
 c=cylinder(o,"tweeter_faceplate",4.5,1.0,(0,yf-.3,zt),t,48,.5);c.rotation_euler[0]=math.pi/2
 line(o,"tweeter_surround",_ring(yf-.85,0,zt,1.6,32),2,"rubber_black")
 _revolve(o,"tweeter_dome",[(0,yf-1.9),(.9,yf-1.7),(1.3,yf-1.25),(1.4,yf-.7),(0,yf-.7)],0,zt,"metal_light")
 # rear: flared bass-reflex port and terminal plate with two binding posts
 zp=h*.2+.4
 _revolve(o,"rear_port_flare",[(2.6,yB-.3),(2.6,yB+.5),(3.1,yB+.7),(3.8,yB+.7),(3.8,yB-.3)],0,zp,"rubber_black",48,False)
 c=cylinder(o,"rear_port_throat",2.65,.3,(0,yB+.05,zp),"rubber_black",48,0);c.rotation_euler[0]=math.pi/2
 cube(o,"terminal_plate",(7,.6,10),(0,yB+.2,zp-10),"metal_dark",1)
 for s in (-1,1):
  c=cylinder(o,"binding_post_%d"%(s>0),.8,1.6,(s*1.8,yB+1.2,zp-8),"brass",24,.3);c.rotation_euler[0]=math.pi/2
 return o
def install(register):install_form(register,"home_speaker","floor",floor,(30,35,108),"Floorstanding three-driver acoustic loudspeaker with distinct drivers, reflex port and isolation feet",role="equipment")
