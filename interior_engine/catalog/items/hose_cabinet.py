"""Windows S1 #93 hose_cabinet/ground, physically distinct assembly; all geometry in cm.

2026-11-14 form QA round 2 (standalone generator, no longer forwards to _win_batch_84_93):
the front was open (no door), handles sat on the side panels, the reel and bracket floated in
the open frame and the all-black box clashed with the warm palette. Now: a closed carcass
(side walls, back, floor, overhanging roof, four feet) with a hinged front door made of a
finish-coloured frame filled with horizontal oak louvre slats (vented, warm), two barrel hinges
on the left stile and a vertical pull on the right stile. Inside, the reel sits on an axle that
spans wall to wall; the hose leaves through a grommet in the right wall, drops down the outside
and ends in a spray nozzle parked in a holster bracket fixed to that wall. Front faces -Y.
"""
import math
import bpy
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items import _win_batch_84_93 as base


def _b(o,n,s,c,m,bev=1.6):
    return cube(o,n,s,c,m,bevel_mm=bev)


def _cyl_x(o,n,r,length,c,m,verts=40,bev=.8):
    ob=cylinder(o,n,r,length,c,m,vertices=verts,bevel_mm=bev)
    ob.rotation_euler[1]=math.pi/2
    return ob


def _torus_x(o,n,r,th,c,m):
    bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=10,major_radius=r/100,minor_radius=th/100,
                                     location=tuple(v/100 for v in c))
    ob=attach(bpy.context.object,o,n)
    ob.rotation_euler[1]=math.pi/2
    ob.data.materials.append(create(m))
    return ob


def _arc(x,cy_,cz,r,a0,a1,step=12):
    """Points on a circular arc in the Y-Z plane (angles in degrees, 0 = +Y, 90 = +Z)."""
    n=max(2,int(abs(a1-a0)/step));out=[]
    for k in range(n+1):
        t=math.radians(a0+(a1-a0)*k/n)
        out.append((x,cy_+r*math.cos(t),cz+r*math.sin(t)))
    return out


def _clad_side(o,side,x_face,sgn,y0,y1,z0,z1,m):
    """Finish frame + horizontal oak boards on a side wall; sgn=+1 builds toward +X."""
    ft,bt,fw=.9,.6,4.0
    fx=x_face+sgn*(ft/2-.05);bx=x_face+sgn*(bt/2-.05)
    _b(o,"side_frame_front_"+side,(ft,fw,z1-z0),(fx,y0+fw/2,(z0+z1)/2),m,1)
    _b(o,"side_frame_back_"+side,(ft,fw+.9,z1-z0),(fx,y1-fw/2+.45,(z0+z1)/2),m,1)
    for nm,z in (("bottom",z0+fw/2),("top",z1-fw/2)):
        _b(o,"side_frame_%s_%s"%(nm,side),(ft,y1-y0-2*fw+.6,fw),(fx,(y0+y1)/2,z),m,1)
    iz0,iz1=z0+fw,z1-fw;n=max(3,int(round((iz1-iz0)/9.0)));gap=.6
    bh=(iz1-iz0-gap*(n+1))/n
    for i in range(n):
        z=iz0+gap+bh/2+i*(bh+gap)
        _b(o,"side_board_%s_%02d"%(side,i),(bt,y1-y0-2*fw+.6,bh),(bx,(y0+y1)/2,z),"oak",1.2)


