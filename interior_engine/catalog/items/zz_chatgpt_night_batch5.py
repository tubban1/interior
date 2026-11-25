"""ChatGPT authored batch5: ten individually structured indoor Forms, Windows Blender."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic,front,prism,boxes
from interior_engine.catalog.items.lamp import rod
import math

def _rounded_path(pts,r,n=6):
 # Polyline with every inner corner replaced by a quadratic-Bezier bend of radius ~r (cm).
 out=[tuple(pts[0])]
 for k in range(1,len(pts)-1):
  A,P,B=pts[k-1],pts[k],pts[k+1]
  ua=[A[i]-P[i] for i in range(3)];la=math.sqrt(sum(c*c for c in ua))
  ub=[B[i]-P[i] for i in range(3)];lb=math.sqrt(sum(c*c for c in ub))
  T1=[P[i]+ua[i]/la*r for i in range(3)];T2=[P[i]+ub[i]/lb*r for i in range(3)]
  for j in range(n+1):
   t=j/n;out.append(tuple((1-t)**2*T1[i]+2*(1-t)*t*P[i]+t*t*T2[i] for i in range(3)))
 out.append(tuple(pts[-1]))
 return out

def breakfast_bar(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("breakfast_bar_island")
 top="marble_white" if p["top"]=="marble" else p["top"];body=p["body"]
 # 2026-11-17 repair r3 (open confusing carcass, loose shelf slabs, gap under the top at the
 # back, posts-only support, footrail on the drawer side): a closed island cabinet. Work side
 # (-Y): two full-depth 4 cm end gables, recessed toe kick, inset pair of doors left of a
 # centre divider and an inset three-drawer stack right of it, all with brass bar pulls.
 # Seating side (+Y): a full-height back panel that reaches into the worktop, two corbels
 # under the overhang and a brass U foot rail that returns into the back panel (nothing
 # sticks out past the body). Worktop overhangs 3 cm at the work side and 2 cm at the ends.
 cube(o,"countertop",(w,d,4),(0,0,h-2),top,4)
 overhang=min(25.0,max(15.0,d*.3))
 y_cf=-d/2+3;cd=d-3-overhang;y_cb=y_cf+cd;ymid=(y_cf+y_cb)/2
 cw=w-4;gin=cw/2-4
 for s,nm in ((-1,"left"),(1,"right")):
  cube(o,"end_gable_"+nm,(4,cd,h-3.5),(s*(cw/2-2),ymid,(h-3.5)/2),body,2)
 # Seating-side back panel: floor to 5 mm inside the worktop, 5 mm into each gable.
 cube(o,"rear_modesty",(2*gin+1,2,h-3.8),(0,y_cb-1.3,.3+(h-3.8)/2),body,1.5)
 cube(o,"carcass_bottom",(2*gin+1,cd-1,2),(0,y_cf+(cd-1)/2,11),body,1)
 cube(o,"toe_kick",(2*gin+1,1.8,10.5),(0,y_cf+6,5.25),body,1)
 cube(o,"front_top_rail",(2*gin+1,8,3),(0,y_cf+4,h-5),body,1)
 cube(o,"centre_divider",(2.5,cd-1,h-17.5),(0,y_cf+(cd-1)/2,11.5+(h-17.5)/2),body,1)
 cube(o,"door_bay_shelf",(gin-.5,cd-4,1.8),(-gin/2-.4,y_cf+2+(cd-4)/2,12+(h-18.5)*.5),body,1)
 z0,z1=12.0,h-6.5;xm=(-gin-1.25)/2
 front(o,"door_left",-gin,xm,z0,z1,y_cf,body,"plain","door","bar_brass",1)
 front(o,"door_right",xm,-1.25,z0,z1,y_cf,body,"plain","door","bar_brass",-1)
 H=z1-z0;zs=[z0,z0+.38*H,z0+.72*H,z1]
 for i in range(3):
  front(o,"drawer_%d"%i,1.25,gin,zs[i],zs[i+1],y_cf,body,"plain","drawer","bar_brass")
 # Corbels under the seating overhang, let 5 mm into the back panel and 3 mm into the top.
 zt=h-3.7;yb=y_cb-.8;L=min(overhang-5,16.0)
 for s in (-1,1):
  x=s*(cw/2-12)
  prism(o,"overhang_corbel_%d"%s,[(yb,zt-18),(yb+L,zt),(yb,zt)],x-1.5,x+1.5,body,1.0)
 # Brass U foot rail on the seating side, both returns end inside the back panel.
 rz=20.0;yr=y_cb+min(overhang*.6,overhang-6);xr=cw/2-10;y0=y_cb-.8
 line(o,"footrest",_rounded_path([(-xr,y0,rz),(-xr,yr,rz),(xr,yr,rz),(xr,y0,rz)],5.0),19,"brass")
 posts=[-xr,xr]+([0.0] if w>=140 else [])
 for i,x in enumerate(posts):
  cube(o,"footrail_flange_%d"%i,(6,.6,6),(x,y_cb-.1,rz),"brass",.2)
  if x==0.0:rod(o,"footrail_centre_standoff",(0,y0,rz),(0,yr,rz),1.1,1.1,"brass",20,.2)
 return o

def countertop(p):
 w,d,t=p["width"],p["depth"],p["thickness"];o=root("countertop_straight")
 finish="marble_white" if p["finish"]=="marble" else p["finish"]
 # 2026-11-17 repair (floating underside stubs, thin tray look, invisible end caps): a solid
 # worktop resting flat on z=0 with a rounded bullnose front edge (its own visible profile),
 # square ends and a slim bevelled rear upstand. Nothing hangs below the base plane.
 cube(o,"solid_counter_slab",(w,d-3,t),(0,1.5,t/2),finish,2)
 cube(o,"bullnose_front_edge",(w,3.2,t),(0,-d/2+1.6,t/2),finish,min(12,t*3))
 cube(o,"rear_upstand",(w,1.6,9),(0,d/2-.8,t+4.5),finish,4)
 return o

def _dr_brushed(f):
 # dish_rack only: brushed copy of the tray finish (same recipe as the range hood, own name).
 import bpy
 name="Interior/dish_rack_brushed_"+f
 m=bpy.data.materials.get(name)
 if m is not None:return m
 had=bpy.data.materials.get("Interior/range_hood_brushed_"+f) is not None
 src=_rh_brushed(f);m=src.copy();m.name=name
 if not had and src.users==0:bpy.data.materials.remove(src)
 return m

def _dr_loop(x0,x1,y0,y1,z,r,n=4):
 # dish_rack only: closed rounded-rectangle wire loop (last point repeats the first).
 pts=[]
 for cx,cy,a0 in ((x1-r,y0+r,-90),(x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180)):
  for j in range(n+1):
   a=math.radians(a0+90*j/n);pts.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
 pts.append(pts[0]);return pts

def _dr_wall(path,t,z0,z1):
 # dish_rack only: a solid wall of thickness t following an open 2D polyline (square corners).
 V=[];F=[];n=len(path)
 def nrm(a,b):
  dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy);return (-dy/l,dx/l)
 for i,P in enumerate(path):
  ns=[]
  if i>0:ns.append(nrm(path[i-1],P))
  if i<n-1:ns.append(nrm(P,path[i+1]))
  nx=sum(v[0] for v in ns);ny=sum(v[1] for v in ns)
  for z in (z0,z1):
   V+=[(P[0]+nx*t/2,P[1]+ny*t/2,z),(P[0]-nx*t/2,P[1]-ny*t/2,z)]
 for i in range(n-1):
  b,c=4*i,4*i+4
  F+=[(b,c,c+1,b+1),(b+2,b+3,c+3,c+2),(b,b+2,c+2,c),(b+1,c+1,c+3,b+3)]
 e=4*(n-1);F+=[(0,1,3,2),(e,e+2,e+3,e+1)]
 return V,F

def dish_rack(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("dish_rack_countertop")
 # 2026-11-19 repair r18 (review: two tall stray hoops, hairline separators with no base rails,
 # closed solid cutlery box, flat plasticky tray without slope, rim or spout). Rebuilt as a real
 # two-piece countertop rack:
 # - drainboard: brushed tray floor sloping 6 mm down to the front, raised drain ribs, a rolled
 #   2 cm rim wall on three sides and the front, with a centred pour spout (lip + cheeks) through
 #   a notch in the front rim, on four rubber feet;
 # - chrome wire basket (5 mm frame wire) standing in the tray on four capped legs: bottom loop,
 #   mid loop and top rim joined by uprights, a cross-wire floor grid, and plate tines welded to
 #   the floor rails (short front prongs, tall slightly leaning back prongs tied by two rails);
 # - open brushed cutlery caddy (hollow walls, rolled top bead, centre divider, drain slots)
 #   standing on the grid in the front right corner of the basket.
 M=_dr_brushed(p["tray"]);W="stainless"
 t=.7;y0=-d/2+2.2;rim=3.2;g=min(3.0,w*.07)
 yf,yk=y0+.15,d/2-.15
 def zf(y):return 1.0+.6*(y-yf)/(yk-yf)
 # Tray floor (sloped top) and the rim wall with a front notch for the spout.
 _rh_set(prism(o,"tray_floor",[(yf,.4),(yk,.4),(yk,1.6),(yf,1.0)],-w/2+.15,w/2-.15,p["tray"],2),M)
 a=t/2;path=[(-g,y0+a),(-w/2+a,y0+a),(-w/2+a,d/2-a),(w/2-a,d/2-a),(w/2-a,y0+a),(g,y0+a)]
 V,F=_dr_wall(path,t,.45,rim);_rh_shell(o,"tray_rim_wall",V,F,M,.25,3,40)
 _rh_set(prism(o,"pour_spout_lip",[(-d/2,.55),(y0+1.4,.7),(y0+1.4,1.05),(-d/2,.95)],-g-.3,g+.3,p["tray"],1.5),M)
 # Spout cheeks: tapered wedges, full rim height at the wall falling to the lip at the tip.
 for s in (-1,1):
  xa,xb=(g-.05,g+.6) if s>0 else (-g-.6,-g+.05)
  _rh_set(prism(o,"spout_cheek_%d"%s,[(-d/2+.1,.6),(y0+.5,.6),(y0+.5,rim-.1),(-d/2+.1,1.45)],xa,xb,p["tray"],1.5),M)
 nr=max(5,int((w-6)/3.4));xs=[-w/2+3+i*(w-6)/(nr-1) for i in range(nr)]
 for i,x in enumerate(xs):
  ya,yb=y0+2.0,d/2-2.0
  line(o,"drain_rib_%02d"%i,[(x,ya,zf(ya)+.05),(x,yb,zf(yb)+.05)],2.2,W)
 for sx in (-1,1):
  for sy in (-1,1):
   cylinder(o,"tray_foot_%d_%d"%(sx,sy),1.0,.5,(sx*(w/2-3),(y0+d/2)/2+sy*((d/2-y0)/2-3),.25),"rubber_black",24,.1)
 # Wire basket.
 bx0,bx1,by0,by1=-w/2+1.8,w/2-1.8,y0+1.8,d/2-1.8;zb=3.0
 zt=max(zb+8,min(h*.5,h-8));zm=(zb+zt)/2
 for nm,z in (("bottom",zb),("mid",zm),("top_rim",zt)):
  line(o,"basket_%s_loop"%nm,_dr_loop(bx0,bx1,by0,by1,z,1.2),2.5,W)
 for i,(x,y) in enumerate(((bx0+2.5,by0),(bx1-2.5,by0),(bx0+2.5,by1),(bx1-2.5,by1))):
  line(o,"basket_leg_%d"%i,[(x,y,zf(y)+.6),(x,y,zt)],2.5,W)
  cylinder(o,"basket_leg_cap_%d"%i,.45,.8,(x,y,zf(y)+.35),"rubber_black",20,.1)
 nx=max(4,int((bx1-bx0-5)/3.6))
 for side,y in (("front",by0),("back",by1)):
  for i in range(1,nx):
   x=bx0+2.5+i*(bx1-bx0-5)/nx
   line(o,"basket_%s_upright_%02d"%(side,i),[(x,y,zb),(x,y,zt)],2.0,W)
 # Plate tines: U wires lying on the floor rails, front prong low, back prong tall and leaning.
 cw=max(7.0,w*.24);xc1=bx1-.3;xc0=xc1-cw;cdp=min(d*.42,by1-by0-8);yc0=by0+.3;yc1=yc0+cdp
 yA=by0+2.5;yB=by1-5.0;lean=2.0;zl=zb+.38;zp=zt-2.5
 def yon(z):return yB+lean*(z-zl)/(h-zl)
 # Tall prongs are paired into hairpins: a rounded arch (wire top at h) joins each pair.
 nt=max(6,int((xc0-1.5-(bx0+1.5))/2.7)+1);nt+=nt%2
 tx=[bx0+1.5+i*(xc0-1.5-(bx0+1.5))/(nt-1) for i in range(nt)];ar=(tx[1]-tx[0])/2;zc=h-.22-ar
 zr,zu=zt,zc-2.0;yr,yu=yon(zr),yon(zu);ytop=yon(zc)
 for i,x in enumerate(tx):
  line(o,"plate_tine_%02d"%i,_rounded_path([(x,yA,zp),(x,yA,zl),(x,yB,zl),(x,ytop,zc)],1.2),2.2,W)
 for k in range(0,nt,2):
  xm=(tx[k]+tx[k+1])/2
  line(o,"plate_tine_arch_%02d"%(k//2),[(xm-ar*math.cos(math.pi*j/10),ytop,zc+ar*math.sin(math.pi*j/10)) for j in range(11)],2.2,W)
 line(o,"tine_front_rail",[(bx0,yA,zp-2.0),(xc0+.1,yA,zp-2.0)],2.0,W)
 line(o,"tine_back_rail",[(bx0,yr,zr),(tx[-1],yr,zr)],2.0,W)
 line(o,"tine_top_rail",[(tx[0],yu,zu),(tx[-1],yu,zu)],2.0,W)
 # Side uprights (left side includes the tine rail anchors).
 ns=max(3,int((by1-by0)/3.6))
 base=[by0+i*(by1-by0)/ns for i in range(1,ns)]
 for side,x,extra in (("left",bx0,[yA,yr]),("right",bx1,[])):
  ys=sorted(extra+[y for y in base if all(abs(y-e)>1.3 for e in extra)])
  for i,y in enumerate(ys):
   line(o,"basket_%s_upright_%02d"%(side,i),[(x,y,zb),(x,y,zt)],2.0,W)
 # Floor grid: rails along X on top, cross wires along Y just beneath them.
 for i,y in enumerate((yA,(yA+yB)/2,yB)):
  line(o,"floor_rail_%d"%i,[(bx0,y,zb),(bx1,y,zb)],2.0,W)
 nc=max(5,int((bx1-bx0-3)/3.0)+1)
 for i in range(nc):
  x=bx0+1.5+i*(bx1-bx0-3)/(nc-1)
  line(o,"floor_cross_wire_%02d"%i,[(x,by0,zb-.38),(x,by1,zb-.38)],2.0,W)
 # Open cutlery caddy on the grid, front right.
 cz0,cz1=zb+.15,zt+3.0
 V=[];F=[];_rh_ring(V,F,xc0,xc1,yc0,yc1,.3,cz0,cz1);_rh_shell(o,"cutlery_caddy_walls",V,F,M,.1,2,40)
 _rh_set(cube(o,"cutlery_caddy_bottom",(cw-.3,cdp-.3,.35),((xc0+xc1)/2,(yc0+yc1)/2,cz0+.185),p["tray"],1),M)
 _rh_set(cube(o,"cutlery_caddy_divider",(.25,cdp-.4,(cz1-cz0)*.7),((xc0+xc1)/2,(yc0+yc1)/2,cz0+.3+(cz1-cz0)*.35),p["tray"],.5),M)
 line(o,"cutlery_caddy_rolled_rim",_dr_loop(xc0+.15,xc1-.15,yc0+.15,yc1-.15,cz1,.5),3.0,W)
 for k in range(3):
  zs=cz0+2.0+k*1.3
  cube(o,"caddy_front_slot_%d"%k,(cw*.6,.12,.35),((xc0+xc1)/2,yc0-.02,zs),"metal_dark",.3)
  cube(o,"caddy_side_slot_%d"%k,(.12,cdp*.6,.35),(xc1+.02,(yc0+yc1)/2,zs),"metal_dark",.3)
 return o

def food_prep_station(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("food_prep_station_butcher_block")
 wood=p["wood"];accent="walnut" if wood=="oak" else "oak"
 # 2026-11-17 repair r3 (floating knife drawer on bare carriers, protruding slides and side
 # rails, washed-out face-grain top with stuck-on strips, thin loosely connected shelves):
 # - a real end-grain top: a grid of separate bevelled blocks in two species (V-groove glue
 #   lines read at catalog scale) around a hidden core, so it no longer reads as one board;
 # - a closed apron frame under the top, mortised 5 mm into all four legs: side and back
 #   aprons plus a front face frame (two stiles, top and bottom rail) that houses an inset,
 #   closed knife drawer running on hidden wooden runners; no hardware outside the body;
 # - two slatted shelves on 5 x 3 cm stretchers mortised into the legs, slats resting on the
 #   side stretchers. Every member ends inside a leg; nothing passes a leg face.
 T=7.0;g=.12;zt0=h-T
 nx=max(8,round(w/4.5));ny=max(6,round(d/6))
 def span(i,n,L):
  q=L/n;a=-L/2+i*q+(g/2 if i>0 else 0);b=-L/2+(i+1)*q-(g/2 if i<n-1 else 0)
  return a,b
 main,acc=[],[]
 for i in range(nx):
  x0,x1=span(i,nx,w)
  for j in range(ny):
   y0,y1=span(j,ny,d)
   item=((x1-x0,y1-y0,T),((x0+x1)/2,(y0+y1)/2,h-T/2))
   (acc if (i*3+j*5+(i*j)%3)%4 in (1,2) else main).append(item)
 cube(o,"endgrain_core",(w-.6,d-.6,T-1.6),(0,0,h-1-(T-1.6)/2),wood,0)
 boxes(o,"endgrain_cutting_top",main,wood,1.5,2)
 boxes(o,"endgrain_cutting_top_accent",acc,accent,1.5,2)
 lx,ly=w/2-6,d/2-6
 for x in (-lx,lx):
  for y in (-ly,ly):
   cube(o,"heavy_leg_%s_%s"%(x,y),(7,7,zt0+.5-1.2),(x,y,(zt0+.5+1.2)/2),wood,.7)
   cube(o,"non_slip_leg_pad_%s_%s"%(x,y),(6.8,6.8,1.25),(x,y,.625),"metal_dark",.5)
 # Apron frame: z from za0 to 5 mm inside the top.
 za0=h-21;za1=zt0+.5;ah=za1-za0;azc=(za0+za1)/2
 for s in (-1,1):
  cube(o,"upper_side_rail_"+str(s),(2.4,d-18,ah),(s*(w/2-4.7),0,azc),wood,.4)
 cube(o,"back_apron",(w-18,2.4,ah),(0,d/2-4.7,azc),wood,.4)
 yf=-(d/2-3.5);dw=w*.43;dz0,dz1=h-19,h-9.5
 for s in (-1,1):
  sx0,sx1=dw/2,w/2-9
  cube(o,"front_apron_stile_"+str(s),(sx1-sx0,2.4,ah),(s*(sx0+sx1)/2,yf+1.2,azc),wood,.4)
 cube(o,"front_apron_top_rail",(dw+1,2.4,za1-dz1),(0,yf+1.2,(dz1+za1)/2),wood,.4)
 cube(o,"front_apron_bottom_rail",(dw+1,2.4,dz0-za0-.2),(0,yf+1.2,(za0+.2+dz0)/2),wood,.4)
 # Inset closed knife drawer and its hidden box on two wooden runners (front rail -> back apron).
 front(o,"knife_drawer_front",-dw/2,dw/2,dz0,dz1,yf,wood,"plain","drawer","bar_dark")
 drawer_d=d*.55;by0=yf+1.8;bz0=dz0+.4;bz1=dz1-1.0;bw=dw-1.2
 cube(o,"knife_drawer_floor",(bw,drawer_d,1.0),(0,by0+drawer_d/2,bz0+.5),wood,.2)
 for s in (-1,1):
  cube(o,"knife_drawer_side_"+str(s),(1.2,drawer_d,bz1-bz0),(s*(bw/2-.6),by0+drawer_d/2,(bz0+bz1)/2),wood,.3)
 cube(o,"knife_drawer_back",(bw-2.4,1.2,bz1-bz0),(0,by0+drawer_d-.6,(bz0+bz1)/2),wood,.3)
 ry0=yf+1.0;ry1=d/2-5.4
 for s in (-1,1):
  cube(o,"drawer_runner_"+str(s),(2.4,ry1-ry0,2.05),(s*(dw/2-1.5),(ry0+ry1)/2,bz0-1.0+.05),wood,.3)
 # Two slatted shelves on stretchers mortised 5 mm into the legs.
 ns=max(4,round((d-20)/7.6));sw=((d-20)-(ns-1)*1.4)/ns
 for k,zs in enumerate((h*.15,h*.45)):
  for s in (-1,1):
   cube(o,"shelf_stretcher_x_%d_%d"%(k,s),(w-18,3,5),(0,s*ly,zs),wood,.4)
   cube(o,"lower_slatted_shelf_frame_%d_%d"%(k,s),(3,d-18,5),(s*lx,0,zs),wood,.4)
  slats=[((2*(lx+1.0),sw,2),(0,-(d-20)/2+sw/2+i*(sw+1.4),zs+3.4)) for i in range(ns)]
  boxes(o,"shelf_slats_%d"%k,slats,wood,1.5,2)
 return o

def pantry_pullout(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("pantry_pullout_narrow")
 body,fr=p["body"],p["front"]
 # 2026-11-17 repair r4 (open-topped box, invisible baskets, proud flat door, bare slab sides):
 # a closed tall carcass (solid top, framed side panels with a recessed centre field, back,
 # bottom and recessed toe kick) whose pull-out is shown drawn 16 cm forward on its slides, so
 # the chrome wire baskets, the rear frame, the top guide and the bottom slide read in the
 # front, side and three-quarter views. The front is a shaker panel (frame on a recessed field)
 # sized to the carcass opening with a 3 mm reveal and a brass bar pull on the top rail.
 PT=1.8;E=0.0;yf,yb=-d/2,d/2;xi=w/2-PT
 for s in (-1,1):
  xo=s*(w/2-PT/2);nm="left" if s<0 else "right"
  cube(o,"side_front_stile_"+nm,(PT,5,h-PT),(xo,yf+2.5,(h-PT)/2),body,1.5)
  cube(o,"side_back_stile_"+nm,(PT,5,h-PT),(xo,yb-2.5,(h-PT)/2),body,1.5)
  cube(o,"side_bottom_rail_"+nm,(PT,d-10,12),(xo,0,6),body,1.2)
  cube(o,"side_top_rail_"+nm,(PT,d-10,8),(xo,0,h-PT-4),body,1.2)
  cube(o,"side_field_panel_"+nm,(1.1,d-9.4,h-PT-19.4),(s*(w/2-1.15),0,12+(h-PT-20)/2),body,.8)
 cube(o,"top_panel",(w,d,PT),(0,0,h-PT/2),body,2)
 cube(o,"back_panel",(2*xi,.7,h-PT-10),(0,yb-.45,10+(h-PT-10)/2),body,.6)
 cube(o,"bottom_panel",(2*xi,d-.8,PT),(0,-.4,10+PT/2),body,1)
 cube(o,"recessed_toe_kick",(2*xi,PT,9.6),(0,yf+5+PT/2,.4+4.8),body,1)
 # Shaker pull-out front, drawn forward by E.
 fx=xi-.3;fz0,fz1=10.3,h-PT-.3;fw,fh=2*fx,fz1-fz0;yd=yf-E;sw=5.5
 cube(o,"front_pullout_face",(fw,1.9,fh),(0,yd+.95,(fz0+fz1)/2),fr,1.5)
 for s in (-1,1):
  cube(o,"front_stile_%d"%s,(sw,.7,fh),(s*(fx-sw/2),yd-.35,(fz0+fz1)/2),fr,1.2)
 cube(o,"front_top_rail",(fw-2*sw,.7,9),(0,yd-.35,fz1-4.5),fr,1.2)
 cube(o,"front_bottom_rail",(fw-2*sw,.7,10),(0,yd-.35,fz0+5),fr,1.2)
 L=min(16.0,fw-2*sw-2);hz=fz1-4.5;stand=2.4
 rod(o,"pull_handle",(-L/2,yd-.7-stand,hz),(L/2,yd-.7-stand,hz),.6,.6,"brass",20,.35)
 for i,x in enumerate((-L/2+1.2,L/2-1.2)):
  rod(o,"pull_handle_post_%d"%i,(x,yd-.5,hz),(x,yd-.7-stand,hz),.42,.42,"brass",16,.1)
 # Slides: fixed runners in the carcass, moving channel / top bar on the pull-out frame.
 bw=2*xi-3.0;ybf=yd+1.8;ybb=yb-.8-1.5-E;bd=ybb-ybf;ym=(ybf+ybb)/2
 cube(o,"telescopic_slide_fixed",(4,d-1.8,1.0),(0,yf+1+(d-1.8)/2,10+PT+.5),"metal_dark",.3)
 cube(o,"telescopic_slide_moving",(5,bd,1.2),(0,ym,10+PT+1.0+.6),"stainless",.3)
 zt=h-PT
 cube(o,"top_guide_runner",(3,d-1.8,1.0),(0,yf+1+(d-1.8)/2,zt-.5),"metal_dark",.3)
 cube(o,"pullout_top_bar",(2.2,bd-.8,1.3),(0,ym-.4,zt-1.0-.65),"stainless",.3)
 cube(o,"pullout_rear_crossbar",(bw,1.6,1.3),(0,ybb-.8,zt-1.1-.65),"stainless",.3)
 z_lo=10+PT+2.2
 for s in (-1,1):
  cube(o,"pullout_rear_upright_%d"%s,(1.4,1.4,zt-1.75-z_lo-.2),(s*(bw/2-.8),ybb-.8,(z_lo+.2+zt-1.75)/2),"stainless",.3)
 # Chrome wire baskets hung between the front and the rear frame.
 gh=9.0;z_hi=zt-2.4-gh-3.0;n=max(3,int((z_hi-z_lo)/32)+1)
 xr=bw/2-.5;y0,y1=ybf+.3,ybb-.3
 nw=max(6,int((bw-2)/2.4));wires=[((.45,bd,.45),(-xr+.5+i*(2*xr-1)/(nw-1),ym,0)) for i in range(nw)]
 for k in range(n):
  zb=z_lo+k*(z_hi-z_lo)/(n-1)
  boxes(o,"basket_floor_wires_%d"%k,[(s,(c[0],c[1],zb+.225)) for s,c in wires],"stainless",.8,2)
  for nm,z,r in (("base",zb+.6,2.5),("rim",zb+gh,3.0)):
   line(o,"basket_%s_loop_%d"%(nm,k),[(-xr,y0,z),(xr,y0,z),(xr,y1,z),(-xr,y1,z),(-xr,y0,z)],r,"stainless")
  ns=max(4,int((y1-y0)/4.5));
  for s in (-1,1):
   pts=[]
   for j in range(ns+1):
    y=y0+j*(y1-y0)/ns;a,b=(zb+.6,zb+gh) if j%2==0 else (zb+gh,zb+.6)
    pts+=[(s*xr,y,a),(s*xr,y,b)]
   line(o,"basket_side_wires_%d_%d"%(k,s),pts,2.0,"stainless")
  nb=max(3,int(2*xr/4.5));pts=[]
  for j in range(nb+1):
   x=-xr+j*2*xr/nb;a,b=(zb+.6,zb+gh) if j%2==0 else (zb+gh,zb+.6)
   pts+=[(x,y1,a),(x,y1,b)]
  line(o,"basket_back_wires_%d"%k,pts,2.0,"stainless")
 return o

def _rh_ring(V,F,x0,x1,y0,y1,t,z0,z1):
 # range_hood only: rectangular frame (wall width t) as one closed solid.
 b=len(V)
 for z in (z0,z1):
  V.extend([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),(x0+t,y0+t,z),(x1-t,y0+t,z),(x1-t,y1-t,z),(x0+t,y1-t,z)])
 for k in range(4):
  k1=(k+1)%4
  F.extend([(b+8+k,b+8+k1,b+12+k1,b+12+k),(b+k,b+4+k,b+4+k1,b+k1),(b+k,b+k1,b+8+k1,b+8+k),(b+4+k,b+12+k,b+12+k1,b+4+k1)])

def _rh_brushed(f):
 # range_hood only: brushed-metal copy of the finish. The pbr grain noise (already stretched along
 # X, i.e. along the baked tile U) also drives a colour ramp into Base Color and a stronger bump,
 # so long directional brush streaks survive the GLB bake instead of a smooth grey gradient.
 import bpy
 from interior_engine.materials.pbr import create,rgba
 name="Interior/range_hood_brushed_"+f
 m=bpy.data.materials.get(name)
 if m is not None:return m
 m=create(f).copy();m.name=name;nt=m.node_tree;nodes=list(nt.nodes)
 p=next(n for n in nodes if n.type=="BSDF_PRINCIPLED")
 tex=next((n for n in nodes if n.type=="TEX_NOISE"),None)
 # r16: finer, lower-contrast grain (review: coarse, smudged streaks at low angle).
 lo,hi={"stainless":("#B3B2AD","#D1D0CC"),"metal_dark":("#3A3934","#55544C")}.get(f,("#A09F99","#D4D3CD"))
 if tex is not None:
  tex.inputs["Detail"].default_value=1.5
  tex.inputs["Scale"].default_value=1300
  mul=next((n for n in nodes if n.type=="VECT_MATH"),None)
  if mul is not None:mul.inputs[1].default_value=(.02,1.0,.2)
  ramp=nt.nodes.new("ShaderNodeValToRGB")
  ramp.color_ramp.elements[0].position=.3;ramp.color_ramp.elements[0].color=rgba(lo)
  ramp.color_ramp.elements[1].position=.7;ramp.color_ramp.elements[1].color=rgba(hi)
  nt.links.new(tex.outputs["Fac"],ramp.inputs["Fac"]);nt.links.new(ramp.outputs["Color"],p.inputs["Base Color"])
 p.inputs["Roughness"].default_value=.3;m.roughness=.3
 bump=next((n for n in nodes if n.type=="BUMP"),None)
 if bump is not None:
  bump.inputs["Strength"].default_value=.12;bump.inputs["Distance"].default_value=.00002
 m.diffuse_color=tuple((x+y)/2 for x,y in zip(rgba(lo)[:3],rgba(hi)[:3]))+(1.0,)
 return m

def _rh_grain_uv(me):
 # range_hood only (r16): authored metre UVs with U always horizontal (X on front/back/top faces,
 # Y on the side faces), so the brush grain runs the same horizontal way on every panel instead of
 # following each part's longest axis (box projection flipped it on near-cubic sleeves).
 if me.uv_layers.get("authored_m") is not None:return
 uvl=me.uv_layers.new(name="authored_m")
 for poly in me.polygons:
  n=poly.normal;ax=max(range(3),key=lambda i:abs(n[i]))
  for li in poly.loop_indices:
   x,y,z=me.vertices[me.loops[li].vertex_index].co
   uvl.data[li].uv=(y,z) if ax==0 else ((x,z) if ax==1 else (x,y))

def _rh_set(ob,m):
 ob.data.materials[0]=m
 for poly in ob.data.polygons:poly.use_smooth=True   # bevel arcs smooth; weighted normals keep flats flat
 _rh_grain_uv(ob.data)
 return ob

def _rh_shell(o,part,V,F,m,bevel_cm,segments=4,angle=40):
 # range_hood only: closed mesh with recalculated outward normals and a smooth rolled edge.
 import bpy,bmesh
 from interior_engine.catalog.modeling import attach
 me=bpy.data.meshes.new(part);me.from_pydata([(x/100,y/100,z/100) for x,y,z in V],[],F);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,o,part)
 me.materials.append(m)
 for poly in me.polygons:poly.use_smooth=True
 _rh_grain_uv(me)
 bv=ob.modifiers.new("rolled_edge","BEVEL");bv.width=bevel_cm/100;bv.segments=segments
 bv.limit_method="ANGLE";bv.angle_limit=math.radians(angle)
 ob.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
 return ob

def _rh_sweep(path,r,n=48):
 # range_hood only (r29): closed round tube swept along a polyline in the YZ plane (x constant),
 # with flat end caps. Returns (V,F) for _rh_shell.
 V=[];F=[];m=len(path)
 for i,P in enumerate(path):
  A=path[max(0,i-1)];B=path[min(m-1,i+1)]
  ty,tz=B[1]-A[1],B[2]-A[2];l=math.hypot(ty,tz);ty,tz=ty/l,tz/l
  uy,uz=-tz,ty
  for k in range(n):
   a=2*math.pi*k/n;c,s=math.cos(a),math.sin(a)
   V.append((P[0]+r*c,P[1]+r*s*uy,P[2]+r*s*uz))
 for i in range(m-1):
  for k in range(n):
   k1=(k+1)%n;F.append((i*n+k,i*n+k1,(i+1)*n+k1,(i+1)*n+k))
 F.append(tuple(range(n-1,-1,-1)));F.append(tuple((m-1)*n+k for k in range(n)))
 return V,F

def range_hood(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("range_hood_integrated");f=p["finish"]
 # 2026-11-20 repair r29 (review: capped canister duct, oak-over-steel box read as a cabinet or small
 # appliance, oak flap without a seam, loose visor tray). The oak is gone: an all-metal wall canopy hood
 # as in an appliance catalogue, every part in the finish metal:
 # - one welded canopy shell: back flat to the wall, a vertical front fascia carrying a black glass
 #   control strip, a hipped top sloping back to a flat duct deck, and below the fascia a 45 degree
 #   inclined intake face (commercial-canopy style) that faces the viewer;
 # - on that inclined face two framed baffle-filter cassettes with pull tabs and two round LED lamps;
 # - a round extraction duct: flange and clamp collar on the deck, rising and turning through a
 #   seamed 90 degree elbow straight back into a square wall sleeve plate, so it visibly runs on into
 #   the wall instead of ending in a cap.
 M=_rh_brushed(f);MD=_rh_mat("metal_dark");MP=_rh_duct_mat(f)
 yF=-d/2;yB=d/2
 rd=min(7.5,w*.13,d*.17,h*.2);Ps=2*rd+3;zh=h-Ps/2              # duct radius, wall plate, duct axis z
 HT=min(26.0,h*.49,h-Ps/2-3-(rd+1.2))                           # canopy top (duct deck) height
 HB=HT*.32;HF=HT*.59                                            # inclined face top / fascia top
 yt=yF+d*.4                                                     # front edge of the flat duct deck
 yS=yF+.4                                                       # fascia plane; control strip stands proud of it
 prof=[(yS+HB,0),(yB,0),(yB,HT),(yt,HT),(yS,HF),(yS,HB)]
 V=[(x,y,z) for x in (-w/2,w/2) for y,z in prof];n=len(prof)
 F=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
 _rh_shell(o,"canopy_shell",V,F,M,.6,4,20)
 # Inclined intake face: points by distance t down the slope and offset a outward.
 L=HB*math.sqrt(2);r2=math.sqrt(.5)
 def S(t,a):return (yS+r2*t-r2*a,HB-r2*t-r2*a)
 def slab(nm,x,dx,t0,t1,a0,a1,m,bev=.15):
  y,z=S((t0+t1)/2,(a0+a1)/2);ob=cube(o,nm,(dx,a1-a0,t1-t0),(x,y,z),"stainless",bev);ob.rotation_euler[0]=math.pi/4
  return _rh_set(ob,m)
 t0,t1=min(1.0,L*.15),L-min(1.0,L*.15);fl=t1-t0
 xl=w/2-max(4.5,min(6.0,w*.08));lr=min(1.8,L*.2,(w/2-xl)*.6)
 fx=xl-lr-2.2
 for ci,(c0,c1) in enumerate(((-fx,-.5),(.5,fx))):
  cx=(c0+c1)/2;cw=c1-c0
  slab("filter_plenum_%d"%ci,cx,cw-.4,t0+.2,t1-.2,-.1,.1,MD,0)
  slab("filter_frame_top_%d"%ci,cx,cw,t0,t0+.7,-.08,.8,M)
  slab("filter_frame_bottom_%d"%ci,cx,cw,t1-.7,t1,-.08,.8,M)
  for s in (-1,1):slab("filter_frame_side_%d_%d"%(ci,s),cx+s*(cw/2-.35),.7,t0,t1,-.08,.8,M)
  pitch=1.5;nb=max(3,int((cw-2.0)/pitch));span=(nb-1)*pitch
  for i in range(nb):slab("filter_baffle_%d_%02d"%(ci,i),cx-span/2+i*pitch,.7,t0+.6,t1-.6,-.05,.6,M)
  slab("filter_pull_tab_%d"%ci,cx,min(5.0,cw*.3),t1-.6,t1-.1,.7,1.25,MD)
 for i,s in enumerate((-1,1)):
  y,z=S(L/2,.1);b=_rh_set(cylinder(o,"lamp_bezel_%d"%i,lr,.3,(s*xl,y,z),"metal_dark",40,.2),MD);b.rotation_euler[0]=math.radians(135)
  y,z=S(L/2,.22);c=cylinder(o,"led_lamp_%d"%i,lr*.75,.3,(s*xl,y,z),"glass_opal",40,.12);c.rotation_euler[0]=math.radians(135)
 # Control strip on the fascia: black glass, five fan/light buttons, speed LEDs, power key.
 sw=min(28.0,w*.46);zs=(HB+HF)/2;sh=max(1.2,min(2.6,HF-HB-1.6))
 cube(o,"control_strip",(sw,.5,sh),(0,yF+.3,zs),"glass_ceramic_black",.5)
 bp=2.6;bx0=-sw/2+2.4;br=min(.55,sh*.25)
 for i in range(5):
  b=cylinder(o,"control_button_%d"%i,br,.3,(bx0+i*bp,yF+.16,zs-.15),"stainless",32,.12);b.rotation_euler[0]=math.pi/2
 for i in range(4):
  b=cylinder(o,"speed_led_%d"%i,.15,.2,(bx0+bp*(1+i)-bp/2,yF+.12,zs+sh*.3),"glass_opal",16,0);b.rotation_euler[0]=math.pi/2
 pk=cylinder(o,"power_key",min(.8,sh*.32),.3,(sw/2-2.2,yF+.16,zs),"stainless",40,.12);pk.rotation_euler[0]=math.pi/2
 # Round duct: deck flange + clamp collar, vertical run, seamed 90 degree elbow, run into a wall plate.
 yc=yt+rd+2.0;R=max(rd+1.2,min(9.5,zh-HT-3,yB-.6-yc-1.5));zb=zh-R
 path=[(0,yc,HT-.5),(0,yc,zb)]
 for j in range(1,13):
  a=math.pi/2*j/12;path.append((0,yc+R-R*math.cos(a),zb+R*math.sin(a)))
 path.append((0,yB-.3,zh))
 _rh_shell(o,"duct_pipe",*_rh_sweep(path,rd),MP,.2,2,60)
 _rh_set(cylinder(o,"duct_deck_flange",rd+1.2,.5,(0,yc,HT+.2),"stainless",64,.15),M)
 _rh_set(cylinder(o,"duct_collar",rd+.3,min(3.0,zb-HT-.3),(0,yc,HT+min(3.0,zb-HT-.3)/2+.1),"stainless",64,.2),M)
 def bead(nm,c,t):
  pts=[(0,c[1]-t[0]*.25,c[2]-t[1]*.25),(0,c[1]+t[0]*.25,c[2]+t[1]*.25)]
  _rh_shell(o,nm,*_rh_sweep(pts,rd+.15),MP,.1,2,60)
 for j,a in enumerate((0,math.pi/6,math.pi/3,math.pi/2)):
  bead("duct_elbow_seam_%d"%j,(0,yc+R-R*math.cos(a),zb+R*math.sin(a)),(math.sin(a),math.cos(a)))
 # Wall sleeve / mounting plate: from inside the canopy deck up to the item top, so it is one
 # connected rear bracket (not a loose square) that the elbow enters.
 zp0=HT-.3;zp1=zh+Ps/2
 _rh_shell(o,"wall_sleeve_plate",[(x,y,z) for x in (-Ps/2,Ps/2) for y,z in ((yB-.62,zp0),(yB-.02,zp0),(yB-.02,zp1),(yB-.62,zp1))],
           [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],M,.2,3,40)
 for sx in (-1,1):
  for zz in (zp1-1.4,HT+1.6):
   sc=cylinder(o,"wall_plate_screw_%d_%d"%(sx,round(zz)),.45,.3,(sx*(Ps/2-1.4),yB-.65,zz),"stainless",24,.1)
   sc.rotation_euler[0]=math.pi/2;_rh_set(sc,M)
 return o

def _rh_duct_mat(f="stainless"):
 # range_hood only: satin copy of the brushed finish for the round duct, rougher so the pipe does
 # not mirror its surroundings as a glassy band.
 import bpy
 name="Interior/range_hood_duct_"+f
 m=bpy.data.materials.get(name)
 if m is not None:return m
 m=_rh_brushed(f).copy();m.name=name
 p=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
 p.inputs["Roughness"].default_value=.42;m.roughness=.42
 return m

def _rh_mat(name):
 from interior_engine.materials.pbr import create
 return create(name)

def door(p):
 # Round-10 repair: a real flush door leaf. Veneered core held 1.5 mm behind solid-wood edge
 # lippings (reads as an edge band with a fine reveal line all round), three butt hinges with
 # knuckles on the hinge edge, a mortise-lock forend with latch tongue on the lock edge, and on
 # both faces a round rose, a solid round-bar lever (1.8 cm grip) and a key escutcheon.
 from interior_engine.catalog.items.tableware import material_variant,use_material
 w,h,t=p["width"],p["height"],p["thickness"];o=root("door_flush");f=p["finish"]
 LIP={"oak":("#94693F","#BE945F"),"walnut":("#43301F","#6E4E37")}
 lip=material_variant(f,"door_lipping_"+f,ramp=LIP[f]) if f in LIP else None
 def lipped(ob):
  if lip is not None:use_material(ob,lip)
  return ob
 cube(o,"veneered_core",(w-2.0,t-.3,h-1.6),(0,0,.6+(h-1.6)/2),f,.3)
 for s in (-1,1):lipped(cube(o,"edge_lipping_%s"%s,(1.2,t-.04,h-1.1),(s*(w/2-.6),0,(h-1.1)/2),f,.3))
 lipped(cube(o,"top_lipping",(w-.04,t,1.2),(0,0,h-.6),f,.3))
 cube(o,"bottom_drop_seal",(w-3,t-1.0,.8),(0,0,.4),"metal_dark",.2)
 for z in (h*.12,h*.5,h*.86):
  zt="%d"%round(z)
  cube(o,"hinge_leaf_"+zt,(.25,2.6,10),(-w/2-.05,-t/2+1.3,z),"stainless",.3)
  cylinder(o,"hinge_knuckle_"+zt,.65,10.6,(-w/2+.1,-t/2-.3,z),"stainless",24,.4)
  cylinder(o,"hinge_pin_cap_"+zt,.5,.4,(-w/2+.1,-t/2-.3,z+5.4),"stainless",24,.15)
 zh=h*.5;xl=w/2-6.5
 cube(o,"mortise_lock_forend",(.3,2.2,23),(w/2+.05,0,zh-3),"stainless",.3)
 cube(o,"latch_tongue",(1.0,1.1,1.8),(w/2+.6,0,zh),"stainless",.3)
 for s in (-1,1):
  yf=s*(t/2-.15)
  cylinder(o,"handle_rose_%s"%s,2.6,1.3,(xl,yf+s*.6,zh),"stainless",48,2).rotation_euler[0]=math.pi/2
  pts=[(xl,yf+s*.9,zh),(xl,yf+s*4.4,zh),(xl-.25,yf+s*5.3,zh),(xl-.9,yf+s*5.9,zh),
       (xl-1.9,yf+s*6.1,zh),(xl-8,yf+s*6.1,zh),(xl-12.5,yf+s*6.0,zh-.2)]
  line(o,"lever_handle_%s"%s,pts,9,"stainless")
  cylinder(o,"lever_end_cap_%s"%s,.9,.6,(xl-12.7,yf+s*6.0,zh-.2),"stainless",24,2.0).rotation_euler[1]=math.pi/2
  ze=zh-8.5
  cylinder(o,"key_escutcheon_%s"%s,1.8,1.0,(xl,yf+s*.45,ze),"stainless",48,2).rotation_euler[0]=math.pi/2
  cube(o,"keyway_%s"%s,(.5,.3,1.7),(xl,yf+s*1.0,ze-.2),"metal_dark",.1)
  cylinder(o,"keyway_bore_%s"%s,.45,.3,(xl,yf+s*1.0,ze+.5),"metal_dark",16,.1).rotation_euler[0]=math.pi/2
 return o

def window(p):
 w,h,d=p["width"],p["height"],p["depth"];o=root("window_fixed")
 for x in (-w/2+3,w/2-3):cube(o,"frame_jamb_"+str(x),(6,d,h),(x,0,h/2),p["frame"],.5)
 for z in (3,h-3):cube(o,"frame_rail_"+str(z),(w-8,d,6),(0,0,z),p["frame"],.5)
 cube(o,"insulated_glazing",(w-12,1.6,h-12),(0,0,h/2),"glass",.2)
 for y in (-d*.27,d*.27):
  cube(o,"glass_bead_left_"+str(y),(1,1.5,h-12),(-w/2+6,y,h/2),p["frame"],.2)
  cube(o,"glass_bead_right_"+str(y),(1,1.5,h-12),(w/2-6,y,h/2),p["frame"],.2)
 for x in (-w*.35,w*.35):
  cube(o,"weep_hole_cover_"+str(x),(3,1.2,1),(x,-d/2-.2,5),"metal_dark",.1)
 cube(o,"window_sill",(w+6,d+5,3),(0,0,1.5),p["frame"],.5)
 return o

def soap_holder(p):
 # Round-11 repair: a footed soap dish. One welded oval dish (rolled rim, sloped inner wall,
 # recessed well) on a slim waisted foot with a thin rubber non-slip pad; the well carries
 # rounded raised drain ribs with small drain holes between them. Ceramic is glossy glaze.
 from interior_engine.catalog.items.zz_chatgpt_night_batch6 import _r11_ring as Rg,_r11_shell,_r11_glaze,_r11_use
 w,d,h=p["width"],p["depth"],p["height"];o=root("soap_holder_freestanding")
 # Round-13 repair (drain-hole dots read as stray blobs, rib group off the oval axis, tiny foot):
 # the dots are gone; five rounded drain ribs now run ALONG the long (x) axis of the oval well,
 # spaced symmetrically about its centre line and trimmed to the well-floor ellipse, so the water
 # channels between them read as the drainage. The foot is a broad flared pedestal (base ~78 %
 # of the dish plan, waist ~56 %) on a matching rubber ring, so the dish no longer looks top heavy.
 m=_r11_glaze(p["finish"]);a,b=w/2,d/2;e=.8
 _r11_shell(o,"rubber_pad",[Rg(0,0,0,0),Rg(a*.76,b*.74,b*.74,0),Rg(a*.76,b*.74,b*.74,.4),Rg(0,0,0,.4)],"rubber_black",48)
 _r11_shell(o,"waisted_foot",[Rg(0,0,0,.3),Rg(a*.78,b*.76,b*.76,.3),Rg(a*.8,b*.78,b*.78,.6),Rg(a*.68,b*.66,b*.66,h*.17),
            Rg(a*.56,b*.54,b*.54,h*.31),Rg(a*.6,b*.58,b*.58,h*.43),Rg(a*.66,b*.64,b*.64,h*.52),Rg(0,0,0,h*.52)],m,48)
 def D(da,db,z):return Rg(a-da,b-db,b-db,z,0,e)
 dish=[Rg(0,0,0,h*.47),Rg(a*.5,b*.5,b*.5,h*.47,0,e),Rg(a*.8,b*.8,b*.8,h*.53,0,e),Rg(a*.96,b*.96,b*.96,h*.66,0,e),
       D(0,0,h*.8),D(.15,.15,h-.25),D(.45,.45,h),D(.75,.75,h),D(.85,.85,h-.15),D(1.1,1.1,h*.85),
       D(1.8,1.6,h*.73),D(3.0,2.4,h*.69),Rg(0,0,0,h*.68)]
 _r11_shell(o,"dish",dish,m,64)
 fz=h*.68;n=5;fa,fb=a-3.0,b-2.4;pitch=min(.95,fb*.36)
 for i in range(n):
  y=(i-(n-1)/2)*pitch;hl=fa*math.sqrt(max(0.0,1-(y/fb)**2))-.25
  _r11_use(rod(o,"drain_rib_%d"%i,(-hl,y,fz+.04),(hl,y,fz+.04),.28,.28,p["finish"],16,.25),m)
 return o

def tap(p):
 # Round-11 repair: one turned mixer body (flared escutcheon flowing into a gently tapered
 # column and a domed head), a collar where the gooseneck leaves the head, a solid tapered side
 # lever on a cartridge hub, and a slim aerator inside the spout tip. The spout path is unchanged.
 from interior_engine.catalog.items.lamp import lathe
 h,reach=p["height"],p["reach"];f=p["finish"];o=root("tap_single_lever")
 lathe(o,"mixer_body",[(0,0),(3.3,0),(3.4,.3),(3.3,.7),(2.7,.95),(2.45,1.3),(2.3,h*.2),(2.15,h*.42),(2.2,h*.5),
       (2.05,h*.545),(1.5,h*.565),(0,h*.57)],f,64)
 neck_height=h*.71
 outlet_height=h*.74
 spout=[(0,0,h*.55),(0,0,neck_height)]
 for i in range(1,49):
  t=i/48
  u=1-t
  y=-reach*(3*u*t*t+t*t*t)
  z=u**3*neck_height+3*u*u*t*(h*1.08)+3*u*t*t*(h*1.08)+t**3*outlet_height
  spout.append((0,y,z))
 line(o,"spout_curve",spout,11,f)
 cylinder(o,"spout_collar",1.5,1.4,(0,0,h*.565+.4),f,48,.4)
 cylinder(o,"aerator",.85,.9,(0,-reach,outlet_height-.35),"metal_light",36,.2)
 hub=cylinder(o,"cartridge_hub",1.2,1.5,(2.4,0,h*.40),f,40,.5);hub.rotation_euler[1]=math.pi/2
 rod(o,"lever_handle",(2.9,0,h*.40),(9.0,0,h*.40+2.5),.62,.48,f,24,.35)
 return o

def install(register):
 specs=[
 ("breakfast_bar","island",breakfast_bar,{"width":(150,100,260),"depth":(75,50,110),"height":(95,80,115)},{"top":("oak","walnut","marble"),"body":("oak","walnut","lacquer_cream")},"floor","Island breakfast bar with foot rail and drawers"),
 ("countertop","straight",countertop,{"width":(180,60,350),"depth":(62,45,90),"thickness":(4,2,8)},{"finish":("oak","walnut","marble")},"wall","Straight kitchen countertop with rear upstand and underside support"),
 ("dish_rack","countertop",dish_rack,{"width":(48,30,80),"depth":(35,24,55),"height":(28,18,45)},{"tray":("stainless","metal_dark")},"surface","Dish rack with plate slots, drain tray and cutlery cup"),
 ("food_prep_station","butcher_block",food_prep_station,{"width":(100,65,180),"depth":(65,45,95),"height":(92,75,110)},{"wood":("oak","walnut")},"floor","Butcher block with end grain top, drawer, shelves and legs"),
 ("pantry_pullout","narrow",pantry_pullout,{"width":(35,25,55),"depth":(55,40,70),"height":(180,140,230)},{"body":("oak","walnut"),"front":("lacquer_cream","oak")},"floor","Tall narrow pullout pantry with basket shelves and sliding rails"),
 ("range_hood","integrated",range_hood,{"width":(60,45,120),"depth":(45,35,65),"height":(45,28,90)},{"finish":("stainless","metal_dark")},"wall","Integrated extraction hood with duct, filters and lighting"),
 ("door","flush",door,{"width":(90,65,120),"height":(210,180,250),"thickness":(4,3,8)},{"finish":("oak","walnut","lacquer_cream")},"wall","Flush door leaf with lever, lock and hinges"),
 ("window","fixed",window,{"width":(120,60,280),"height":(140,70,250),"depth":(12,8,25)},{"frame":("oak","metal_dark","lacquer_cream")},"wall","Fixed insulated window with glazing, frame and sill"),
 ("soap_holder","freestanding",soap_holder,{"width":(14,10,25),"depth":(10,8,18),"height":(7,5,13)},{"finish":("ceramic_white","stainless")},"surface","Freestanding soap tray with drainage ridges and rubber feet"),
 ("tap","single_lever",tap,{"height":(32,22,48),"reach":(20,12,32)},{"finish":("stainless","metal_dark")},"surface","Single lever faucet with aerator, spout and valve handle")]
 for family,form,fn,nums,choices,mount,desc in specs:
  params={k:number(k,*v,k.replace("_"," ").title()) for k,v in nums.items()}
  params.update({k:choice(v[0],v,k.replace("_"," ").title()) for k,v in choices.items()})
  defaults={k:v["default"] for k,v in params.items()}
  w=defaults.get("width",20);d=defaults.get("depth",defaults.get("reach",12));h=defaults.get("height",defaults.get("thickness",10))
  md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":mount,"role":"interior","description":desc,"clearance_cm":{"front":35,"behind":4},"support_surfaces":[]}
  # Round-11 repair: real default-parameter bounds of the rebuilt tap (flange, side lever, spout tip).
  if (family,form)==("tap","single_lever"):md["bbox_cm"]={"min":[-3.4,-21.4,0],"max":[9.08,3.4,32.77],"size":[12.48,24.8,32.77]}
  register(family,form,fn,params,md,[{"relation":mount,"description":"Illustrative model; actual installation needs engineering verification."}],catalog_label_params=[k for k in ("width","height","finish") if k in params])
