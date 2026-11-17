"""Tall cleaning cupboard: framed (shaker) doors, a full-height broom bay shown with its door wide
open (tool rail with clipped broom and mop, bucket, supplies shelf, door-back hook rail) and a
shelved bay behind the closed door."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items.lamp import rod,lathe,_round
from interior_engine.catalog.items._decor import vessel_profile
from interior_engine.catalog.items._casework import panel,carcass,base,bays,GAP,FRONT_T
from interior_engine.catalog.items._night14_contract import install_form

def _bar_pull(o,part,pf,z,L,mat):
 """Vertical bar pull on two posts. pf(v) -> (x,y) at stand-off v cm in front of the door face."""
 a=pf(2.2);r0=pf(-.2);r1=pf(.15);r2=pf(-.05)
 rod(o,part+"_bar",(a[0],a[1],z-L/2),(a[0],a[1],z+L/2),.7,.7,mat,20,.35)
 for i,pz in enumerate((z-L/2+2,z+L/2-2)):
  rod(o,part+"_post_%d"%i,(r0[0],r0[1],pz),(a[0],a[1],pz),.45,.45,mat,16,.1)
  rod(o,part+"_rosette_%d"%i,(r2[0],r2[1],pz),(r1[0],r1[1],pz),.85,.72,mat,20,.08)

def _door_frame(o,P,a):
 """Door-local frame for a leaf hinged at P=(x,y) (front hinge-side corner) and opened by angle a.
 u runs along the leaf from the hinge edge, v is the stand-off in front of the door face
 (v<0 = into / behind the leaf). Returns pt(u,v)->(x,y) and box(part,u0,u1,v0,v1,z0,z1,mat,bevel)."""
 ca,sa=math.cos(a),math.sin(a)
 def pt(u,v):return (P[0]+u*ca-v*sa,P[1]-u*sa-v*ca)
 def box(part,u0,u1,v0,v1,z0,z1,mat,bev=1.2):
  c=pt((u0+u1)/2,(v0+v1)/2)
  ob=panel(o,part,(u1-u0,v1-v0,z1-z0),(c[0],c[1],(z0+z1)/2),mat,bev);ob.rotation_euler[2]=-a
  return ob
 return pt,box

def _shaker_leaf(box,name,dw,z0,z1,mat,fw=6.0):
 """Framed door leaf: recessed 13 mm panel, 6 cm stiles and top / middle / bottom rails 6 mm proud."""
 box(name,.15,dw-.15,-FRONT_T,-.6,z0+.15,z1-.15,mat,1.2)
 box(name+"_stile_0",0,fw,-.7,0,z0,z1,mat,1.4)
 box(name+"_stile_1",dw-fw,dw,-.7,0,z0,z1,mat,1.4)
 zm=(z0+z1)/2
 for i,(a,b) in enumerate(((z0,z0+fw),(zm-fw/2,zm+fw/2),(z1-fw,z1))):
  box(name+"_rail_%d"%i,fw,dw-fw,-.7,0,a,b,mat,1.4)

def broom(p):
 o=root("cleaning_closet_broom");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 # Shared casework carcass on an oak plinth. Left bay = full-height broom bay with a supplies
 # shelf above; right bay = shelves behind the closed door. r8: the broom-bay door stands wide
 # open (85 deg) so the fitted interior is what the catalogue view shows.
 plinth=8.0
 edges,div=bays(w,2)
 (lx0,lx1),(rx0,rx1)=edges
 zs=[plinth+1.8+k*(h-2.4-plinth-1.8)/5 for k in range(1,5)]
 zsh=h*.82
 shelves=[(rx0,rx1,z) for z in zs]+[(lx0,lx1,zsh)]
 zi0,zi1,yf=carcass(o,w,d,plinth,h,b,div,shelves)
 base(o,w,d,plinth,"plinth",b)
 dw=lx1-lx0-2*GAP;dz0=zi0+GAP;dz1=zi1-GAP;cz=(zi0+zi1)/2;L=32.0;hz=h*.52
 # closed right door (hinged on the right, pull on its free left stile)
 rpt,rbox=_door_frame(o,(rx0+GAP,yf),0.0)
 _shaker_leaf(rbox,"right_door",rx1-rx0-2*GAP,dz0,dz1,b)
 _bar_pull(o,"door_handle",lambda v:rpt(3.0,v),hz,L,t)
 # open left door: pivots about its front hinge-side corner
 a=math.radians(85)
 pt,box=_door_frame(o,(lx0+GAP,yf),a)
 _shaker_leaf(box,"left_door_ajar",dw,dz0,dz1,b)
 _bar_pull(o,"left_door_handle",lambda v:pt(dw-3.0,v),hz,L,t)
 for i,z in enumerate((zi0+14,cz,zi1-14)):
  cube(o,"hinge_plate_%d"%i,(.5,5.5,3.4),(lx0+.2,yf+5.2,z),"stainless",.8)
  q=pt(2.6,-FRONT_T-.1)
  cup=cylinder(o,"hinge_cup_%d"%i,1.75,.5,(q[0],q[1],z),"stainless",32,.6)
  cup.rotation_euler=(math.pi/2,0,-a)
  q2=pt(2.6,-FRONT_T-.4)
  line(o,"hinge_arm_%d"%i,[(q2[0],q2[1],z),(lx0+2.7,yf+.8,z),(lx0+.9,yf+4.6,z)],5,"stainless")
 # door-back hook rail with a dustpan and a cloth
 zp=h*.7;vi=-FRONT_T
 box("door_hook_rail",5,dw-5,vi-1.1,vi+.1,zp-1.8,zp+1.8,t,1.0)
 pegs=(9.0,dw/2,dw-9.0)
 for i,u in enumerate(pegs):
  p0=pt(u,vi-1.0);p1=pt(u,vi-4.6)
  rod(o,"door_hook_%d"%i,(p0[0],p0[1],zp),(p1[0],p1[1],zp+.5),.45,.55,t,16,.2)
 u=pegs[0]
 box("dustpan_handle",u-1.3,u+1.3,vi-3.6,vi-2.2,zp-12.4,zp+1.3,"oak",3)
 box("dustpan_back",u-7.5,u+7.5,vi-.75,vi-.25,zp-25.9,zp-12.1,"vinyl_charcoal",1.5)
 box("dustpan_top",u-7.5,u+7.5,vi-4.3,vi-.3,zp-12.7,zp-12.1,"vinyl_charcoal",1.5)
 for i,s in enumerate((-1,1)):
  box("dustpan_cheek_%d"%i,u+s*7.5-.3,u+s*7.5+.3,vi-4.4,vi-.2,zp-26,zp-12,"vinyl_charcoal",1.5)
 u=pegs[2]
 box("hanging_cloth",u-5.5,u+5.5,vi-3.3,vi-2.3,zp-24,zp+1.2,"cotton",3.5)
 # ---- broom bay: tool rail on the back wall, broom and mop clipped to it, standing on the floor
 bc=(lx0+lx1)/2;yback=d/2-.8;zr=h*.6;ys=yback-5.6
 cube(o,"tool_rail",(lx1-lx0-5,3.0,4.4),(bc,yback-1.4,zr),t,2)
 bx,mx=bc-5.5,bc+11.0
 for i,x in enumerate((bx,mx)):
  for j,s in enumerate((-1,1)):
   rod(o,"tool_clip_%d_%d"%(i,j),(x+s*1.75,yback-2.7,zr),(x+s*1.75,ys-1.7,zr),.42,.42,"stainless",16,.2)
 cube(o,"broom_head_0",(21,4.6,7.2),(bx,ys,zi0+3.6),"jute_rug",1.5)
 cube(o,"broom_block_0",(21.6,5.2,3.4),(bx,ys,zi0+8.7),"oak",3)
 line(o,"broom_shaft_0",[(bx,ys,zi0+9.5),(bx,ys,h*.78)],12,"oak")
 mop=lathe(o,"broom_head_1",_round([(0,0),(3.6,.2),(5.0,5.5),(4.6,13),(2.6,19),(1.7,22.5),(0,22.5)],1.2),"cotton",40)
 mop.location=(mx/100,ys/100,(zi0+1.0)/100)
 cylinder(o,"mop_joint_1",1.8,3.4,(mx,ys,zi0+24.4),t,24,1.5)
 line(o,"broom_shaft_1",[(mx,ys,zi0+23),(mx,ys,h*.76)],11,"stainless")
 # galvanised bucket with a folded-down bail handle at the front of the bay
 kx,ky,kz=bc,yf+17.0,zi0
 pail=lathe(o,"bucket",vessel_profile([(8.5,0),(8.7,.6),(8.85,1.6),(11.3,20.5),(11.5,22)],.35,.8),"metal_light",48)
 pail.location=(kx/100,ky/100,kz/100)
 R=11.6;ph=math.radians(15)
 arc=[(kx+R*math.cos(q),ky-R*math.sin(q)*math.cos(ph),kz+20.5-R*math.sin(q)*math.sin(ph)) for q in [math.pi*k/24 for k in range(25)]]
 line(o,"bucket_handle",arc,2.5,"stainless")
 for i,s in enumerate((-1,1)):
  rod(o,"bucket_ear_%d"%i,(kx+s*11.0,ky,kz+20.5),(kx+s*12.0,ky,kz+20.5),.55,.55,"stainless",16,.15)
 # supplies on the shelf above the tools
 bottle=_round([(0,0),(3.6,0),(3.8,.5),(3.8,13.5),(3.0,16.5),(1.5,17.8),(1.5,20),(0,20)],.5)
 for i,(x,y,mat) in enumerate(((bc-10.0,yf+13.0,"ceramic_white"),(bc-1.5,yf+15.0,"ceramic_bisque"))):
  bt=lathe(o,"supply_bottle_%d"%i,bottle,mat,40);bt.location=(x/100,y/100,zsh/100)
  cylinder(o,"supply_cap_%d"%i,1.8,2.6,(x,y,zsh+21.0),t,24,1.0)
 for i,mat in enumerate(("cotton","linen","cotton")):
  cube(o,"folded_cloth_%d"%i,(11,14,2.0),(bc+9.5,yf+12.0,zsh+1.0+i*1.9),mat,6)
 return o
def install(register):install_form(register,"cleaning_closet","broom",broom,(72,50,188),"Tall cleaning cupboard with visible broom bay, internal shelves and two hinged door leaves")
