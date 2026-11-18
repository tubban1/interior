"""Original independent topology: Lidded decorative keepsake box with base, visible inset lip and raised pull."""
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

def rect(p):
 o=root("decorative_box_rect")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 # 2026-11-17 r6 review: the body is one seamless rounded wall ring (no corner notches); the lid
 # is a flush body-colour lid (no heavy black overhanging slab) lifted off the body by a slim
 # metal inset lip; the pull is a small turned knob centred on the lid, flanked by two visible
 # inlay strips; a recessed metal foot lifts the box off the surface.
 hb=h*.70;zt=h-1.6
 _shell(o,"foot",(w-1.6,d-1.6,1.5),(w-1.6,d-1.6,1.5),0,1.0,0,t,.6)
 _shell(o,"box_wall",(w,d,2.0),(w,d,2.0),.8,hb,1.2,b,.6)
 cube(o,"bottom_panel",(w-2.2,d-2.2,1.2),(0,0,1.5),b,.5)
 _shell(o,"inset_lip",(w-1.0,d-1.0,1.5),(w-1.0,d-1.0,1.5),hb-1.0,hb+.6,0,t,.4)
 _shell(o,"separate_lid",(w,d,2.0),(w,d,2.0),hb+.5,zt-.8,0,b,1.2)
 _shell(o,"lid_recessed_panel",(w-3,d-3,1.2),(w-3,d-3,1.2),zt-1.0,zt,0,b,1.0)
 for s in (-1,1):
  cube(o,"corner_inlay_%d"%s,(.6,d-7,.3),(s*w*.3,0,zt+.05),t,.6)
 cylinder(o,"lid_pull_stem",.7,1.1,(0,0,zt+.45),t,24,.5)
 cylinder(o,"lid_pull",1.6,.7,(0,0,zt+1.25),t,32,2)
 return o

def install(register):
 install_form(register,"decorative_box","rect",rect,[33, 24, 17],'Lidded decorative keepsake box with base, visible inset lip and raised pull',role="equipment")
