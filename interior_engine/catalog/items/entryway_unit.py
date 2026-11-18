"""Combined wall wardrobe with physical hooks and shoe-seating bench in one coherent entry unit.

2026-11-17 repair r10: hall-tree construction. Two full-height side panels carry a tongue-and-groove
plank back that runs from the floor to the top (no gap behind the seat, finished from the back),
a deep hat shelf, a solid hook rail with large double coat hooks, a slatted seat deck with a front
apron and an upholstered piped cushion, and two open slatted shoe shelves below the seat."""
import math
from interior_engine.catalog.modeling import root,cube,soft,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic


def bench_hooks(p):
 o=root("entryway_unit_bench_hooks");w=p["width"];d=p["depth"];h=p["height"];m=p["wood"];cloth=p["seat"];hw=p["hardware"]
 st=4.0;iw=w-2*st;span=iw+.4  # inner width; horizontal parts run .2 cm into each side panel
 for side,x in (("left",-w/2+st/2),("right",w/2-st/2)):
  cube(o,"wardrobe_upright_"+side,(st,d,h),(x,0,h/2),m,2)
 # Tongue-and-groove plank back, floor to top: alternate boards sit 1 mm proud and overlap
 # their neighbours, so the bevelled edges read as V-grooves without coplanar faces.
 nb=max(5,round(iw/19));bw=iw/nb;yb=d/2-1.5
 planks=[]
 for i in range(nb):
  x=-iw/2+(i+.5)*bw;odd=i%2==0
  wdt=bw+(.2 if i in (0,nb-1) else 0)+(0 if odd else .6)
  if i==0:x-=.1
  if i==nb-1:x+=.1
  cube(o,"vertical_hook_wall_%02d"%i,(wdt,1.8 if odd else 1.5,h-(.4 if odd else .6)),(x,yb if odd else yb-.05,h/2),m,3 if odd else 2)
  planks.append("vertical_hook_wall_%02d"%i)
 yp=yb-.9  # front face of the plank back
 # Hat shelf with a thick front edge, high hook rail.
 sd=d*.62
 cube(o,"top_hat_shelf",(span,sd,3.6),(0,yp-sd/2+.3,h-11),m,2)
 cube(o,"hook_rail",(span,2.4,10),(0,yp-1.2+.1,h-34),m,2)
 yr=yp-2.4+.1;zr=h-34
 for i in range(p["hooks"]):
  x=-iw/2+13+i*(iw-26)/(p["hooks"]-1)
  cube(o,"coat_hook_plate_%02d"%i,(2.6,.6,6.0),(x,yr-.25,zr+.5),hw,1.5)
  line(o,"real_coat_hook_%02d"%i,[(x,yr-.3,zr-1.2),(x,yr-3.5,zr-3.2),(x,yr-6.8,zr-3.4),(x,yr-8.2,zr-.6)],5,hw)
  line(o,"hat_peg_%02d"%i,[(x,yr-.3,zr+2.0),(x,yr-3.4,zr+3.6),(x,yr-4.9,zr+5.6)],4,hw)
 # Seat deck 36-39 cm, front apron below it, piped cushion on top to the 45 cm seat height.
 yf=-d/2+.5;deck_d=yp-yf
 cube(o,"bench_seat_deck",(span,deck_d+.2,3.0),(0,(yf+yp+.2)/2,37.5),m,2)
 cube(o,"bench_front_apron",(span,2.0,6.2),(0,yf+.3+1.0,33.0),m,2)
 cy0,cy1=yf+1.0,yp-2.0;cd=cy1-cy0;cxw=iw-2.0
 soft(o,"bench_top_pad",(cxw,cd,6.3),(0,(cy0+cy1)/2,41.85),cloth,2.2)
 for nm,z in (("cushion_piping_top",44.25),("cushion_piping_bottom",39.45)):
  # Plan section of the 2.1 cm roundover at .75 cm from the face: inset .5, corner radius 1.6.
  e=.5;rc=1.6;cx,cyc=cxw/2-e-rc,cd/2-e-rc;ym=(cy0+cy1)/2;pts=[]
  for qx,qy,a0 in ((1,-1,-90),(1,1,0),(-1,1,90),(-1,-1,180)):
   for s in range(5):
    a=math.radians(a0+s*22.5);pts.append((qx*cx+rc*math.cos(a),ym+qy*cyc+rc*math.sin(a),z))
  line(o,nm,pts+[pts[0]],3.5,cloth)
 # Two open slatted shoe shelves.
 ns=4;sdp=(d-6-3*(ns-1))/ns
 for k,z in enumerate((7.0,21.0)):
  for j in range(ns):
   y=-d/2+3+j*(sdp+3)+sdp/2
   cube(o,"open_shoe_slats_%d"%(k*ns+j),(span,sdp,2.0),(0,y,z),m,1.5)
 set_dynamic(o,support_surfaces=[{"name":"seat","kind":"seat","surface_height_cm":45,"size_cm":[w-12,d-12],"center_cm":[0,0,45],"max_load_kg":140}],component_rules={"fixed_parts":planks+["wardrobe_upright_left","wardrobe_upright_right","bench_seat_deck","bench_front_apron","bench_top_pad","top_hat_shelf","hook_rail"],"repeat_modules":["real_coat_hook_%02d"%i for i in range(p["hooks"])],"material_slots":{"carcass":"wood","seat":"fabric","hooks":"metal"},"anchor_rules":{"wall_anchoring_required":True}})
 return o
def install(register):
 p={"width":number("width",139,110,180,"Integrated entrance furniture span"),"depth":number("depth",44,38,53,"Bench and wall depth"),"height":number("height",196,173,225,"Full vertical coat board height"),"hooks":{"type":"integer","default":5,"minimum":4,"maximum":7,"description":"Actually modeled fixed coat hooks","unit":"count"},"wood":choice("oak",("oak","walnut","lacquer_cream"),"Structural wood"),"seat":choice("linen_oat",("linen_oat","sofa_fabric","fabric_clay"),"Bench upholstery"),"hardware":choice("brass",("brass","metal_dark"),"Hook metal")}
 md={"bbox_cm":{"min":[-69.5,-22,0],"max":[69.5,22,196],"size":[139,44,196]},"mount":"floor","role":"storage","clearance_cm":{"front":65,"side":15},"support_surfaces":[],"description":"Real tall integrated entry wardrobe with multiple coat hooks, independent shoe bench and upper shelf; wall tipping fixings required."}
 register("entryway_unit","bench_hooks",bench_hooks,p,md,[{"relation":"against_wall","description":"Flush against hallway wall with front access to shoes and coat hooks."}],catalog_label_params=["width","hooks","wood"])
