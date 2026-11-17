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

def _hood_frustum(o,part,rings,mat,bevel_mm=1.5):
 # range_hood/integrated only. Closed solid through stacked rectangles (x0,x1,y0,y1,z), bottom
 # ring first: straight lip + four-sided tapering canopy. Outward normals, real edge radius.
 import bpy
 from interior_engine.catalog.modeling import attach
 from interior_engine.materials.pbr import create
 verts=[]
 for x0,x1,y0,y1,z in rings:
  verts+=[(x0/100,y0/100,z/100),(x1/100,y0/100,z/100),(x1/100,y1/100,z/100),(x0/100,y1/100,z/100)]
 n=len(rings);faces=[(3,2,1,0),tuple(4*(n-1)+i for i in range(4))]
 for k in range(n-1):
  a,b=4*k,4*k+4
  faces+=[(a+i,a+(i+1)%4,b+(i+1)%4,b+i) for i in range(4)]
 me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.update()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
 attach(ob,o,part)
 bv=ob.modifiers.new("real_edge_radius","BEVEL");bv.width=bevel_mm/1000;bv.segments=2
 ob.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
 me.materials.append(create(mat))
 return ob

def range_hood(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("range_hood_integrated");f=p["finish"]
 # 2026-11-17 repair r5 (crude box chimney with an abrupt stepped sleeve, flat single-slope
 # slab canopy with no trim, stippled flat stainless shoulder): a pyramid chimney hood.
 # - slim 4 cm rim, a straight 2.5 cm lip, then a canopy that tapers on the front AND both
 #   sides into the chimney foot (no flat shoulder left, only a 7 mm ledge round the duct);
 # - the chimney is a duct with a 2.5 mm telescopic lap to the upper sleeve (a fine seam, not a
 #   step) and recirculation vent slots on both sleeve sides;
 # - a front rail on standoffs in front of the lip, touch controls set into the rim front;
 # - baffle filters, centre spine and lights hang low in the rim so they read from low views.
 # Everything stays inside width x depth x height.
 RH=4.0;LIP=2.5;ZT=min(17.0,h*.5)
 cw_=max(20.0,w*.42);cd=min(d*.5,26.0);yc=d/2-cd
 yF=-d/2+2.0;yB=d/2;dd=yB-yF;ym=(yF+yB)/2
 cube(o,"hood_rim_front",(w,3,RH),(0,yF+1.5,RH/2),f,1.2)
 cube(o,"hood_rim_back",(w,3,RH),(0,yB-1.5,RH/2),f,1.2)
 for s in (-1,1):
  cube(o,"hood_rim_side_%d"%s,(3,dd-6,RH),(s*(w/2-1.55),ym,RH/2),f,1.2)
 X0=w/2-.1;X1=cw_/2+.7
 _hood_frustum(o,"hood_canopy",[(-X0,X0,yF+.1,yB-.1,RH-.5),(-X0,X0,yF+.1,yB-.1,RH+LIP),
                                (-X1,X1,yc-.7,yB-.1,ZT)],f,2.0)
 # Underside: centre spine with lights, two baffle filters, set low inside the rim.
 cube(o,"filter_centre_spine",(6,dd-5.6,3.2),(0,ym,2.0),f,.6)
 fw=w/2-6.05;fx=3+fw/2
 for s in (-1,1):
  cube(o,"lower_grease_filter_%d"%s,(fw+.4,dd-5.4,2.7),(s*fx,ym,2.25),"metal_dark",.4)
  pitch=2.2;nb=max(3,int((fw-1.5)/pitch))
  boxes(o,"filter_baffles_%d"%s,[((.9,dd-8,.8),(s*fx+(i-(nb-1)/2)*pitch,ym,.55)) for i in range(nb)],"stainless",.8,2)
 for i,y in enumerate((ym-dd*.24,ym+dd*.24)):
  cylinder(o,"work_light_%d"%i,1.8,.5,(0,y,.35),"glass_opal",32,.2)
 # Touch controls set into the rim front.
 Ls=min(19.2,w*.32);xc=w/2-6-Ls/2
 cube(o,"control_strip",(Ls,.35,2.2),(xc,yF-.075,RH/2),"glass_ceramic_black",.5)
 for i in range(4):
  x=xc-Ls*.375+i*Ls*.25
  rod(o,"button_%d"%i,(x,yF-.15,RH/2),(x,yF-.4,RH/2),.42,.42,"stainless",16,.08)
 # Front rail on standoffs in front of the lip.
 Lr=w-10;yr=-d/2+.62;zr=RH+LIP/2+.1
 rod(o,"front_rail",(-Lr/2,yr,zr),(Lr/2,yr,zr),.62,.62,f,24,.3)
 for i,x in enumerate([-Lr/2+3,Lr/2-3]+([0.0] if w>80 else [])):
  rod(o,"front_rail_standoff_%d"%i,(x,yF+.4,zr),(x,yr,zr),.42,.42,f,16,.08)
 # Telescopic chimney: duct lapped 2.5 mm inside the upper sleeve, vent slots on the sleeve.
 zs=ZT+(h-ZT)*.45
 cube(o,"duct_neck",(cw_-.5,cd-.3,zs+1-(ZT-.5)),(0,yB-.1-(cd-.3)/2,(ZT-.5+zs+1)/2),f,1.5)
 cube(o,"chimney_upper_sleeve",(cw_,cd,h-zs),(0,yB-cd/2,(zs+h)/2),f,1.5)
 nv=max(2,min(5,int((h-zs-5)/1.6)))
 for s in (-1,1):
  boxes(o,"chimney_vent_slots_%d"%s,[((.3,cd*.5,.55),(s*(cw_/2-.03),yB-cd/2,h-3.0-i*1.6)) for i in range(nv)],"rubber_black",.6,2)
 return o

def door(p):
 w,h,t=p["width"],p["height"],p["thickness"];o=root("door_flush")
 cube(o,"solid_flush_leaf",(w,t,h),(0,0,h/2),p["finish"],.3)
 for z in (h*.16,h*.5,h*.84):
  cube(o,"edge_hinge_"+str(z),(3,1.6,11),(-w/2+1,-t/2-.8,z),"stainless",.3)
 cube(o,"mortise_lock_face",(1.5,2,22),(w/2-.75,0,h*.47),"stainless",.2)
 for y in (-t/2-2,t/2+2):
  cylinder(o,"handle_rosette_"+str(y),3.5,.8,(w*.31,y,h*.46),"stainless",32,.3)
  line(o,"lever_"+str(y),[(w*.31,y,h*.46),(w*.31-12,y,h*.46)],1.5,"stainless")
 cube(o,"bottom_drop_seal",(w-3,t+.2,1.2),(0,0,.6),"metal_dark",.2)
 cube(o,"top_edge",(w,t,.5),(0,0,h-.25),p["finish"],.1)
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
 w,d,h=p["width"],p["depth"],p["height"];o=root("soap_holder_freestanding")
 cube(o,"draining_tray",(w,d,2),(0,0,3),p["finish"],1.1)
 for x in (-w/2+2,w/2-2):
  cube(o,"tray_long_rim_"+str(x),(2,d,h*.32),(x,0,3+h*.16),p["finish"],.6)
 for y in (-d/2+2,d/2-2):
  cube(o,"tray_short_rim_"+str(y),(w-4,2,h*.32),(0,y,3+h*.16),p["finish"],.6)
 for i in range(7):
  cube(o,"drain_ridge_%02d"%i,(1.1,d-9,1),( (i-3)*(w-12)/7,0,4.6),"stainless",.3)
 for x in (-w*.34,w*.34):
  for y in (-d*.3,d*.3):cylinder(o,"non_slip_foot_%s_%s"%(x,y),1.3,2,(x,y,1),"metal_dark",16,.3)
 return o

def tap(p):
 h,reach=p["height"],p["reach"];o=root("tap_single_lever")
 cylinder(o,"deck_escutcheon",4.5,1.6,(0,0,.8),p["finish"],48,.4)
 cylinder(o,"mixer_body",3.2,h*.56,(0,0,h*.28),p["finish"],40,.7)
 cylinder(o,"valve_cap",3.8,2.4,(0,0,h*.56),p["finish"],40,.3)
 # Points are in centimeters; line() expects the tube radius in millimeters.
 neck_height=h*.71
 outlet_height=h*.74
 spout=[(0,0,h*.55),(0,0,neck_height)]
 for i in range(1,49):
  t=i/48
  u=1-t
  y=-reach*(3*u*t*t+t*t*t)
  z=u**3*neck_height+3*u*u*t*(h*1.08)+3*u*t*t*(h*1.08)+t**3*outlet_height
  spout.append((0,y,z))
 line(o,"spout_curve",spout,11,p["finish"])
 cylinder(o,"aerator",1.4,1.5,(0,-reach,outlet_height-.6),"metal_dark",36,.3)
 handle_z=h*.56+.8
 line(o,"mixing_handle",[(2.2,0,handle_z),(4.7,0,handle_z+.35),(8.5,0,handle_z+1.3)],5.5,"stainless")
 cube(o,"lever_grip",(3.4,1.8,.9),(8.7,0,handle_z+1.3),p["finish"],.8)
 cylinder(o,"hot_cold_marker",.42,.3,(8.7,0,handle_z+1.8),"glass_opal",16,.1)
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
  register(family,form,fn,params,md,[{"relation":mount,"description":"Illustrative model; actual installation needs engineering verification."}],catalog_label_params=[k for k in ("width","height","finish") if k in params])
