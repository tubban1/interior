"""Original independent topology: Full-size training football goal frame with tensioned mesh grid and rear supports."""
import math
import bpy
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._night14_contract import install_form

def _net(parent,part,polylines,radius_mm,material):
 """One curve object holding many open net cords (each with filled end caps)."""
 cv=bpy.data.curves.new(part,"CURVE");cv.dimensions="3D"
 cv.bevel_depth=radius_mm/1000;cv.bevel_resolution=2;cv.use_fill_caps=True
 for pts in polylines:
  sp=cv.splines.new("POLY");sp.points.add(len(pts)-1)
  for item,p in zip(sp.points,pts):item.co=tuple(v/100 for v in p)+(1,)
 ob=bpy.data.objects.new(part,cv);bpy.context.collection.objects.link(ob)
 attach(ob,parent,part);cv.materials.append(create(material))
 return ob

def _steps(a,b,target):
 n=max(2,int(round(abs(b-a)/target)))
 return [a+(b-a)*k/n for k in range(n+1)]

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
 # Front goal mouth: posts and crossbar as one welded mitred tube.
 line(o,"goal_mouth_frame",[(-X,y0,pt*.5),(-X,y0,Z),(X,y0,Z),(X,y0,pt*.5)],rf*10,t)
 # Rear box frame: roof side bars, sloped rear stanchions, ground side bars, rear bars.
 for s in (-1,1):
  line(o,"roof_side_bar_%d"%s,[(s*X,y0,Z),(s*X,y1,Z)],rs*10,t)
  line(o,"rear_stanchion_%d"%s,[(s*X,y1,Z),(s*X,yb,zg)],rs*10,t)
  line(o,"ground_side_bar_%d"%s,[(s*X,y0,zg),(s*X,yb,zg)],rs*10,t)
 line(o,"roof_rear_bar",[(-X,y1,Z),(X,y1,Z)],rs*10,t)
 line(o,"rear_ground_bar",[(-X,yb,zg),(X,yb,zg)],rs*10,t)
 mesh=11.5; cord=3.2
 xs=_steps(-X,X,mesh)
 # Back net: hangs from roof rear bar to rear ground bar with a gentle outward belly.
 L=math.hypot(yb-y1,Z-zg); ny,nz=(Z-zg)/L,(yb-y1)/L; belly=5.0
 def back(u,v):
  s=belly*math.sin(math.pi*u)*math.sin(math.pi*v)
  return (-X+2*X*u, y1+(yb-y1)*v+ny*s, Z+(zg-Z)*v+nz*s)
 vs=_steps(0,1,mesh/L)
 cords=[]
 for x in xs[1:-1]:
  u=(x+X)/(2*X); cords.append([back(u,k/16) for k in range(17)])
 for v in vs[1:-1]:
  cords.append([back(k/28,v) for k in range(29)])
 _net(o,"net_back_panel",cords,cord,b)
 # Roof net: between crossbar and roof rear bar, slight downward sag.
 sag=3.0
 def roof(u,v):
  return (-X+2*X*u, y0+(y1-y0)*v, Z-sag*math.sin(math.pi*u)*math.sin(math.pi*v))
 cords=[]
 for x in xs[1:-1]:
  u=(x+X)/(2*X); cords.append([roof(u,k/6) for k in range(7)])
 for y in _steps(y0,y1,mesh)[1:-1]:
  v=(y-y0)/(y1-y0); cords.append([roof(k/28,v) for k in range(29)])
 _net(o,"net_roof_panel",cords,cord,b)
 # Side nets: tensioned flat trapezoids filling each side frame.
 def ztop(y):return Z if y<=y1 else Z-(y-y1)/(yb-y1)*(Z-zg)
 def yback(z):return y1+(Z-z)/(Z-zg)*(yb-y1)
 for s in (-1,1):
  cords=[]
  for y in _steps(y0,yb,mesh)[1:-1]:
   cords.append([(s*X,y,zg),(s*X,y,ztop(y))])
  for z in _steps(zg,Z,mesh)[1:-1]:
   cords.append([(s*X,y0,z),(s*X,yback(z),z)])
  _net(o,"net_side_panel_%d"%s,cords,cord,b)
 return o

def install(register):
 install_form(register,"football_goal","fixed",fixed,[240, 105, 160],'Full-size training football goal frame with tensioned mesh grid and rear supports',role="equipment")
