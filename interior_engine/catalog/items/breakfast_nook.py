"""Built-in breakfast nook: L-shaped booth and separate rectangular pedestal table."""
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import mesh_object
import math

def _weave(fabric):
 """Form-local chunky basket-weave variant of the booth fabric: the same warp/weft graph with
 a ~7 mm thread pitch, more thread wander and a deeper bump, so the weave reads at catalogue
 distance (the stock sub-2 mm pitch bakes to a flat beige). Named copy; the bake keeps it."""
 import bpy
 from interior_engine.materials.pbr import create
 name="Interior/"+fabric+"_basket_weave"
 m=bpy.data.materials.get(name)
 if m is not None:return m
 m=create(fabric).copy();m.name=name
 nodes=list(m.node_tree.nodes)
 waves=[n for n in nodes if n.type=="TEX_WAVE"]
 if waves:
  k=44.0/min(n.inputs["Scale"].default_value for n in waves)
  for n in waves:n.inputs["Scale"].default_value*=k
  for n in nodes:
   if n.type=="VECT_MATH" and n.operation=="MULTIPLY":
    v=tuple(n.inputs[1].default_value)
    n.inputs[1].default_value=(v[0]*4,v[1]*4,v[2]*4)
   if n.type=="BUMP":
    n.inputs["Strength"].default_value=.6;n.inputs["Distance"].default_value=.0007
 return m

def _orient(V,F):
 vol=0.0
 for f in F:
  a=V[f[0]]
  for i in range(1,len(f)-1):
   b,c=V[f[i]],V[f[i+1]]
   vol+=(a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]))
 return F if vol>0 else [tuple(reversed(f)) for f in F]

def _edge(u):return max(0.0,1-abs(u)**8)**.5

def _tuft_layout(a0,a1,b0,b1):
 """Staggered diamond tufting: button points and the pleat segments joining them."""
 La=a1-a0;n=max(1,round(La/22))
 rows=[b0+(b1-b0)*f for f in (.30,.53,.76)]
 outer=[a0+La*(i+.5)/n for i in range(n)];inner=[a0+La*i/n for i in range(1,n)]
 pts=[(a,rows[0]) for a in outer]+[(a,rows[1]) for a in inner]+[(a,rows[2]) for a in outer]
 segs=[]
 for a in inner:
  for a2 in outer:
   if abs(a2-a)<La/n*.75:
    segs.append(((a,rows[1]),(a2,rows[0])));segs.append(((a,rows[1]),(a2,rows[2])))
 return pts,segs

def _seg_dist(p,s):
 (ax,ay),(bx,by)=s;dx,dy=bx-ax,by-ay
 t=max(0.0,min(1.0,((p[0]-ax)*dx+(p[1]-ay)*dy)/(dx*dx+dy*dy)))
 return math.hypot(p[0]-ax-t*dx,p[1]-ay-t*dy)

def _cushion_data(a0,a1,b0,b1,t_edge,t_crown,place,tuft=None,res=1.3):
 """Closed upholstered cushion as a height field over the rectangle [a0,a1]x[b0,b1]:
 boxed border of height t_edge, rounded shoulders, crowned face (t_crown) and, with `tuft`
 (points, segments), real button dimples joined by diamond pleats. place(a,b,c) maps the
 local point at height c above the flat rear face to world cm. Returns V, F, depth(a,b)."""
 na=max(8,int(math.ceil((a1-a0)/res)));nb=max(8,int(math.ceil((b1-b0)/res)))
 pts,segs=tuft if tuft else ((),())
 def depth(a,b):
  e=_edge(2*(a-a0)/(a1-a0)-1)*_edge(2*(b-b0)/(b1-b0)-1)
  crown=.82+.18*math.cos(math.pi*(a-(a0+a1)/2)/(a1-a0))*math.cos(math.pi*(b-(b0+b1)/2)/(b1-b0))
  c=t_edge+(t_crown-t_edge)*e*crown
  if pts:
   pull=max(math.exp(-((a-x)**2+(b-y)**2)/3.2**2) for x,y in pts)
   fold=max((math.exp(-(_seg_dist((a,b),sg)/1.3)**2) for sg in segs),default=0.0)
   c-=e*min(2.6,2.6*pull+.9*fold)
  return c
 V=[];n=nb+1
 for side in (1,0):
  for i in range(na+1):
   a=a0+(a1-a0)*i/na
   for j in range(nb+1):
    b=b0+(b1-b0)*j/nb
    V.append(place(a,b,depth(a,b) if side else 0.0))
 Fi=lambda i,j:i*n+j
 Bi=lambda i,j:(na+1)*n+i*n+j
 F=[]
 for i in range(na):
  for j in range(nb):
   F.append((Fi(i,j),Fi(i+1,j),Fi(i+1,j+1),Fi(i,j+1)))
   F.append((Bi(i,j),Bi(i,j+1),Bi(i+1,j+1),Bi(i+1,j)))
  F.append((Fi(i,0),Bi(i,0),Bi(i+1,0),Fi(i+1,0)))
  F.append((Fi(i,nb),Fi(i+1,nb),Bi(i+1,nb),Bi(i,nb)))
 for j in range(nb):
  F.append((Fi(0,j),Fi(0,j+1),Bi(0,j+1),Bi(0,j)))
  F.append((Fi(na,j),Bi(na,j),Bi(na,j+1),Fi(na,j+1)))
 return V,_orient(V,F),depth