def generate(p):
    o=root("hose_cabinet_ground");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    ext=5.0                         # roof overhang each side; right side room for outlet, hose loop and holster
    roof_t=4.0;foot=3.0;wt=2.5
    cx0,cx1=-w/2+ext,w/2-ext        # carcass outer faces (roof overhangs to the bbox)
    cw=cx1-cx0
    dt=2.2                          # overlay door thickness
    yf,yb=-d/2+2.5,d/2-1.0          # door front face (behind the roof overhang) and carcass back
    yc=yf+dt                        # carcass front edge, the door closes against it
    cd=yb-yc;cy=(yc+yb)/2
    zb,zt=foot,h-roof_t
    # feet, floor, walls, back, roof
    for sx in (-1,1):
        for sy in (-1,1):
            _b(o,"foot_%d_%d"%(sx,sy),(5.0,5.0,foot+.1),(sx*(cw/2-4),cy+sy*(cd/2-4),(foot+.1)/2),"rubber_black",1)
    _b(o,"floor",(cw,cd,2.5),(0,cy,zb+1.25),m,1.5)
    for side,x in (("left",cx0+wt/2),("right",cx1-wt/2)):
        _b(o,"side_wall_"+side,(wt,cd,zt-zb),(x,cy,(zb+zt)/2),m,1.5)
    _b(o,"back_wall",(cw-2*wt+.4,wt,zt-zb),(0,yb-wt/2,(zb+zt)/2),m,1)
    _b(o,"roof",(w,d,roof_t),(0,0,h-roof_t/2),m,3)
    _b(o,"roof_drip_edge",(w-1.0,d-1.0,1.2),(0,0,h-roof_t-.5),m,.5)
    # side and back cladding: finish frame with horizontal oak boards (matches the door louvres)
    _clad_side(o,"left",cx0,-1,yc,yb,zb,zt+.3,m)
    _clad_side(o,"right",cx1,1,yc,yb,zb,zt+.3,m)
    bfy=yb+.85/2-.05;bby=yb+.55/2-.05;bz0,bz1=zb+.05,zt+.25;fw=4.0
    for nm,x in (("left",cx0-.4+fw/2),("right",cx1+.4-fw/2)):
        _b(o,"back_frame_"+nm,(fw,.85,bz1-bz0),(x,bfy,(bz0+bz1)/2),m,1)
    for nm,z in (("bottom",bz0+fw/2),("top",bz1-fw/2)):
        _b(o,"back_frame_"+nm,(cw+.8-2*fw+.6,.85,fw),(0,bfy,z),m,1)
    iz0,iz1=bz0+fw,bz1-fw;nb=max(3,int(round((iz1-iz0)/9.0)));gap=.6;bh=(iz1-iz0-gap*(nb+1))/nb
    for i in range(nb):
        _b(o,"back_board_%02d"%i,(cw+.8-2*fw+.6,.55,bh),(0,bby,iz0+gap+bh/2+i*(bh+gap)),"oak",1.2)
    # hinged front door: finish-coloured frame + two louvre panels of angled oak slats
    dy=yf+dt/2
    dz0,dz1=zb+2.5,zt
    dw=cw-.4;st=6.0;mid=(dz0+dz1)/2;mr=st*.8
    for side,x in (("left",-dw/2+st/2),("right",dw/2-st/2)):
        _b(o,"door_stile_"+side,(st,dt,dz1-dz0),(x,dy,(dz0+dz1)/2),m,1.2)
    for side,z in (("bottom",dz0+st/2),("top",dz1-st/2)):
        _b(o,"door_rail_"+side,(dw-2*st+.6,dt,st),(0,dy,z),m,1.2)
    _b(o,"door_mid_rail",(dw-2*st+.6,dt,mr),(0,dy,mid),m,1.2)
    ang=math.radians(40);chord,sth=3.6,.8
    ext_z=chord*math.cos(ang)+sth*math.sin(ang)
    slat_w=dw-2*st+.6
    for sec,(a,b) in (("lower",(dz0+st,mid-mr/2)),("upper",(mid+mr/2,dz1-st))):
        ns=max(3,int(round((b-a)/3.0)));pitch=(b-a)/ns
        for i in range(ns):
            z=a+pitch*(i+.5)
            s=_b(o,"door_louvre_%s_%02d"%(sec,i),(slat_w,sth,chord),(0,dy+.4,z),"oak",.5)
            s.rotation_euler[0]=-ang
        # dark insect mesh behind each louvre panel so the vent reads as a closed, shaded opening
        _b(o,"door_vent_mesh_"+sec,(slat_w,.3,b-a+1.0),(0,dy+2.15,(a+b)/2),"rubber_black",0)
    for side,z in (("upper",dz1-st*1.6),("lower",dz0+st*1.6)):
        cylinder(o,"door_hinge_"+side,.7,5.0,(cx0+.3,yf-.4,z),"stainless",vertices=24,bevel_mm=.4)
    _b(o,"door_pull",(1.6,1.2,18.0),(dw/2-st/2,yf-1.5,mid+6),"stainless",.6)
    for k,z in enumerate((mid-3.0,mid+15.0)):
        _b(o,"door_pull_post_%d"%k,(1.0,1.1,1.0),(dw/2-st/2,yf-.45,z),"stainless",.3)
    # interior reel: axle wall to wall, hub, flanges and hose coils
    rz=zb+(zt-zb)*.55;ry=cy
    rr=min(cd*.40,18.0)
    _cyl_x(o,"reel_axle",1.2,cw-2*wt+.4,(0,ry,rz),"stainless",24,.4)
    hub=min(rr*.45,8.0)
    _cyl_x(o,"reel_hub",hub,cw*.46,(0,ry,rz),"metal_light",48,1)
    for side,x in (("left",-cw*.24),("right",cw*.24)):
        _cyl_x(o,"reel_flange_"+side,rr,1.0,(x,ry,rz),"metal_light",48,.6)
    nc=8;pitch_x=(cw*.46-2.0)/nc
    for i in range(nc):
        x=-cw*.23+1.0+pitch_x*(i+.5)
        _torus_x(o,"hose_coil_%02d"%i,hub+1.0+(i%2)*.4,.9,(x,ry,rz),"leaf_dark")
    # hose leaves the reel through a brass bulkhead outlet on the right cladding, sags in a loop
    # and comes back up into a brass spray nozzle seated in a stainless holster screwed to the side
    xs=cx1+.55                      # outer face of the right cladding boards
    gz=rz-hub-2.0;gy=cy+8.0
    _cyl_x(o,"outlet_flange",2.4,.7,(xs+.3,gy,gz),"brass",40,.3)
    hx=xs+2.1;hy=gy-15.0
    _cyl_x(o,"outlet_spigot",1.25,2.0,(xs+1.25,gy,gz),"brass",32,.3)
    _cyl_x(o,"outlet_nut",1.45,.8,(xs+1.0,gy,gz),"brass",6,.2)
    # 90-degree brass elbow turns the outlet downward so the hose leaves without a kink
    cylinder(o,"outlet_elbow",1.25,4.3,(hx,gy,gz-.8),"brass",vertices=32,bevel_mm=.4)
    line(o,"hose_inner",[(cw*.20,ry,rz-hub-.6),(cx1-wt-1.0,gy,gz),(xs+1.0,gy,gz)],9,"leaf_dark")
    hz0=gz-14.0
    # hanging loop built from straight runs and large-radius arcs (bend radius 3-4.5 cm, no kinks):
    # down from the elbow, a U at the bottom, up the far arm, a gooseneck and down into the nozzle
    za,zg=gz-21.0,gz-3.0
    path=[(hx,gy,gz-1.5)]+_arc(hx,gy-4.5,za,4.5,0,-180)+_arc(hx,gy-12.0,zg,3.0,0,180)+[(hx,hy,gz-4.2)]
    line(o,"hose_outlet",path,9,"leaf_dark")
    _b(o,"holster_backplate",(.45,6.0,13.0),(xs+.17,hy,hz0+3.5),"stainless",.4)
    for k,z in enumerate((hz0-1.5,hz0+8.5)):
        _cyl_x(o,"holster_screw_%d"%k,.45,.4,(xs+.5,hy,z),"stainless",16,.15)
    _b(o,"holster_cup",(3.4,4.4,6.5),(xs+.35+1.7,hy,hz0+2.5),"stainless",.8)
    cylinder(o,"spray_nozzle_body",1.45,8.0,(hx,hy,hz0+4.5),"brass",vertices=32,bevel_mm=.6)
    cylinder(o,"spray_nozzle_grip",1.6,2.2,(hx,hy,hz0+7.0),"rubber_black",vertices=32,bevel_mm=.4)
    cylinder(o,"hose_coupling",1.2,2.4,(hx,hy,hz0+9.4),"brass",vertices=6,bevel_mm=.3)
    return base.meta(o,w,d,h,None,parts={"cabinet":"closed carcass with hinged louvred front door, roof and feet",
        "mechanism":"reel on a wall-to-wall axle with hose loops","hose":"exits through a brass bulkhead outlet, hangs in a loop to a holstered brass spray nozzle"})


def install(register):
    w,d,h=78,48,111
    params={
        "width":number("width",w,round(w*.82,1),round(w*1.18,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.82,1),round(d*1.18,1),"Physical overall depth (cm)"),
        "height":number("height",h,round(h*.85,1),round(h*1.15,1),"Physical overall height (cm)"),
        "finish":choice("metal_dark",base.FIN,"Outdoor frame or body native PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
      "mount":"floor","role":"outdoor_garden",
      "clearance_cm":{"front":40,"side":15,"behind":8},"support_surfaces":[],
      "description":"hose_cabinet/ground, real assembled structural parts with functional shape and explicit physical constraints. Reference asset not safety/load certified."}
    register("hose_cabinet","ground",generate,params,metadata,[{"relation":"floor",
      "description":"Verify real support, anchoring and clearance independently; this is visual outdoor reference only."}],
      catalog_label_params=["width","depth","height","finish"])
