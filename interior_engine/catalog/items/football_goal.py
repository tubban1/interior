"""Original independent topology: Full-size training football goal frame with tensioned mesh grid and rear supports."""
import math
import bpy
import bmesh
from mathutils import Matrix, Vector
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._night14_contract import install_form

FRAME="lacquer_cream"   # white powder-coated goal tubes

def _net(parent,part,polylines,radius_mm,material):
 """One curve object holding many open net cords (each with filled end caps)."""
 cv=bpy.data.curves.new(part,"CURVE");cv.dimensions="3D"
 cv.bevel_depth=radius_mm/1000;cv.bevel_resolution=2;cv.use_fill_caps=True
 for pts in polylines:
  if len(pts)<2:continue
  sp=cv.splines.new("POLY");sp.points.add(len(pts)-1)
  for item,p in zip(sp.points,pts):item.co=tuple(v/100 for v in p)+(1,)
 ob=bpy.data.objects.new(part,cv);bpy.context.collection.objects.link(ob)
 attach(ob,parent,part);cv.materials.append(create(material))
 return ob

def _mesh_obj(parent,part,bm,material):
 me=bpy.data.meshes.new(part);bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
 attach(ob,parent,part);me.materials.append(create(material))
 for f in me.polygons:f.use_smooth=True
 return ob

def _knots(parent,part,points,radius_cm,material):
 """Small knot beads where net cords cross (one mesh)."""
 bm=bmesh.new()
 for p in points:
  bmesh.ops.create_icosphere(bm,subdivisions=1,radius=radius_cm/100,
                             matrix=Matrix.Translation(Vector(p)/100))
 return _mesh_obj(parent,part,bm,material)

