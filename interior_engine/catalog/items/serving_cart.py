"""Two-tier movable service cart with tubular steel structure, raised edges and swivel casters."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic


def _rounded(points,r,steps=6):
 """Polyline with each interior corner replaced by a circular fillet of radius r (cm)."""
 out=[points[0]]
 for a,b,c in zip(points,points[1:],points[2:]):
  u=[b[i]-a[i] for i in range(3)];v=[c[i]-b[i] for i in range(3)]
  lu=math.sqrt(sum(x*x for x in u));lv=math.sqrt(sum(x*x for x in v))
  u=[x/lu for x in u];v=[x/lv for x in v]
  t=min(r,lu/2,lv/2)
  p0=[b[i]-u[i]*t for i in range(3)];p1=[b[i]+v[i]*t for i in range(3)]
  for k in range(steps+1):
   s=k/steps
   # quadratic Bezier through the corner: tangent-continuous fillet
   out.append(tuple((1-s)**2*p0[i]+2*(1-s)*s*b[i]+s*s*p1[i] for i in range(3)))
 out.append(points[-1])
 return out


def two_tier(p):
 o=root("serving_cart_two_tier");w=p["width"];d=p["depth"];h=p["height"];f=p["frame"];s=p["shelf"]
 # 2026-11-13 Claude P1 (Mac QA: "Outside cart depth" 43 measured 35.0): the lipped trays
 # were built at (w-8)x(d-8). Trays and lips now take the declared outside width/depth; the
 # uprights keep their 2 cm inset from the tray edge (inside the lip line) as before.
 x=w/2-2;y=d/2-2
 # 2026-11-16 batch1 QA (blocky posts, inconsistent trim): lips are one slim 1.2 cm rail height
 # on both tiers and the uprights are round 2.4 cm steel tubes instead of 2.8 cm square bars.
 for z,n in ((h*.29,"lower"),(h-8,"upper")):
  cube(o,"tray_base_"+n,(w,d,2.2),(0,0,z),s,2)
  for sy,side in ((-1,"front"),(1,"rear")):
   cube(o,"lip_"+n+"_"+side,(w,1.2,2.6),(0,sy*(d/2-.6),z+2.3),f,.5)
  for sx,side in ((-1,"left"),(1,"right")):
   cube(o,"lip_"+n+"_"+side,(1.2,d-2.4,2.6),(sx*(w/2-.6),0,z+2.3),f,.5)
 for i,sx in enumerate((-1,1)):
  for j,sy in enumerate((-1,1)):
   cylinder(o,"upright_%d_%d"%(i,j),1.2,h-11,(sx*x,sy*y,(h+7)/2),f,24,1)
   # 2026-11-16 batch1 QA (casters were bare discs pasted under the legs): real swivel casters.
   # Wheel centre 1.5 cm inboard of the upright so the 3.5 cm wheel stays inside the outside width;
   # a two-plate fork holds the axle, a top plate and swivel stem join it to the tube end (z 9).
   cx=sx*(x-1.5);cy=sy*y
   tire=cylinder(o,"caster_wheel_%d_%d"%(i,j),3.5,2.2,(cx,cy,3.5),"metal_dark",32,.6)
   tire.rotation_euler[0]=math.pi/2
   hub=cylinder(o,"caster_axle_%d_%d"%(i,j),.55,3.4,(cx,cy,3.5),f,16,.2)
   hub.rotation_euler[0]=math.pi/2
   for k,dy in enumerate((-1.45,1.45)):
    cube(o,"caster_fork_%d_%d_%d"%(i,j,k),(2.4,.35,4.3),(cx,cy+dy,5.35),f,.4)
   cube(o,"caster_mount_%d_%d"%(i,j),(3.6,3.6,.6),(cx+sx*.6,cy,7.75),f,.6)
   cylinder(o,"caster_stem_%d_%d"%(i,j),.75,1.6,(sx*x,cy,8.75),f,16,.2)
 # 2026-11-16 batch1 QA (handle read as a skewed bent loop): a level U push handle. The posts
 # continue the right-hand uprights to rail height, turn out horizontally 10 cm (bbox max x and
 # max z unchanged) and meet a straight grip rail, with filleted bends.
 pts=[(x,-y,h-5),(x,-y,h+1),(x+10,-y,h+1),(x+10,y,h+1),(x,y,h+1),(x,y,h-5)]
 line(o,"push_handle",_rounded(pts,2.5),9.5,f)
 set_dynamic(o,support_surfaces=[{"name":"upper","kind":"shelf","surface_height_cm":h-7,"size_cm":[w-4,d-4],"center_cm":[0,0,h-7],"max_load_kg":9},{"name":"lower","kind":"shelf","surface_height_cm":h*.29,"size_cm":[w-4,d-4],"center_cm":[0,0,h*.29],"max_load_kg":10}],component_rules={"fixed_parts":["upright_0_0","upright_0_1","upright_1_0","upright_1_1"],"stretch_zone":["tray_base_upper","tray_base_lower"],"repeat_modules":["caster_wheel_%d_%d"%(i,j) for i in range(2) for j in range(2)],"material_slots":{"shelves":"wood","frame":"metal","wheels":"dark_metal"}})
 return o
def install(register):
 p={"width":number("width",70,60,88,"Outside tray/frame width (push handle extra)"),"depth":number("depth",43,36,54,"Outside cart depth"),"height":number("height",83,73,95,"Upper rail height"),"shelf":choice("oak",("oak","walnut","lacquer_cream"),"Shelf body"),"frame":choice("brass",("brass","metal_dark","stainless"),"Rolling frame finish")}
 md={"bbox_cm":{"min":[-35,-21.5,0],"max":[45,21.5,85],"size":[80,43,85]},"mount":"floor","role":"utility","clearance_cm":{"front":70,"side":25,"behind":35},"support_surfaces":[],"description":"Two real lipped service trays, tubular uprights, a level U push handle and four swivel casters with forks; wheel mechanics illustrative only."}
 register("serving_cart","two_tier",two_tier,p,md,[{"relation":"floor","description":"Use on level floor; leave turning radius for castors and push handle."}],catalog_label_params=["width","height","frame"])
