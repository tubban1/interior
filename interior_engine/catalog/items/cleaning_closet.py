"""Tall cleaning cupboard with shelves, tall broom bay and partially open doors."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items.lamp import rod
from interior_engine.catalog.items._casework import panel,carcass,base,bays,GAP,FRONT_T
from interior_engine.catalog.items._night14_contract import install_form

def _bar_pull(o,part,pf,z,L,mat):
 """Vertical bar pull on two posts. pf(v) -> (x,y) at stand-off v cm in front of the door face."""
 a=pf(2.2);r0=pf(-.2);r1=pf(.15);r2=pf(-.05)
 rod(o,part+"_bar",(a[0],a[1],z-L/2),(a[0],a[1],z+L/2),.7,.7,mat,20,.35)
 for i,pz in enumerate((z-L/2+2,z+L/2-2)):
  rod(o,part+"_post_%d"%i,(r0[0],r0[1],pz),(a[0],a[1],pz),.45,.45,mat,16,.1)
  rod(o,part+"_rosette_%d"%i,(r2[0],r2[1],pz),(r1[0],r1[1],pz),.85,.72,mat,20,.08)

def broom(p):
 o=root("cleaning_closet_broom");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 # 2026-11-17 r6 review: rebuilt on the shared casework carcass (oak plinth, inset doors with
 # 3 mm reveals). Left bay is the full-height broom bay; right bay holds shelves. The ajar left
 # door now swings on its hinge edge and is carried by three visible hinges; both doors have
 # 32 cm bar pulls; the broom and mop are full-size and stand on the carcass bottom.
 plinth=8.0
 edges,div=bays(w,2)
 (lx0,lx1),(rx0,rx1)=edges
 zs=[plinth+1.8+k*(h-2.4-plinth-1.8)/5 for k in range(1,5)]
 shelves=[(rx0,rx1,z) for z in zs]+[(lx0,lx1,h*.82)]
 zi0,zi1,yf=carcass(o,w,d,plinth,h,b,div,shelves)
 base(o,w,d,plinth,"plinth",b)
 dw=lx1-lx0-2*GAP;dh=zi1-zi0-2*GAP;cz=(zi0+zi1)/2;L=32.0;hz=h*.52
 # closed right door
 panel(o,"right_door",(rx1-rx0-2*GAP,FRONT_T,dh),((rx0+rx1)/2,yf+FRONT_T/2,cz),b,1.6)
 _bar_pull(o,"door_handle",lambda v:(rx0+GAP+4.0,yf-v),hz,L,t)
 # ajar left door: pivots about its front hinge-side corner P, opened outward by a
 a=.5;ca,sa=math.cos(a),math.sin(a);P=(lx0+GAP,yf)
 def pt(u,v):  # u along the door from the hinge edge, v in front of the door face
  return (P[0]+u*ca-v*sa,P[1]-u*sa-v*ca)
 c=pt(dw/2,-FRONT_T/2)
 left=panel(o,"left_door_ajar",(dw,FRONT_T,dh),(c[0],c[1],cz),b,1.6);left.rotation_euler[2]=-a
 _bar_pull(o,"left_door_handle",lambda v:pt(dw-4.0,v),hz,L,t)
 for i,z in enumerate((zi0+14,cz,zi1-14)):
  cube(o,"hinge_plate_%d"%i,(.5,5.5,3.4),(lx0+.2,yf+5.2,z),"stainless",.8)
  q=pt(2.6,-FRONT_T-.1)
  cup=cylinder(o,"hinge_cup_%d"%i,1.75,.5,(q[0],q[1],z),"stainless",32,.6)
  cup.rotation_euler=(math.pi/2,0,-a)
  q2=pt(2.6,-FRONT_T-.4)
  line(o,"hinge_arm_%d"%i,[(q2[0],q2[1],z),(lx0+1.3,yf+2.6,z),(lx0+.65,yf+4.6,z)],5,"stainless")
 # cleaning tools standing on the carcass bottom (top face at zi0) in the left bay
 bc=(lx0+lx1)/2;yback=d/2-.8
 bx,by=bc-4.5,yback-5.5
 cube(o,"broom_head_0",(22,4.6,7.2),(bx,by,zi0+3.6),"jute_rug",1.5)
 cube(o,"broom_block_0",(23,5.2,3.4),(bx,by,zi0+8.7),"oak",3)
 line(o,"broom_shaft_0",[(bx,by,zi0+9.5),(bx,by,h*.78)],12,"oak")
 mx,my=bc+4.5,yback-17
 cube(o,"broom_head_1",(22,10,1.6),(mx,my,zi0+.8),"cotton",3)
 cube(o,"mop_plate_1",(21,9,1.4),(mx,my,zi0+2.2),t,2)
 cylinder(o,"mop_joint_1",1.5,3.2,(mx,my,zi0+4.3),t,24,1.5)
 line(o,"broom_shaft_1",[(mx,my,zi0+5),(mx,my,h*.75)],11,"stainless")
 return o
def install(register):install_form(register,"cleaning_closet","broom",broom,(72,50,188),"Tall cleaning cupboard with visible broom bay, internal shelves and two hinged door leaves")
