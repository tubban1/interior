"""Built-in breakfast nook: L-shaped booth and separate rectangular pedestal table."""
from interior_engine.catalog.modeling import root,cube,soft,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
import math
def _welt_loop(o,part,pts,mat):
 line(o,part,list(pts)+[pts[0]],3.5,mat)

def _button(o,part,x,y,z,axis,sign,mat):
 # Short leather-covered tuft button pressed into a cushion face (axis "y" or "x").
 if axis=="y":a,b=(x,y+sign*.5,z),(x,y-sign*.35,z)
 else:a,b=(x+sign*.5,y,z),(x-sign*.35,y,z)
 line(o,part,[a,b],8,mat)

def fixed(p):
 o=root("breakfast_nook_fixed");w=p["width"];d=p["depth"];h=p["seat_height"];wood=p["wood"];fabric=p["fabric"]
 # 2026-11-13 Claude P1: the L booth runs wall-to-wall so its outer faces define the declared
 # footprint exactly: long run along the back wall (+y), return along the side wall (-x).
 # 2026-11-17 repair r3 (stepped plinth ends, notch at the base corner, plain slab cushions,
 # gaps and raw panels behind the backrests):
 # - a finished 3 cm wood back shell runs floor to backrest top along both walls, so the
 #   outside never shows cushion gaps or raw carcass; cushions are let 5 mm into it;
 # - full-height 2.5 cm end panels close both open bench ends (no stepped toe-kick blocks);
 # - the return toe kick runs to the back wall, so the outer base corner is solid;
 # - cushions get leather welt piping round their show faces and tufted buttons on the backs;
 # - every abutting pair overlaps a few mm instead of sharing a face.
 seat_d=39;back_t=12;kick=8;kick_in=6;E=2.5;sh=3.0;gap=.6
 zt=h-9;bh=h+42.5;welt="leather_brown"
 back_y=d/2-seat_d/2;run=w-seat_d-E
 end_x=-w/2+seat_d/2;ret_len=d-seat_d
 # Back shell along both walls.
 cube(o,"long_back_shell",(w,sh,bh),(0,d/2-sh/2,bh/2),wood,2.0)
 cube(o,"return_back_shell",(sh,d-2.5,bh),(-w/2+sh/2,-1.25,bh/2),wood,2.0)
 # Storage carcasses (inside the shell at the back and side, into the end panels).
 lx0,lx1=-w/2+2.5,w/2-E+.3;ly0,ly1=d/2-seat_d,d/2-2.5
 cube(o,"long_banquette_storage",(lx1-lx0,ly1-ly0,zt-kick),((lx0+lx1)/2,(ly0+ly1)/2,(kick+zt)/2),wood,2.5)
 rx0,rx1=-w/2+2.5,-w/2+seat_d;ry0,ry1=-d/2+E-.3,d/2-seat_d+.5
 cube(o,"corner_return_storage",(rx1-rx0,ry1-ry0,zt-kick),((rx0+rx1)/2,(ry0+ry1)/2,(kick+zt)/2),wood,2.5)
 # Recessed toe kicks; the return one runs to the back wall (solid outer corner).
 px0=-w/2+seat_d-kick_in-.5;py0=d/2-seat_d+kick_in
 cube(o,"long_banquette_plinth",(lx1-px0,ly1-py0,kick+.5),((px0+lx1)/2,(py0+ly1)/2,(kick+.5)/2),wood,1.5)
 qx1=-w/2+seat_d-kick_in
 cube(o,"corner_return_plinth",(qx1-rx0,ly1-ry0,kick+.5),((rx0+qx1)/2,(ry0+ly1)/2,(kick+.5)/2),wood,1.5)
 # End panels close the open bench ends from floor to just above the seat deck.
 cube(o,"long_bench_end_panel",(E,ly1-ly0,zt+.2),(w/2-E/2,(ly0+ly1)/2,(zt+.2)/2),wood,2.0)
 cube(o,"return_bench_end_panel",(rx1-rx0,E,zt+.2),((rx0+rx1)/2,-d/2+E/2,(zt+.2)/2),wood,2.0)
 ph=zt-kick-8;pz=(kick+zt)/2
 npl=max(2,round(run/62));pw=run/npl
 for i in range(npl):
  cx=-w/2+seat_d+pw*(i+.5)
  cube(o,"long_front_panel_%d"%i,(pw-6,.8,ph),(cx,d/2-seat_d-.3,pz),wood,1.2)
 rlen=ret_len-E;npr=max(1,round(rlen/62));pr=rlen/npr
 for i in range(npr):
  cy=-d/2+E+pr*(i+.5)
  cube(o,"return_front_panel_%d"%i,(.8,pr-6,ph),(-w/2+seat_d+.3,cy,pz),wood,1.2)
 # Cushions: seats sink 3 mm into the deck, backs 5 mm into the shell.
 sz0=zt-.3;sth=h-sz0;szc=(sz0+h)/2
 bz0,bz1=h-5.5,h+41.5;bzc=(bz0+bz1)/2;bth=bz1-bz0
 def seat(part,x0,x1,y0,y1,rnd):
  soft(o,part,(x1-x0,y1-y0,sth),((x0+x1)/2,(y0+y1)/2,szc),fabric,rnd)
  a=rnd*(1-1/math.sqrt(2))-.05
  _welt_loop(o,part.replace("seat","seat_welt"),[(x0+a,y0+a,h-a),(x1-a,y0+a,h-a),(x1-a,y1-a,h-a),(x0+a,y1-a,h-a)],welt)
 run_x0=-w/2+seat_d;rl=w-seat_d;nl=max(2,round(rl/70));cl=rl/nl
 cy0,cy1=d/2-back_t,d/2-sh+.5
 for i in range(nl):
  x0=run_x0+cl*i+gap/2;x1=run_x0+cl*(i+1)-gap/2;cx=(x0+x1)/2;nm="" if i==0 else "_%d"%i
  seat("long_banquette_seat"+nm,x0,x1,d/2-seat_d,d/2-sh+.5,2.2)
  soft(o,"long_banquette_back"+nm,(x1-x0,cy1-cy0,bth),(cx,(cy0+cy1)/2,bzc),fabric,3.0)
  a=3.0*(1-1/math.sqrt(2))-.05
  _welt_loop(o,"long_back_welt_%d"%i,[(x0+a,cy0+a,bz0+a),(x1-a,cy0+a,bz0+a),(x1-a,cy0+a,bz1-a),(x0+a,cy0+a,bz1-a)],welt)
  for bx in (-.25,.25):
   for bz in (.38,.72):
    _button(o,"long_back_button_%d_%s_%s"%(i,bx,bz),cx+bx*(x1-x0),cy0,bz0+bz*bth,"y",-1,welt)
 # Corner square seat and back.
 seat("corner_square_seat",-w/2+sh-.5,-w/2+seat_d-gap/2,d/2-seat_d,d/2-sh+.5,2.2)
 soft(o,"corner_square_back",(seat_d-gap/2-sh+.5,cy1-cy0,bth),((-w/2+sh-.5-w/2+seat_d-gap/2)/2,(cy0+cy1)/2,bzc),fabric,3.0)
 # Return run: seats and one long backrest that overlaps the corner back by 4 mm.
 nr=max(1,round(ret_len/70));cr=ret_len/nr
 for i in range(nr):
  y0=-d/2+cr*i+(gap/2 if i>0 else 0);y1=-d/2+cr*(i+1)-gap/2;nm="" if i==0 else "_%d"%i
  seat("corner_return_seat"+nm,-w/2+sh-.5,-w/2+seat_d,y0,y1,2.4)
 rbx0,rbx1=-w/2+sh-.5,-w/2+back_t;rby0,rby1=-d/2,d/2-back_t+.4
 soft(o,"corner_return_back",(rbx1-rbx0,rby1-rby0,bth),((rbx0+rbx1)/2,(rby0+rby1)/2,bzc),fabric,2.7)
 a=2.7*(1-1/math.sqrt(2))-.05
 _welt_loop(o,"return_back_welt",[(rbx1-a,rby0+a,bz0+a),(rbx1-a,rby1-a,bz0+a),(rbx1-a,rby1-a,bz1-a),(rbx1-a,rby0+a,bz1-a)],welt)
 nb=max(2,round((rby1-rby0)/31))
 for i in range(nb):
  by=rby0+(rby1-rby0)*(i+.5)/nb
  for bz in ((.38,) if i%2 else (.72,)):
   _button(o,"return_back_button_%d"%i,rbx1,by,bz0+bz*bth,"x",1,welt)
 tw=w*.48;td=d*.38;table_h=p["table_height"]
 x=w*.17;y=-d*.20
 cube(o,"dining_table_surface",(tw,td,3.5),(x,y,table_h-1.75),p["top"],2.0)
 cube(o,"table_pedestal",(12,14,table_h-4),(x,y,(table_h-4)/2),wood,2)
 cube(o,"table_spread_foot",(tw*.46,td*.35,3.5),(x,y,1.75),wood,1)
 set_dynamic(o,support_surfaces=[{"name":"table","kind":"table","surface_height_cm":table_h,"size_cm":[tw-6,td-6],"center_cm":[x,y,table_h],"max_load_kg":20},{"name":"booth_long","kind":"seat","surface_height_cm":h,"size_cm":[w-6,32],"center_cm":[0,back_y,h],"max_load_kg":170}],component_rules={"fixed_parts":["long_banquette_storage","corner_return_storage","long_banquette_plinth","corner_return_plinth","dining_table_surface"],"stretch_zone":["long_banquette_seat","corner_return_seat"],"material_slots":{"wood":"wood","upholstery":"fabric","tabletop":"wood_or_lacquer"}})
 return o
def install(register):
 p={"width":number("width",225,190,275,"Fixed corner breakfast setting footprint width"),"depth":number("depth",165,145,205,"Setting overall footprint depth"),"seat_height":number("seat_height",45,42,48,"Built-in booth seat surface"),"table_height":number("table_height",74,70,78,"Freestanding integrated table height"),"wood":choice("oak",("oak","walnut","lacquer_cream"),"Banquette structure"),"fabric":choice("linen_oat",("linen_oat","sofa_fabric","fabric_clay"),"Booth upholstery"),"top":choice("oak",("oak","walnut","lacquer_cream"),"Dining tabletop")}
 md={"bbox_cm":{"min":[-112.5,-82.5,0],"max":[112.5,82.5,87.5],"size":[225,165,87.5]},"mount":"floor","role":"dining","clearance_cm":{"front":95,"side":50},"support_surfaces":[],"description":"Integrated L corner dining banquette with distinct return cushions, backrests and separate pedestal breakfast table; not simply scaled bench geometry."}
 register("breakfast_nook","fixed",fixed,p,md,[{"relation":"against_wall","description":"Align booth along two orthogonal walls with clear walk-in access to table."}],catalog_label_params=["width","depth","fabric"])
