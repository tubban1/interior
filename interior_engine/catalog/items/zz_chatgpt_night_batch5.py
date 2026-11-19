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

def dish_rack(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("dish_rack_countertop")
 cube(o,"drain_tray",(w,d,2),(0,0,1),p["tray"],.8)
 for x in (-w/2+3,w/2-3):
  line(o,"side_frame_"+str(x),[(x,-d/2+3,3),(x,-d/2+3,h),(x,d/2-3,h),(x,d/2-3,3)],1.4,"stainless")
 for i in range(10):
  x=(i-4.5)*(w-12)/10
  line(o,"plate_separator_%02d"%i,[(x,-d*.34,4),(x,-d*.16,h*.67),(x,d*.18,4)],.9,"stainless")
 for y in (-d*.30,d*.30):
  line(o,"lower_rack_"+str(y),[(-w*.43,y,5),(w*.43,y,5)],1,"stainless")
 cube(o,"cutlery_cup",(w*.17,d*.22,h*.62),(w*.38,d*.24,h*.31),p["tray"],1)
 for x in (-w*.33,w*.33):cube(o,"rubber_foot_"+str(x),(3,3,1),(x,0,.5),"metal_dark",.3)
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

def range_hood(p):
 from interior_engine.catalog.items._decor import mesh_object
 from interior_engine.catalog.items.tableware import material_variant
 w,d,h=p["width"],p["depth"],p["height"];o=root("range_hood_integrated");f=p["finish"]
 # 2026-11-17 repair r9 (stepped notches between rim and canopy, plain capped box chimney on a
 # thin collar, thick-plate canopy under a short chimney, crowded controls and a purposeless
 # rail, one uniform finish): a slim box-canopy wall hood with a telescopic chimney.
 # - the canopy is ONE 4.8 cm box (no separate rim bars, so no seams to misalign) with an inset
 #   top service panel and a one-piece shadow-gap lip underneath around the filters;
 # - a full-width black glass fascia carries five centred touch keys; the rail is gone;
 # - a tapered plinth (sloped front and sides, vertical back on the wall) leads into a taller
 #   two-stage telescopic chimney: outer sleeve, then a slightly slimmer satin inner sleeve that
 #   is an open tube showing the duct collar instead of a flat cap;
 # - canopy 5.6 cm of the height, chimney the rest.
 # Everything stays inside width x depth x height.
 yF=-d/2+.3;yB=d/2;CZ0=.8;CT=5.6
 cube(o,"hood_canopy",(w,yB-yF,CT-CZ0),(0,(yF+yB)/2,(CZ0+CT)/2),f,2.0)
 cube(o,"canopy_top_panel",(w-3.0,yB-.05-(yF+1.5),.25),(0,(yF+1.5+yB-.05)/2,CT+.025),f,.8)
 V=[];F=[];_rh_ring(V,F,-w/2+.3,w/2-.3,yF+.3,yB-.3,2.3,0.0,CZ0+.2)
 mesh_object(o,"hood_underside_lip",V,F,[f],smooth=False,bevel_mm=1.0)
 # Underside inside the lip: centre spine with lights, two baffle filters with pull latches.
 ix=w/2-2.6;iy0=yF+2.6;iy1=yB-2.6;ym=(iy0+iy1)/2;L=iy1-iy0
 cube(o,"filter_centre_spine",(5.0,L+.2,.9),(0,ym,.6),f,.6)
 fw=ix+.1-2.4;fx=2.4+fw/2
 for s in (-1,1):
  cube(o,"lower_grease_filter_%d"%s,(fw,L+.16,.65),(s*fx,ym,.675),"metal_dark",.4)
  pitch=2.0;nb=max(3,int((fw-1.6)/pitch))
  boxes(o,"filter_baffles_%d"%s,[((1.0,L-2.4,.5),(s*fx+(i-(nb-1)/2)*pitch,ym,.42)) for i in range(nb)],"stainless",.8,2)
  cube(o,"filter_latch_%d"%s,(4.5,1.4,.4),(s*fx,iy0+2.6,.3),"rubber_black",.5)
 for i,y in enumerate((ym-L*.27,ym+L*.27)):
  cylinder(o,"work_light_%d"%i,1.7,.3,(0,y,.2),"glass_opal",32,.2)
 # Black glass fascia across the canopy front with five centred touch keys.
 cube(o,"control_strip",(w-3.0,.45,CT-CZ0-1.6),(0,-d/2+.275,(CZ0+CT)/2),"glass_ceramic_black",.5)
 boxes(o,"touch_keys",[((1.2,.2,.3),((i-2)*2.6,-d/2+.1,(CZ0+CT)/2)) for i in range(5)],"glass_opal",.2,2)
 # 2026-11-18 repair r12 (review: open tray chimney top with an exposed duct collar, a bevelled
 # notch where a small plinth met the rear rim, a short two-stage telescopic stack of boxes):
 # a conventional pyramid chimney hood. One sloped frustum rises from almost the whole canopy
 # top (front and side slopes, vertical back flush with the canopy back, so no step or notch)
 # into ONE closed chimney box against the wall that runs to the full height with a plain closed
 # top (the duct is hidden inside it). Canopy, filters, lights and fascia are unchanged.
 cw_=min(max(22.0,w*.42),34.0);cd=min(d*.5,26.0)
 zA=CT+.05;zT=min(CT+12.05,CT+.05+(h-CT)*.42);yb=yB-.02
 bx0=w/2-3.0;by0=yF+3.0                       # frustum base: 3 cm inside the canopy front / sides
 tx=cw_/2+.25;ty=yb-cd-.25                    # frustum top: just wider than the chimney
 V=[(-bx0,by0,zA),(bx0,by0,zA),(-bx0,yb,zA),(bx0,yb,zA),
    (-tx,ty,zT),(tx,ty,zT),(-tx,yb,zT),(tx,yb,zT)]
 F=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
 mesh_object(o,"chimney_transition",V,F,[f],smooth=False,bevel_mm=1.2)
 # One closed chimney box, seated .15 cm into the frustum top, up to exactly h.
 zL=zT-.15
 cube(o,"chimney",(cw_,cd,h-zL),(0,yB-cd/2,(zL+h)/2),f,1.5)
 return o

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
