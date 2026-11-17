"""Open rectangular utility bucket with a continuous rim and metal carry bail."""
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

def rect(p):
 o=root("bucket_rect");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 # 2026-11-17 r6 review: the body is one seamless tapered shell with rounded corners (no panel
 # seams) on a recessed foot; the rim is a slim rolled lip in the body colour instead of a wide
 # black flange; the wire bail pivots in two moulded ears with pivot bosses and carries a
 # turned roller grip.
 RW,RD=w-2.8,d                                   # rim outside (ears + bail ends use the rest of w)
 _shell(o,"floor",(RW-8,RD-7,2.5),(RW-8,RD-7,2.5),0,1.8,0,b,.8)
 _shell(o,"body_shell",(RW-7,RD-6,3.0),(RW-2,RD-2,3.6),.8,h-.3,1.0,b,.8)
 _shell(o,"rolled_rim",(RW,RD,4.5),(RW,RD,4.5),h-2.0,h,1.3,b,4)
 zp=h-1.4;xb=w/2-.4;xi=w/2-2.0
 for s in (-1,1):
  cube(o,"bail_ear_%d"%s,(1.0,3.4,4.0),(s*(RW/2+.4),0,h-1.6),b,2)
  boss=cylinder(o,"bail_pivot_%d"%s,.8,.4,(s*(w/2-.4),0,zp),t,20,.5);boss.rotation_euler[1]=math.pi/2
 zt=h*1.28
 pts=[(-xi,0,zp),(-xb,0,zp),(-xb,0,h+3),(-w*.2,0,zt),(w*.2,0,zt),(xb,0,h+3),(xb,0,zp),(xi,0,zp)]
 line(o,"swinging_bail",_rounded(pts,2.0),3.5,t)
 grip=cylinder(o,"handle_grip",1.1,w*.235,(0,0,zt),"rubber_black" if t=="oak" else "oak",32,2)
 grip.rotation_euler[1]=math.pi/2
 return o
def install(register):install_form(register,"bucket","rect",rect,(32,24,31),"Genuinely open rectangular plastic utility bucket with rolled rim and pivoting metal bail")