def _clips(parent,part,members,spacing,material):
 """Net clips: small hook clips clamped on the net side of each frame tube (embedded in the
 tube, so they never stick outside the frame envelope or below the floor)."""
 bm=bmesh.new()
 for a,b,r,off in members:
  A,B=Vector(a),Vector(b);v=B-A;L=v.length
  if L<1e-6:continue
  q=Vector((0,0,1)).rotation_difference(v.normalized()).to_matrix().to_4x4()
  o=Vector(off).normalized()*(r*.72)
  n=max(1,int(L//spacing))
  for k in range(n):
   c=A+v*((k+.5)/n)+o
   bmesh.ops.create_cone(bm,cap_ends=True,segments=12,radius1=.0085,radius2=.0085,
                         depth=.018,matrix=Matrix.Translation(c/100)@q)
 return _mesh_obj(parent,part,bm,material)

def _steps(a,b,target):
 n=max(2,int(round(abs(b-a)/target)))
 return [a+(b-a)*k/n for k in range(n+1)]

def _rnd(i,j,seed):
 x=math.sin(i*12.9898+j*78.233+seed*37.719)*43758.5453
 return x-math.floor(x)-.5

def fixed(p):
 o=root("football_goal_fixed")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 rf,rs=2.8,2.0                      # front frame / rear frame tube radius (cm)
 X=w/2-rf                           # side plane (tube centres)
 y0=-d/2+rf                         # goal-mouth plane
 Z=h-rf                             # crossbar / roof centre height
 y1=y0+d*.38                        # rear edge of the flat roof
 yb=d/2-rs                          # rear ground bar
 zg=rs                              # ground frame centre height (tube sits on floor)
 # Base plates under all four corners (ground feet), flush inside the footprint.
 pl,pt=13.0,1.2
 for sx in (-1,1):
  for sy,yc in (("front",-d/2+pl/2),("rear",d/2-pl/2)):
   cube(o,"base_plate_%s_%d"%(sy,sx),(pl,pl,pt),(sx*(w/2-pl/2),yc,pt/2),t,bevel_mm=3)
 # Front goal mouth: posts and crossbar as one welded mitred tube (white powder coat).
 line(o,"goal_mouth_frame",[(-X,y0,pt*.5),(-X,y0,Z),(X,y0,Z),(X,y0,pt*.5)],rf*10,FRAME)
 # Rear box frame: roof side bars, sloped rear stanchions, ground side bars, rear bars.
 for s in (-1,1):
  line(o,"roof_side_bar_%d"%s,[(s*X,y0,Z),(s*X,y1,Z)],rs*10,FRAME)
  line(o,"rear_stanchion_%d"%s,[(s*X,y1,Z),(s*X,yb,zg)],rs*10,FRAME)
  line(o,"ground_side_bar_%d"%s,[(s*X,y0,zg),(s*X,yb,zg)],rs*10,FRAME)
 line(o,"roof_rear_bar",[(-X,y1,Z),(X,y1,Z)],rs*10,FRAME)
 line(o,"rear_ground_bar",[(-X,yb,zg),(X,yb,zg)],rs*10,FRAME)
 mesh=12.0; cord=2.1; knot=.5; jit=1.1
 knots=[]
 # ---- Back net: knotted grid hung from roof rear bar to rear ground bar, bellied outward.
 L=math.hypot(yb-y1,Z-zg); ny,nz=(Z-zg)/L,(yb-y1)/L; belly=9.0
 us=_steps(0,1,mesh/(2*X)); vs=_steps(0,1,mesh/L)
 def back(i,j):
  u,v=us[i],vs[j]
  inner=0<i<len(us)-1 and 0<j<len(vs)-1
  s=belly*math.sin(math.pi*u)*math.sin(math.pi*v)**.8+(jit*_rnd(i,j,1) if inner else 0)
  dx=.35*_rnd(i,j,2) if inner else 0
  return (-X+2*X*u+dx, y1+(yb-y1)*v+ny*s, Z+(zg-Z)*v+nz*s)
 cords=[[back(i,j) for j in range(len(vs))] for i in range(1,len(us)-1)]
 cords+=[[back(i,j) for i in range(len(us))] for j in range(1,len(vs)-1)]
 knots+=[back(i,j) for i in range(1,len(us)-1) for j in range(1,len(vs)-1)]
 _net(o,"net_back_panel",cords,cord,b)
 # ---- Roof net: laced under the crossbar and roof rear bar, sagging between them so
 # nothing pokes above the crossbar line.
 zr=Z-rf*.55; sag=7.0
 ws=_steps(0,1,mesh/(y1-y0))
 def roof(i,j):
  u,v=us[i],ws[j]
  inner=0<i<len(us)-1 and 0<j<len(ws)-1
  z=zr-sag*math.sin(math.pi*u)**.6*math.sin(math.pi*v)-(abs(jit*_rnd(i,j,3)) if inner else 0)
  return (-X+2*X*u, y0+(y1-y0)*v+(.35*_rnd(i,j,4) if inner else 0), z)
 cords=[[roof(i,j) for j in range(len(ws))] for i in range(1,len(us)-1)]
 cords+=[[roof(i,j) for i in range(len(us))] for j in range(1,len(ws)-1)]
 knots+=[roof(i,j) for i in range(1,len(us)-1) for j in range(1,len(ws)-1)]
 _net(o,"net_roof_panel",cords,cord,b)
 # ---- Side nets: knotted trapezoids whose every strand ends ON a frame tube (front post,
 # roof side bar, sloped stanchion or ground bar), with a slight outward billow.
 def ztop(y):return Z if y<=y1 else Z-(y-y1)/(yb-y1)*(Z-zg)
 def yback(z):return y1+(Z-z)/(Z-zg)*(yb-y1)
 ys=_steps(y0,yb,mesh); zs=_steps(zg,Z,mesh)
 for s in (-1,1):
  def side(i,j,y,z):
   yt=yback(z)
   u=(y-y0)/max(yt-y0,1e-6); v=(z-zg)/(Z-zg)
   bil=1.4*math.sin(math.pi*min(max(u,0),1))*math.sin(math.pi*v)
   if i is not None and j is not None:bil+=.45*_rnd(i,j,5+s)
   return (s*(X+max(bil,0)),y,z)
  cords=[]
  for i,y in enumerate(ys[1:-1],1):
   zt=ztop(y)
   col=[side(i,j,y,z) for j,z in enumerate(zs) if 0<j and z<zt-2.0]
   cords.append([side(None,None,y,zg)]+col+[side(None,None,y,zt)])
   knots.extend(col)
  for j,z in enumerate(zs[1:-1],1):
   yt=yback(z)
   row=[side(i,j,y,z) for i,y in enumerate(ys) if 0<i and y<yt-2.0]
   cords.append([side(None,None,y0,z)]+row+[side(None,None,yt,z)])
  _net(o,"net_side_panel_%d"%s,cords,cord,b)
 _knots(o,"net_knots",knots,knot,b)
 # ---- Net clips holding the net edges onto every frame member it is laced to.
 sp=mesh*2.5
 inn=(-(Z-zg),-(yb-y1))   # stanchion normal pointing into the side-net trapezoid (y,z)
 members=[((-X,y0,Z),(X,y0,Z),rf,(0,1,-1)),((-X,y1,Z),(X,y1,Z),rs,(0,0,-1)),
          ((-X,yb,zg),(X,yb,zg),rs,(0,-.4,1))]
 for s in (-1,1):
  members+=[((s*X,y0,zg+8),(s*X,y0,Z-8),rf,(-s*.3,1,0)),((s*X,y0+6,Z),(s*X,y1-4,Z),rs,(-s*.3,0,-1)),
            ((s*X,y1,Z),(s*X,yb,zg),rs,(-s*.3*166,inn[0],inn[1])),((s*X,y0+8,zg),(s*X,yb-8,zg),rs,(-s*.3,0,1))]
 _clips(o,"net_clips",members,sp,t)
 return o

def install(register):
 install_form(register,"football_goal","fixed",fixed,[240, 105, 160],'Full-size training football goal frame with tensioned mesh grid and rear supports',role="equipment")
