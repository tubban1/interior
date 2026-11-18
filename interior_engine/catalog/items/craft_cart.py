"""Original independent topology: Rolling craft supply trolley with three open trays and four castors."""
import math
import bpy
from interior_engine.catalog.modeling import root,attach,cube,cylinder,line
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._night14_contract import install_form

def _loop(W,D,r,z,seg=6):
 """Rounded-rectangle outline (cm), counter-clockwise seen from +Z."""
 pts=[]
 for q,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
  cx,cy=sx*(W/2-r),sy*(D/2-r)
  for k in range(seg+1):
   a=(q+k/seg)*math.pi/2
   pts.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
 return pts

def _shell(o,part,bot,top,z0,z1,t,mat,bevel_mm=.8):
 """One welded mesh between two rounded rectangles bot=(W,D,r) at z0 and top=(W,D,r) at z1.
 t>0: open ring wall of thickness t (no corner seams); t=0: solid slab."""
 ob_=_loop(bot[0],bot[1],bot[2],z0);ot=_loop(top[0],top[1],top[2],z1);n=len(ob_)
 verts=ob_+ot;faces=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
 if t:
  verts+=_loop(bot[0]-2*t,bot[1]-2*t,bot[2]-t,z0)+_loop(top[0]-2*t,top[1]-2*t,top[2]-t,z1)
  for i in range(n):
   j=(i+1)%n
   faces+=[(2*n+j,2*n+i,3*n+i,3*n+j),(n+i,n+j,3*n+j,3*n+i),(j,i,2*n+i,2*n+j)]
 else:
  faces+=[tuple(reversed(range(n))),tuple(range(n,2*n))]
 me=bpy.data.meshes.new(part);me.from_pydata([tuple(c/100 for c in v) for v in verts],[],faces);me.update()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,o,part)
 for poly in me.polygons:poly.use_smooth=True
 if bevel_mm:
  bv=ob.modifiers.new("real_edge_radius","BEVEL");bv.width=bevel_mm/1000;bv.segments=3
  ob.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
 me.materials.append(create(mat))
 return ob

def _rounded(points,r,steps=6):
 """Polyline with each interior corner replaced by a tangent-continuous fillet of radius r (cm)."""
 out=[points[0]]
 for a,b,c in zip(points,points[1:],points[2:]):
  u=[b[i]-a[i] for i in range(3)];v=[c[i]-b[i] for i in range(3)]
  lu=math.sqrt(sum(x*x for x in u));lv=math.sqrt(sum(x*x for x in v))
  u=[x/lu for x in u];v=[x/lv for x in v]
  t=min(r,lu/2,lv/2)
  p0=[b[i]-u[i]*t for i in range(3)];p1=[b[i]+v[i]*t for i in range(3)]
  for k in range(steps+1):
   s=k/steps
   out.append(tuple((1-s)**2*p0[i]+2*(1-s)*s*b[i]+s*s*p1[i] for i in range(3)))
 out.append(points[-1])
 return out

def rolling(p):
 o=root("craft_cart_rolling")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 # 2026-11-17 r6 review: pressed trays are one seamless rounded wall ring each; the frame is
 # 2.2 cm tube bent into a U push handle at both ends (no bare upright ends), the trays sit on
 # collars on the tubes, and each tube ends in a swivel caster with fork, axle, plate and stem.
 R=1.1;wall=1.0
 px,py=w/2-wall-R+.15,d/2-wall-R+.15
 for i,z in enumerate((h*.20,h*.48,h*.76)):
  _shell(o,"tray_wall_%d"%i,(w,d,3.0),(w,d,3.0),z-.9,z+7.3,wall,b,.8)
  cube(o,"tray_floor_%d"%i,(w-2*wall+.2,d-2*wall+.2,1.4),(0,0,z),b,.6)
  for s in (-1,1):
   for q in (-1,1):
    cylinder(o,"tray_collar_%d_%d_%d"%(i,s,q),1.75,1.4,(s*px,q*py,z-1.5),t,24,.5)
 for s in (-1,1):
  pts=[(s*px,-py,7.5),(s*px,-py,h-R),(s*px,py,h-R),(s*px,py,7.5)]
  line(o,"push_handle" if s>0 else "end_frame",_rounded(pts,3.0),R*10,t)
  for q in (-1,1):
   cx,cy=s*(px-1.2),q*py
   tire=cylinder(o,"castor_%d_%d"%(s,q),2.6,2.0,(cx,cy,2.6),"rubber_black",32,.6)
   tire.rotation_euler[0]=math.pi/2
   hub=cylinder(o,"castor_axle_%d_%d"%(s,q),.45,3.3,(cx,cy,2.6),t,16,.2)
   hub.rotation_euler[0]=math.pi/2
   for k,dy in enumerate((-1.4,1.4)):
    cube(o,"castor_fork_%d_%d_%d"%(s,q,k),(2.0,.35,3.8),(cx,cy+dy,3.9),t,.4)
   cube(o,"castor_mount_%d_%d"%(s,q),(3.4,3.2,.6),(cx+s*.6,cy,5.9),t,.6)
   cylinder(o,"castor_stem_%d_%d"%(s,q),.7,1.7,(s*px,cy,6.95),t,16,.2)
 return o

def install(register):
 install_form(register,"craft_cart","rolling",rolling,[47, 34, 83],'Rolling craft supply trolley with three open trays and four castors',role="equipment")
