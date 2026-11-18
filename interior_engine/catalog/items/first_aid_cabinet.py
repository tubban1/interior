"""Portable first-aid cabinet with hinged door, red cross emblem, internal shelves and carry handle."""
import math
import bpy,bmesh
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.catalog.items._night14_contract import install_form


def _cross_plate(o,part,cx,cz,arm,length,y0,y1,mat):
 """One welded plus-shaped plate in the XZ plane between y0 (front) and y1: a single flat emblem
 instead of two crossing boxes at different depths."""
 a=arm/2;L=length/2
 ring=[(a,L),(-a,L),(-a,a),(-L,a),(-L,-a),(-a,-a),(-a,-L),(a,-L),(a,-a),(L,-a),(L,a),(a,a)]
 n=len(ring);verts=[]
 for y in (y0,y1):
  for x,z in ring:verts.append(((cx+x)/100,y/100,(cz+z)/100))
 faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
 for i in range(n):
  j=(i+1)%n;faces.append((i,j,n+j,n+i))
 me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
 attach(ob,o,part);me.materials.append(mat)
 return ob


def portable(p):
 # Round-10 repair: a closed cabinet on rubber feet. Carcass = two sides, bottom, top and back;
 # a flush door on two barrel hinges with a turn latch; a white badge carrying one welded red
 # cross; a carry handle on two lid mounts; pressed side-panel insets and a back wall rail.
 # Everything stays inside the declared width x depth x height box (front = -Y).
 o=root("first_aid_cabinet_portable");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 from interior_engine.catalog.items.tableware import material_variant
 red=material_variant("lacquer_cream","first_aid_cross_red_r10",ramp=("#A3222A","#BC3036"),rough=.42)
 X=w/2;Y=d/2
 yf=-Y+2.7          # carcass front edge (door sits in front of it)
 yb=Y-.5            # carcass back face (the wall rail behind it reaches Y)
 zb=1.0;zt=h-5.0    # carcass bottom / underside of the top panel
 xs=X-.3            # outer face of the side walls (inset panels reach X)
 cd=yb-yf;cy=(yf+yb)/2
 for s,n in ((-1,"left"),(1,"right")):
  cube(o,"sidewall_"+n,(1.2,cd,zt-zb),(s*(xs-.6),cy,(zb+zt)/2),b,1)
  cube(o,"side_panel_inset_"+n,(.4,cd-4,zt-zb-8),(s*(X-.2),cy,(zb+zt)/2),b,.6)
 inner=2*(xs-1.2)+.2
 cube(o,"cabinet_bottom",(inner,cd,1.2),(0,cy,zb+.6),b,.6)
 cube(o,"cabinet_back",(inner,1.0,zt-zb),(0,yb-.5,(zb+zt)/2),b,.6)
 cube(o,"cabinet_top",(2*xs,cd,1.4),(0,cy,zt+.7),b,1)
 for i,z in enumerate((zb+(zt-zb)*.36,zb+(zt-zb)*.68)):
  cube(o,"horizontal_shelf_%d"%i,(inner,cd-2.2,1.0),(0,cy+.6,z),b,.5)
 for sx in (-1,1):
  for sy in (-1,1):
   cylinder(o,"rubber_foot_%d_%d"%(sx,sy),1.0,1.1,(sx*(X-3),cy+sy*(cd/2-2.2),.55),"rubber_black",24,.3)
 # flush front door (closed), lapping 0.5 mm onto the carcass front edges
 dz0=zb+1.0;dz1=zt+.2;dyf=yf-1.55
 cube(o,"hinged_front_door",(2*xs-.4,1.6,dz1-dz0),(0,(dyf+yf+.05)/2,(dz0+dz1)/2),b,1.2)
 for i,z in enumerate((dz0+5,dz1-5)):
  cylinder(o,"door_hinge_barrel_%d"%i,.45,4,(-(xs-.45),dyf+.1,z),t,24,.2)
  cube(o,"door_hinge_leaf_%d"%i,(1.8,.22,3.6),(-(xs-1.6),dyf-.08,z),t,.3)
 # turn latch: round rosette plus a lever with real grip depth
 lz=(dz0+dz1)/2
 ros=cylinder(o,"latch_rosette",1.5,.55,(X-4.2,dyf-.22,lz),t,32,.2);ros.rotation_euler[0]=math.pi/2
 cube(o,"door_pull",(1.1,.8,5.0),(X-4.2,-Y+.4,lz),t,.35)
 # emblem: white badge with one welded red cross standing 1.5 mm proud of it
 bz=dz0+(dz1-dz0)*.6;bs=min(w*.4,(dz1-dz0)*.42)
 cube(o,"cross_badge",(bs,.18,bs),(0,dyf-.07,bz),"lacquer_cream",.5)
 _cross_plate(o,"red_cross",0,bz,bs*.27,bs*.8,dyf-.32,dyf-.13,red)
 # carry handle on two cast mounts on the top panel
 mt=zt+1.4;hx=w*.22
 for s in (-1,1):cube(o,"handle_mount_%d"%s,(2.4,2.6,1.2),(s*hx,cy,mt+.55),t,.4)
 line(o,"carry_handle",[(-hx,cy,mt+.9),(-hx,cy,h-.7),(hx,cy,h-.7),(hx,cy,mt+.9)],7,t)
 cube(o,"wall_hanging_rail",(w*.6,.55,2.6),(0,Y-.275,zt-4),t,.3)
 return o
def install(register):
 install_form(register,"first_aid_cabinet","portable",portable,[34,15,40],"Portable first-aid cabinet with hinged door, red cross emblem, internal shelves and carry handle",role="storage")
