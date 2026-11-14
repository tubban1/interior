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


def generate(p):
    o=root("hose_cabinet_ground");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    ext=3.0                         # room on the right for the external hose and nozzle holster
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
            _b(o,"foot_%d_%d"%(sx,sy),(5.0,5.0,foot),(sx*(cw/2-4),cy+sy*(cd/2-4),foot/2),"rubber_black",1)
    _b(o,"floor",(cw,cd,2.5),(0,cy,zb+1.25),m,1.5)
    for side,x in (("left",cx0+wt/2),("right",cx1-wt/2)):
        _b(o,"side_wall_"+side,(wt,cd,zt-zb),(x,cy,(zb+zt)/2),m,1.5)
    _b(o,"back_wall",(cw-2*wt+.4,wt,zt-zb),(0,yb-wt/2,(zb+zt)/2),m,1)
    _b(o,"roof",(w,d,roof_t),(0,0,h-roof_t/2),m,3)
    # hinged front door: finish-coloured frame + horizontal oak louvre slats
    dy=yf+dt/2
    dz0,dz1=zb+2.5,zt
    dw=cw-.4;st=6.0
    for side,x in (("left",-dw/2+st/2),("right",dw/2-st/2)):
        _b(o,"door_stile_"+side,(st,dt,dz1-dz0),(x,dy,(dz0+dz1)/2),m,1.2)
    for side,z in (("bottom",dz0+st/2),("top",dz1-st/2)):
        _b(o,"door_rail_"+side,(dw-2*st+.6,dt,st),(0,dy,z),m,1.2)
    _b(o,"door_mid_rail",(dw-2*st+.6,dt,st*.8),(0,dy,(dz0+dz1)/2),m,1.2)
    ns=int((dz1-dz0-2*st)/4.2)
    lz0=dz0+st;lz1=dz1-st
    pitch=(lz1-lz0)/ns
    for i in range(ns):
        z=lz0+pitch*(i+.5)
        if abs(z-(dz0+dz1)/2)<st*.4+1.6:continue
        s=_b(o,"door_louvre_%02d"%i,(dw-2*st+.6,1.0,pitch*1.05),(0,dy,z),"oak",.6)
        s.rotation_euler[0]=math.radians(-35)
    for side,z in (("upper",dz1-st*1.6),("lower",dz0+st*1.6)):
        cylinder(o,"door_hinge_"+side,.7,5.0,(cx0+.3,yf-.4,z),"stainless",vertices=24,bevel_mm=.4)
    _b(o,"door_pull",(1.6,1.2,18.0),(dw/2-st/2,yf-.6,(dz0+dz1)/2+6),"stainless",.6)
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
    # hose leaves the reel, passes a grommet in the right wall and hangs outside to the nozzle
    gz=rz-hub-2.0;gy=yc+cd*.30
    _torus_x(o,"wall_grommet",1.5,.45,(cx1,gy,gz),"rubber_black")
    hx=cx1+1.3
    line(o,"hose_outlet",[(cw*.20,ry,rz-hub-.6),(cx1-wt-1.0,gy,gz),(cx1+.4,gy,gz),(hx,gy-.5,gz-3.0),
                          (hx,gy-2.0,zb+16.0),(hx,gy-6.0,zb+11.0)],9,"leaf_dark")
    _b(o,"nozzle_holster",(2.6,5.0,9.0),(cx1+1.3,gy-8.0,zb+10.0),"metal_dark",.8)
    _b(o,"spray_nozzle_body",(2.0,2.4,8.0),(hx,gy-6.0,zb+8.5),"lacquer_sage",.8)
    _b(o,"spray_nozzle_trigger",(1.2,1.0,3.5),(hx,gy-4.3,zb+9.0),"metal_dark",.4)
    return base.meta(o,w,d,h,None,parts={"cabinet":"closed carcass with hinged louvred front door, roof and feet",
        "mechanism":"reel on a wall-to-wall axle with hose loops","hose":"exits through right-wall grommet to a holstered spray nozzle"})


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
