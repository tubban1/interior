"""Combined wall wardrobe with physical hooks and shoe-seating bench in one coherent entry unit.

2026-11-18 repair r12: capped top board, housed seamless back panel, 8 cm piped cushion, recessed
plinth (see bench_hooks()).
2026-11-17 repair r10: hall-tree construction. Two full-height side panels carry a tongue-and-groove
plank back that runs from the floor to the top (no gap behind the seat, finished from the back),
a deep hat shelf, a solid hook rail with large double coat hooks, a slatted seat deck with a front
apron and an upholstered piped cushion, and two open slatted shoe shelves below the seat."""
import math
from interior_engine.catalog.modeling import root,cube,soft,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic


def bench_hooks(p):
 """Round-12 repair (review: the hat shelf sat below the side tops so the top read as an open
 tray, the cushion was a thin flat slab, and the plank back stood proud of the sides with seams on
 the back). Conventional hall tree: a full-width 2.6 cm top board with a 0.6 cm front and side
 overhang caps both side panels; one continuous back panel is housed between the sides, set 3 mm
 inside their rear edges (no seams, nothing proud); a hat shelf with a thick front lip below a
 closed top cubby; a solid hook rail with double coat hooks; a seat deck with apron and an 8 cm
 piped box cushion; two solid shoe shelves, the lower one on a recessed plinth."""
 o=root("entryway_unit_bench_hooks");w=p["width"];d=p["depth"];h=p["height"];m=p["wood"];cloth=p["seat"];hw=p["hardware"]
 ov=.6;st=3.0;tt=2.6
 xo=w/2-ov;xi=xo-st;iw=2*xi;span=iw+.4     # side outer / inner face; parts run .2 into the sides
 yf=-d/2+ov;yr=d/2-.3                      # side front edge / side rear edge
 cube(o,"top_board",(w,d,tt),(0,0,h-tt/2),m,4)
 for side,sx in (("left",-1),("right",1)):
  cube(o,"wardrobe_upright_"+side,(st,yr-yf,h-tt+.1),(sx*(xo-st/2),(yf+yr)/2,(h-tt+.1)/2),m,2.5)
 yb1=yr-.3;yp=yb1-1.2                      # back panel rear face / front face
 cube(o,"back_panel",(span,1.2,h-tt-.1),(0,(yp+yb1)/2,(h-tt+.3)/2),m,1)   # z .2 .. h-tt+.1
 yin=yp+.2                                 # parts housed .2 into the back panel
 # hat shelf with a thick front lip, closing a top cubby under the top board
 sd=d*.62;zs=h-24.0
 cube(o,"top_hat_shelf",(span,sd,2.4),(0,yin-sd/2,zs-1.2),m,2)
 cube(o,"hat_shelf_lip",(span,1.8,4.2),(0,yin-sd-.6,zs-1.9),m,2.5)
 # hook rail and double coat hooks
 zr=h-48.0
 cube(o,"hook_rail",(span,2.4,10),(0,yin-1.2,zr),m,2.5)
 yh=yin-2.4
 for i in range(p["hooks"]):
  x=-xi+13+i*(iw-26)/(p["hooks"]-1)
  cube(o,"coat_hook_plate_%02d"%i,(2.6,.6,6.0),(x,yh-.2,zr+.5),hw,1.5)
  line(o,"real_coat_hook_%02d"%i,[(x,yh-.3,zr-1.2),(x,yh-3.5,zr-3.2),(x,yh-6.8,zr-3.4),(x,yh-8.2,zr-.6)],5,hw)
  line(o,"hat_peg_%02d"%i,[(x,yh-.3,zr+2.0),(x,yh-3.4,zr+3.6),(x,yh-4.9,zr+5.6)],4,hw)
 # seat deck 34-37 cm with an apron, 8 cm piped box cushion on top (seat ~45 cm)
 yd=yf+.2
 cube(o,"bench_seat_deck",(span,yin-yd,3.0),(0,(yd+yin)/2,35.5),m,2.5)
 cube(o,"bench_front_apron",(span,1.8,7.0),(0,yd+.5+.9,30.6),m,2)
 cy0,cy1=yd+.4,yp-.8;cd=cy1-cy0;cxw=iw-1.6;ct=8.0;cz0=36.9;rb=2.5
 soft(o,"bench_top_pad",(cxw,cd,ct),(0,(cy0+cy1)/2,cz0+ct/2),cloth,rb)
 # piping at .75 cm below the top and above the bottom: the roundover is inset ~.72 cm there; the
 # 3.5 mm cord centre sits .7 cm in (half buried), plan corners follow the 2.5 cm vertical round.
 e=.7;rc=rb-e;cx,cyc=cxw/2-rb,cd/2-rb;ym=(cy0+cy1)/2
 for nm,z in (("cushion_piping_top",cz0+ct-.75),("cushion_piping_bottom",cz0+.75)):
  pts=[]
  for qx,qy,a0 in ((1,-1,-90),(1,1,0),(-1,1,90),(-1,-1,180)):
   for k in range(5):
    a=math.radians(a0+k*22.5);pts.append((qx*cx+rc*math.cos(a),ym+qy*cyc+rc*math.sin(a),z))
  line(o,nm,pts+[pts[0]],3.5,cloth)
 # recessed plinth and two solid shoe shelves with a 1 cm set-back from the side fronts
 cube(o,"plinth",(span,1.8,7.9),(0,yf+3.0+.9,4.15),m,1.5)
 for k,z in enumerate((9.0,22.0)):
  cube(o,"shoe_shelf_%d"%k,(span,yin-(yf+1.0),2.0),(0,(yf+1.0+yin)/2,z),m,2)
 set_dynamic(o,support_surfaces=[{"name":"seat","kind":"seat","surface_height_cm":44.9,"size_cm":[round(cxw,2),round(cd,2)],"center_cm":[0,round(ym,2),44.9],"max_load_kg":140}],component_rules={"fixed_parts":["top_board","back_panel","wardrobe_upright_left","wardrobe_upright_right","bench_seat_deck","bench_front_apron","bench_top_pad","top_hat_shelf","hook_rail","plinth"],"repeat_modules":["real_coat_hook_%02d"%i for i in range(p["hooks"])],"material_slots":{"carcass":"wood","seat":"fabric","hooks":"metal"},"anchor_rules":{"wall_anchoring_required":True}})
 return o
def install(register):
 p={"width":number("width",139,110,180,"Integrated entrance furniture span"),"depth":number("depth",44,38,53,"Bench and wall depth"),"height":number("height",196,173,225,"Full vertical coat board height"),"hooks":{"type":"integer","default":5,"minimum":4,"maximum":7,"description":"Actually modeled fixed coat hooks","unit":"count"},"wood":choice("oak",("oak","walnut","lacquer_cream"),"Structural wood"),"seat":choice("linen_oat",("linen_oat","sofa_fabric","fabric_clay"),"Bench upholstery"),"hardware":choice("brass",("brass","metal_dark"),"Hook metal")}
 md={"bbox_cm":{"min":[-69.5,-22,0],"max":[69.5,22,196],"size":[139,44,196]},"mount":"floor","role":"storage","clearance_cm":{"front":65,"side":15},"support_surfaces":[],"description":"Real tall integrated entry wardrobe with multiple coat hooks, independent shoe bench and upper shelf; wall tipping fixings required."}
 register("entryway_unit","bench_hooks",bench_hooks,p,md,[{"relation":"against_wall","description":"Flush against hallway wall with front access to shoes and coat hooks."}],catalog_label_params=["width","hooks","wood"])
