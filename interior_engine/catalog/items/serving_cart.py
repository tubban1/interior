"""Two-tier movable service cart with hollow steel structure, raised edges and rolling wheels."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def two_tier(p):
 o=root("serving_cart_two_tier");w=p["width"];d=p["depth"];h=p["height"];f=p["frame"];s=p["shelf"]
 # 2026-11-13 Claude P1 (Mac QA: "Outside cart depth" 43 measured 35.0): the lipped trays
 # were built at (w-8)x(d-8). Trays and lips now take the declared outside width/depth; the
 # uprights keep their 2 cm inset from the tray edge (inside the lip line) as before.
 x=w/2-2;y=d/2-2
 for z,n in ((h*.29,"lower"),(h-8,"upper")):
  cube(o,"tray_base_"+n,(w,d,2.2),(0,0,z),s,2)
  for sy,side in ((-1,"front"),(1,"rear")):
   cube(o,"lip_"+n+"_"+side,(w,2.0,3),(0,sy*(d/2-1),z+2.3),f,.7)
  for sx,side in ((-1,"left"),(1,"right")):
   cube(o,"lip_"+n+"_"+side,(2,d-4,3),(sx*(w/2-1),0,z+2.3),f,.7)
 for i,sx in enumerate((-1,1)):
  for j,sy in enumerate((-1,1)):
   cube(o,"upright_%d_%d"%(i,j),(2.8,2.8,h-11),(sx*x,sy*y,(h+7)/2),f,.9)
   # wheel centre 1.5 cm inboard of the upright so the 3.5 cm wheel stays inside the outside width
   tire=cylinder(o,"caster_wheel_%d_%d"%(i,j),3.5,2.7,(sx*(x-1.5),sy*y,3.5),"metal_dark",32,.6)
   tire.rotation_euler[0]=math.pi/2
   cube(o,"caster_mount_%d_%d"%(i,j),(3.5,3.6,2),(sx*x,sy*y,7),f,.6)
 # 2026-11-14 form QA r1b (L handle floated above the top tray corner: it started at y=0 where no
 # upright exists): U push handle whose two posts continue the right-hand uprights (tube 0.95 cm
 # radius inside the 2.8 cm upright section), cranked out 10 cm (bbox max x unchanged) and joined by a grip rail.
 line(o,"push_handle",[(x,-y,h-5),(x,-y,h-.5),(x+10,-y,h+1),(x+10,y,h+1),(x,y,h-.5),(x,y,h-5)],9.5,f)
 set_dynamic(o,support_surfaces=[{"name":"upper","kind":"shelf","surface_height_cm":h-7,"size_cm":[w-4,d-4],"center_cm":[0,0,h-7],"max_load_kg":9},{"name":"lower","kind":"shelf","surface_height_cm":h*.29,"size_cm":[w-4,d-4],"center_cm":[0,0,h*.29],"max_load_kg":10}],component_rules={"fixed_parts":["upright_0_0","upright_0_1","upright_1_0","upright_1_1"],"stretch_zone":["tray_base_upper","tray_base_lower"],"repeat_modules":["caster_wheel_%d_%d"%(i,j) for i in range(2) for j in range(2)],"material_slots":{"shelves":"wood","frame":"metal","wheels":"dark_metal"}})
 return o
def install(register):
 p={"width":number("width",70,60,88,"Outside tray/frame width (push handle extra)"),"depth":number("depth",43,36,54,"Outside cart depth"),"height":number("height",83,73,95,"Upper rail height"),"shelf":choice("oak",("oak","walnut","lacquer_cream"),"Shelf body"),"frame":choice("brass",("brass","metal_dark","stainless"),"Rolling frame finish")}
 md={"bbox_cm":{"min":[-35,-21.5,0],"max":[45,21.5,85],"size":[80,43,85]},"mount":"floor","role":"utility","clearance_cm":{"front":70,"side":25,"behind":35},"support_surfaces":[],"description":"Two real lipped service trays, welded uprights and four separate caster wheels; wheel mechanics illustrative only."}
 register("serving_cart","two_tier",two_tier,p,md,[{"relation":"floor","description":"Use on level floor; leave turning radius for castors and push handle."}],catalog_label_params=["width","height","frame"])
