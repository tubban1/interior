"""Baby highchair: moulded seat shell (pan, back, side arms) with padded inserts and a harness, a
removable tray clipped onto the arms, a footrest at child height and four splayed steel legs braced
by stretchers, on rubber feet."""
import math
import bpy, bmesh
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line,attach
from interior_engine.materials.pbr import create


def _band(o,part,p0,p1,width,thick,mat,side=(1,0,0)):
 """Flat webbing strap (real thickness) from p0 to p1 (cm); width runs along `side` projected
 square to the strap direction."""
 d=[p1[i]-p0[i] for i in range(3)];L=math.sqrt(sum(c*c for c in d));d=[c/L for c in d]
 k=sum(side[i]*d[i] for i in range(3));a=[side[i]-k*d[i] for i in range(3)]
 la=math.sqrt(sum(c*c for c in a));a=[c/la for c in a]
 n=[d[1]*a[2]-d[2]*a[1],d[2]*a[0]-d[0]*a[2],d[0]*a[1]-d[1]*a[0]]
 V=[]
 for P in (p0,p1):
  for sa in (-1,1):
   for sn in (-1,1):
    V.append(tuple((P[i]+sa*a[i]*width/2+sn*n[i]*thick/2)/100 for i in range(3)))
 F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
 me=bpy.data.meshes.new(part);me.from_pydata(V,[],F);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
 attach(ob,o,part);me.materials.append(create(mat))
 return ob
from interior_engine.catalog.items._night14_contract import install_form

def baby(p):
 # 2026-11-17 repair r10: rebuilt from the reviewer's notes. The tray sits ON the arm tops in front
 # of the child (clips grip the arms), arms are solid shell walls joined to the pan and back, the
 # seat has padded inserts and a 3-point harness, the footrest is fixed to the front legs 24 cm
 # under the seat, and the legs are braced by side and rear stretchers. Outer size = w x d x h.
 o=root("highchair_baby")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 pad="linen_oat";strap="woven_binding_ink"
 zs=h*.62                                   # seat pan top
 # seat shell
 soft(o,"raised_seat",(38,32,4),(0,0,zs-2),b,1.5)
 soft(o,"backrest",(37.6,4.4,h-(zs-3.5)),(0,13.6,(zs-3.5+h)/2),b,1.5)
 for s in (-1,1):
  soft(o,"side_arm_%d"%(s>0),(3.8,27.2,11.5),(s*16.9,-2.0,zs+5.25),b,1.2)
 # padded inserts and harness
 soft(o,"seat_pad",(29,26,2),(0,-2.5,zs+.8),pad,.8)
 soft(o,"back_pad",(29,2,26),(0,10.6,zs+15),pad,.8)
 # 2026-11-18 r12: 5-point harness of real webbing lying on the pads (no strap in mid-air):
 # shoulder straps run down the back pad and along the seat, lap straps come from the hip slots,
 # the crotch strap from its slot; all meet in a moulded buckle with a red release button.
 zp=zs+1.95                                  # strap centre on the seat pad top (pad top zs+1.8)
 for s in (-1,1):
  q=(s>0)
  _band(o,"shoulder_strap_%d"%q,(s*5.5,9.42,zs+24),(s*5.5,9.42,zs+2.0),2.4,.4,strap)
  _band(o,"shoulder_strap_seat_%d"%q,(s*5.5,9.6,zp),(s*2.2,-5.0,zp),2.4,.4,strap)
  _band(o,"lap_belt_%d"%q,(s*13.0,7.0,zp),(s*2.6,-6.2,zp),2.4,.4,strap)
  cube(o,"strap_slot_%d"%q,(3.2,.5,1.2),(s*5.5,9.5,zs+24.4),"rubber_black",.15)
  cube(o,"buckle_tongue_%d"%q,(2.2,2.2,.5),(s*2.0,-5.6,zs+2.2),"stainless",.15)
 _band(o,"crotch_strap",(0,-12.5,zp),(0,-8.0,zp),2.4,.4,strap)
 cube(o,"harness_buckle",(5.6,4.6,1.6),(0,-7.2,zs+2.6),"rubber_black",.5)
 cylinder(o,"buckle_release_button",1.3,.7,(0,-7.2,zs+3.55),"berry_red",24,.2)
 # moulded tray: sage tray body with a front lip, cream dishwasher insert, cup recess ring and
 # two tray rails that slide along the outside of the side arms and lock with push buttons
 zt=zs+11.0
 cube(o,"feeding_tray",(46,20.4,3.0),(0,-20.75,zt+1.3),b,1.0)
 cube(o,"tray_front_lip",(46,2.4,6.0),(0,-29.75,zt+.3),b,1.0)
 cube(o,"tray_insert",(41,16,.8),(0,-20.3,zt+3.0),"lacquer_cream",.3)
 line(o,"tray_rim",[(-21,-28.4,zt+3.4),(21,-28.4,zt+3.4),(21,-12.2,zt+3.4),(-21,-12.2,zt+3.4),(-21,-28.4,zt+3.4)],6,"lacquer_cream")
 ring=[(14+3.6*math.cos(math.tau*k/24),-23.5+3.6*math.sin(math.tau*k/24),zt+3.45) for k in range(24)]
 line(o,"tray_cup_ring",ring+[ring[0]],4,"lacquer_cream")
 for s in (-1,1):
  q=(s>0)
  cube(o,"tray_clip_%d"%q,(2.4,24,3.6),(s*19.9,-17.0,zt-1.4),b,.6)
  bt=cylinder(o,"tray_lock_button_%d"%q,1.0,.7,(s*21.3,-8.5,zt-1.4),"rubber_black",20,.2);bt.rotation_euler[1]=math.pi/2
 # legs, feet and bracing
 fr=1.9;top=zs-2.5
 # steel mounting plate under the seat pan and moulded leg sockets round each leg top
 cube(o,"seat_mount_plate",(30,26,1.6),(0,0,zs-4.7),t,.5)
 def leg(sx,sy,z):
  k=(top-z)/(top-1.0)             # 0 at the seat socket, 1 at the foot
  return (sx*(12+(w/2-fr-12)*k),sy*(10+(d/2-fr-10)*k),z)
 for sx in (-1,1):
  for sy in (-1,1):
   line(o,"splayed_leg_%d_%d"%(sx>0,sy>0),[(sx*12,sy*10,top),leg(sx,sy,1.0)],14,t)
   line(o,"leg_socket_%d_%d"%(sx>0,sy>0),[leg(sx,sy,zs-5.0),leg(sx,sy,zs-11.0)],22,b)
   cylinder(o,"rubber_foot_%d_%d"%(sx>0,sy>0),fr,1.6,(sx*(w/2-fr),sy*(d/2-fr),.8),"rubber_black",20,.4)
  line(o,"side_stretcher_%d"%(sx>0),[leg(sx,-1,22),leg(sx,1,22)],10,t)
 line(o,"rear_stretcher",[leg(-1,1,26),leg(1,1,26)],10,t)
 zf=zs-25.0
 line(o,"footrest",[leg(-1,-1,zf),leg(1,-1,zf)],10,t)
 fy=leg(1,-1,zf)[1]
 cube(o,"footrest_plate",(30,9,1.8),(0,fy+2.0,zf+1.0+.8),"oak",.6)
 for s in (-1,1):
  lx=leg(s,-1,zf)[0]
  cube(o,"footrest_bracket_%d"%(s>0),(3.6,4.0,4.4),(lx,fy,zf+.4),b,.6)
 return o

def install(register):
 install_form(register,"highchair","baby",baby,[58, 62, 100],"Distinct original geometry for highchair baby",role="equipment")
