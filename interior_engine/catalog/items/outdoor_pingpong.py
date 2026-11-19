"""Distinct ChatGPT-authored parametric outdoor_pingpong/fixed Form.

Round 18 (2026-11-19): rebuilt as a real outdoor concrete table: 76 cm playing surface
(regulation; the 15.25 cm net stands above it), a chamfered textured-concrete slab with a
painted (body) court inset by a bare concrete rim and solid white court lines, two tapered
concrete pedestals on shadow-gap plinths with steel (trim) bearing plates and bolts, and a
steel-framed mesh net clamped to the slab edges with 3 cm posts.
"""
import bpy
from interior_engine.catalog.modeling import root,cube,cylinder,attach
from interior_engine.catalog.items._casework import boxes
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.materials.pbr import create

NET_H=15.25      # regulation net height above the playing surface
SLAB_T=6.5       # concrete slab thickness
CLAMP_OUT=3.25   # net clamp/post reach beyond the slab edge (each side)


def _frustum(o,part,bot,top,z0,z1,x,y,mat,bevel_mm=6.0):
 """Closed rectangular frustum (cm): bottom bot=(wx,wy) at z0, top top=(wx,wy) at z1."""
 V=[]
 for (wx,wy),z in ((bot,z0),(top,z1)):
  for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1)):
   V.append(((x+sx*wx/2)/100,(y+sy*wy/2)/100,z/100))
 F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 me=bpy.data.meshes.new(part);me.from_pydata(V,[],F);me.update()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,o,part)
 if bevel_mm:
  bv=ob.modifiers.new("real_edge_radius","BEVEL");bv.width=bevel_mm/1000;bv.segments=2
  ob.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
 me.materials.append(create(mat))
 return ob


def fixed(p):
 o=root("outdoor_pingpong_fixed")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 ts=h-1.0                      # playing surface (76 cm at the default height)
 # --- concrete slab with chamfered edges, painted court inset by a 2 cm bare concrete rim
 cube(o,"court_slab",(w,d,SLAB_T),(0,0,ts-.5-SLAB_T/2),"concrete",6,2)
 cube(o,"court_top",(w-4,d-4,.6),(0,0,ts-.3),b,1.5,2)
 # --- solid white court lines (2 cm edge lines, 3 mm centre line); staggered heights, no z-fight
 for s in (-1,1):
  cube(o,"side_line_"+str(s),(w-4.4,2,.16),(0,s*(d/2-3.2),ts+.02),"lacquer_cream",.4,1)
  cube(o,"end_line_"+str(s),(2,d-4.4,.18),(s*(w/2-3.2),0,ts+.03),"lacquer_cream",.4,1)
 cube(o,"court_center",(w-8.4,.3,.14),(0,0,ts+.01),"lacquer_cream",.3,1)
 # --- tapered concrete pedestals on recessed plinths, steel bearing plates under the slab
 px=w*.30
 for s in (-1,1):
  x=s*px
  cube(o,"pedestal_plinth_"+str(s),(21,d*.62-3,3.2),(x,0,1.6),"concrete",4,2)
  _frustum(o,"pedestal_"+str(s),(24,d*.62),(16,d*.50),3.0,ts-8.0,x,0,"concrete",6)
  cube(o,"pedestal_plate_"+str(s),(20,d*.50+4,1.2),(x,0,ts-7.5),t,2,2)
  for i,(bx,by) in enumerate(((-8.6,-d*.25),(8.6,-d*.25),(-8.6,d*.25),(8.6,d*.25))):
   cylinder(o,"pedestal_bolt_%d_%d"%(s,i),.9,1.0,(x+bx,by*.9,ts-8.5),t,16,1.5)
 # --- steel net: 3 cm posts clamped to the slab edges, top/bottom rails, welded mesh infill
 for s in (-1,1):
  cube(o,"net_clamp_"+str(s),(6,CLAMP_OUT+.25,9),(0,s*(d/2+CLAMP_OUT/2-.125),ts-3),t,3,2)
  cube(o,"net_post_"+str(s),(3,2.8,NET_H+6),(0,s*(d/2+1.75),ts-6+(NET_H+6)/2),t,3,2)
 cube(o,"net_top",(1.4,d+1,3),(0,0,ts+NET_H-1.75),t,2.5,2)
 cube(o,"net_bottom_rail",(1.0,d+1,1.2),(0,0,ts+1.2),t,2,2)
 mesh=[]
 n=int(d/2.5)
 step=d/n
 for i in range(n+1):
  mesh.append(((.45,.45,10.85),(0,-d/2+i*step,ts+1.6+10.85/2)))
 z=ts+3.4
 while z<ts+NET_H-3.4:
  mesh.append(((.35,d+.8,.35),(0,0,z)));z+=2.5
 boxes(o,"net_mesh",mesh,"cable_dark",0)
 return o


def install(register):
 def reg(family,form,fn,params,md,relations,**kw):
  w,d,h=274,152,77
  ts=h-1.0
  md["bbox_cm"]={"min":[-w/2,-(d/2+CLAMP_OUT),0],"max":[w/2,d/2+CLAMP_OUT,ts+NET_H],
                 "size":[w,d+2*CLAMP_OUT,ts+NET_H]}
  return register(family,form,fn,params,md,relations,**kw)
 install_form(reg,"outdoor_pingpong","fixed",fixed,[274, 152, 77],"Distinct original geometry for outdoor_pingpong fixed",role="equipment")