def _cushion(o,part,a0,a1,b0,b1,t_edge,t_crown,place,fabric,mat,tuft=None):
 V,F,depth=_cushion_data(a0,a1,b0,b1,t_edge,t_crown,place,tuft)
 ob=mesh_object(o,part,V,F,[fabric],smooth=True)
 ob.data.materials[0]=mat
 return depth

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
 # 2026-11-17 repair r5 (review: smooth flat beige upholstery with dot buttons only; plain
 # featureless slab on the outside of the back shell; table far from the benches):
 # - cushions are real height-field meshes: boxed border with welt, crowned face, and the
 #   backs are diamond-tufted (button dimples joined by pleats) in a visible basket weave;
 # - the outside of both back shells is frame-and-panel joinery (top rail, base rail, stiles,
 #   corner post) over a recessed panel, inside the same footprint;
 # - the table is sized to the booth and tucked 5 cm over both seat fronts on a two-post
 #   trestle base, so the set reads as one nook.
 seat_d=39;back_t=12;kick=8;kick_in=6;E=2.5;sh=3.0;gap=.6
 zt=h-9;bh=h+42.5;welt="leather_brown";cloth=_weave(fabric)
 back_y=d/2-seat_d/2;run=w-seat_d-E
 ret_len=d-seat_d
 # Back shell along both walls: recessed panel (inner face unchanged) ...
 cube(o,"long_back_shell",(w-.8,2.0,bh-1.1),(.2,d/2-2.0,.5+(bh-1.1)/2),wood,2.0)
 cube(o,"return_back_shell",(2.0,d-2.7,bh-1.1),(-w/2+2.0,-1.15,.5+(bh-1.1)/2),wood,2.0)
 # ... with applied rails (outer faces = footprint), slightly thinner stiles and a corner post.
 for nm,z,hh in (("top",bh-3.5,7.0),("base",5.0,10.0)):
  cube(o,"long_shell_%s_rail"%nm,(w-1.0,1.4,hh),(.5,d/2-.7,z),wood,2.0)
  cube(o,"return_shell_%s_rail"%nm,(1.4,d-.3,hh),(-w/2+.7,-.15,z),wood,2.0)
 sx0,sx1=-w/2+1.3,w/2-.3;ns=max(2,round(w/60))
 for i in range(ns+1):
  cube(o,"long_shell_stile_%d"%i,(7,1.0,bh-.8),(sx0+3.5+i*(sx1-sx0-7)/ns,d/2-.8,bh/2),wood,1.5)
 sy0,sy1=-d/2+.3,d/2-.6;nq=max(2,round(d/60))
 for i in range(nq+1):
  cube(o,"return_shell_stile_%d"%i,(1.0,7,bh-.8),(-w/2+.8,sy0+3.5+i*(sy1-sy0-7)/nq,bh/2),wood,1.5)
 cube(o,"shell_corner_post",(2.2,2.2,bh-.8),(-w/2+1.35,d/2-1.35,bh/2),wood,2.0)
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
 sz0=zt-.3;sth=h-sz0
 bz0,bz1=h-5.5,h+41.5
 cy0,cy1=d/2-back_t,d/2-sh+.5
 bt_e=cy1-cy0-2.5;bt_c=cy1-cy0+2.0
 def ring(pl,a0,a1,b0,b1,c):
  return [pl(a0+.4,b0+.4,c),pl(a1-.4,b0+.4,c),pl(a1-.4,b1-.4,c),pl(a0+.4,b1-.4,c)]
 def seat(part,x0,x1,y0,y1):
  pl=lambda a,b,c:(a,b,sz0+c)
  _cushion(o,part,x0,x1,y0,y1,sth-2.0,sth,pl,fabric,cloth)
  _welt_loop(o,part.replace("seat","seat_welt"),ring(pl,x0,x1,y0,y1,sth-2.0),welt)
 def back(part,tag,pl,a0,a1,tuft):
  dep=_cushion(o,part,a0,a1,bz0,bz1,bt_e,bt_c,pl,fabric,cloth,tuft)
  _welt_loop(o,tag+"_welt",ring(pl,a0,a1,bz0,bz1,bt_e),welt)
  for k,(a,b) in enumerate(tuft[0]):
   c=dep(a,b)
   line(o,"%s_button_%d"%(tag,k),[pl(a,b,c+.35),pl(a,b,c-.5)],9,welt)
 long_pl=lambda a,b,c:(a,cy1-c,b)
 run_x0=-w/2+seat_d;rl=w-seat_d;nl=max(2,round(rl/70));cl=rl/nl
 for i in range(nl):
  x0=run_x0+cl*i+gap/2;x1=run_x0+cl*(i+1)-gap/2;nm="" if i==0 else "_%d"%i
  seat("long_banquette_seat"+nm,x0,x1,d/2-seat_d,d/2-sh+.5)
  back("long_banquette_back"+nm,"long_back_%d"%i,long_pl,x0,x1,_tuft_layout(x0,x1,bz0,bz1))
 # Corner square seat and back (its tufting only on the part left visible by the return back).
 kx0,kx1=-w/2+sh-.5,-w/2+seat_d-gap/2
 seat("corner_square_seat",kx0,kx1,d/2-seat_d,d/2-sh+.5)
 back("corner_square_back","corner_back",long_pl,kx0,kx1,_tuft_layout(-w/2+back_t+2,kx1,bz0,bz1))
 # Return run: seats and one long tufted backrest that runs into the corner back.
 nr=max(1,round(ret_len/70));cr=ret_len/nr
 for i in range(nr):
  y0=-d/2+cr*i+(gap/2 if i>0 else 0);y1=-d/2+cr*(i+1)-gap/2;nm="" if i==0 else "_%d"%i
  seat("corner_return_seat"+nm,-w/2+sh-.5,-w/2+seat_d,y0,y1)
 rbx0=-w/2+sh-.5;rby0,rby1=-d/2,d/2-back_t+.4
 back("corner_return_back","return_back",lambda a,b,c:(rbx0+c,a,b),rby0,rby1,_tuft_layout(rby0,rby1,bz0,bz1))
 # Table: sized to the booth, its two inner edges 5 cm over the seat fronts, on a trestle.
 tw=(w-seat_d)*.8;td=(d-seat_d)*.62;table_h=p["table_height"]
 x=-w/2+seat_d-5+tw/2;y=d/2-seat_d+5-td/2
 cube(o,"dining_table_surface",(tw,td,3.5),(x,y,table_h-1.75),p["top"],2.0)
 cube(o,"table_top_cleat",(tw*.72,7,3),(x,y,table_h-4.8),wood,1.5)
 for i,sx in enumerate((-1,1)):
  nm="" if i==0 else "_1"
  cube(o,"table_pedestal"+nm,(8,13,table_h-5.5),(x+sx*tw*.3,y,3.0+(table_h-5.5)/2),wood,2)
  cube(o,"table_spread_foot"+nm,(9.5,td*.72,4),(x+sx*tw*.3,y,2.0),wood,1.5)
 cube(o,"table_stretcher",(tw*.6+2,3.5,9),(x,y,22),wood,1.5)
 set_dynamic(o,support_surfaces=[{"name":"table","kind":"table","surface_height_cm":table_h,"size_cm":[tw-6,td-6],"center_cm":[x,y,table_h],"max_load_kg":20},{"name":"booth_long","kind":"seat","surface_height_cm":h,"size_cm":[w-6,32],"center_cm":[0,back_y,h],"max_load_kg":170}],component_rules={"fixed_parts":["long_banquette_storage","corner_return_storage","long_banquette_plinth","corner_return_plinth","dining_table_surface"],"stretch_zone":["long_banquette_seat","corner_return_seat"],"material_slots":{"wood":"wood","upholstery":"fabric","tabletop":"wood_or_lacquer"}})
 return o
def install(register):
 p={"width":number("width",225,190,275,"Fixed corner breakfast setting footprint width"),"depth":number("depth",165,145,205,"Setting overall footprint depth"),"seat_height":number("seat_height",45,42,48,"Built-in booth seat surface"),"table_height":number("table_height",74,70,78,"Freestanding integrated table height"),"wood":choice("oak",("oak","walnut","lacquer_cream"),"Banquette structure"),"fabric":choice("linen_oat",("linen_oat","sofa_fabric","fabric_clay"),"Booth upholstery"),"top":choice("oak",("oak","walnut","lacquer_cream"),"Dining tabletop")}
 md={"bbox_cm":{"min":[-112.5,-82.5,0],"max":[112.5,82.5,87.5],"size":[225,165,87.5]},"mount":"floor","role":"dining","clearance_cm":{"front":95,"side":50},"support_surfaces":[],"description":"Integrated L corner dining banquette with distinct return cushions, backrests and separate pedestal breakfast table; not simply scaled bench geometry."}
 register("breakfast_nook","fixed",fixed,p,md,[{"relation":"against_wall","description":"Align booth along two orthogonal walls with clear walk-in access to table."}],catalog_label_params=["width","depth","fabric"])
