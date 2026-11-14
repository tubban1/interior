"""Independent S1 parametric form home_climbing_wall/panel, Windows slots 121-130.

2026-11-14 form QA round 2 (standalone generator, no longer forwards to _win_batch_121_130):
every hold was an identical sage half-disc, the right-column holds clipped into the black side
post and the hold cylinders poked through the back of the panel. Now: a full-width plywood
panel faces -Y with a grid of flush T-nut inserts; the steel frame (two outer uprights, centre
stud and cross rails) sits entirely BEHIND the panel, with floor outriggers and diagonal rear
braces that fill the declared depth. Sixteen bolt-on holds of four shapes (domed jugs, slopers,
pinch cones and crimp edges) in five resin colours and several sizes are placed by a fixed seed
inside the panel area; every hold is embedded at most 1.5 cm into the 2.2 cm panel, so nothing
reaches the back face.
"""
import math
import random
import bpy
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items import _win_batch_121_130 as base

HOLD_COLOURS=("terracotta","lacquer_sage","ceramic_charcoal","lacquer_cream","ceramic_sage")


def _b(o,n,s,c,m,bev=.7):
    return cube(o,n,s,c,m,bevel_mm=bev)


def _ellipsoid(o,n,radii,c,mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1,location=tuple(v/100 for v in c))
    ob=attach(bpy.context.object,o,n)
    ob.scale=tuple(r/100 for r in radii)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for poly in ob.data.polygons:poly.use_smooth=True
    ob.data.materials.append(create(mat))
    return ob


def _cone_y(o,n,r1,r2,depth,c,mat):
    # axis along -Y: wide base on the panel, narrow tip towards the climber
    bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r1/100,radius2=r2/100,depth=depth/100,
                                    location=tuple(v/100 for v in c))
    ob=attach(bpy.context.object,o,n)
    ob.rotation_euler[0]=math.pi/2
    for poly in ob.data.polygons:poly.use_smooth=True
    ob.data.materials.append(create(mat))
    return ob


def generate(p):
    w,d,h,m=base.D(p);o=root("home_climbing_wall_panel")
    pt=2.2                           # plywood thickness
    yp=-d/2+6.0                      # panel front face (holds occupy the 6 cm in front of it)
    ypb=yp+pt                        # panel back face
    fd=6.0                           # frame member depth behind the panel
    pz0=3.0
    _b(o,"plywood_panel",(w,pt,h-pz0),(0,yp+pt/2,(pz0+h)/2),m,1.5)
    # steel frame entirely behind the panel
    ux=w/2-4.0
    for side,x in (("left",-ux),("right",ux)):
        _b(o,"frame_upright_"+side,(6.0,fd,h),(x,ypb+fd/2,h/2),"metal_dark",1)
    _b(o,"frame_centre_stud",(5.0,fd*.8,h-pz0),(0,ypb+fd*.4,(pz0+h)/2),"metal_dark",1)
    for i,z in enumerate((pz0+3.0,h*.36,h*.68,h-3.0)):
        _b(o,"frame_cross_rail_%d"%i,(2*ux,fd*.8,5.0),(0,ypb+fd*.4,z),"metal_dark",1)
    # floor outriggers and diagonal rear braces fill the declared depth
    for side,x in (("left",-ux),("right",ux)):
        fy0=yp;fy1=d/2
        _b(o,"floor_outrigger_"+side,(6.0,fy1-fy0,5.0),(x,(fy0+fy1)/2,2.5),"metal_dark",1)
        _b(o,"outrigger_end_pad_"+side,(7.0,4.0,.8),(x,fy1-2.0,.4),"rubber_black",.5)
        line(o,"rear_brace_"+side,[(x,ypb+fd-1.0,h*.42),(x,d/2-3.0,5.0)],18,"metal_dark")
    # flush T-nut inserts on the panel face
    cols,rows=6,14
    for j in range(rows):
        for i in range(cols):
            x=-w*.40+i*(w*.80)/(cols-1)
            z=pz0+10.0+j*(h-pz0-20.0)/(rows-1)
            tn=cylinder(o,"t_nut_%02d_%d"%(j,i),.7,.3,(x,yp+.05,z),"metal_dark",vertices=12,bevel_mm=0)
            tn.rotation_euler[0]=math.pi/2
    # sixteen bolt-on holds, fixed seed, varied shape/size/colour, never reaching the back face
    rnd=random.Random(20261114)
    shapes=("jug","sloper","pinch","crimp")
    nh=16;xr=w/2-10.0
    for k in range(nh):
        row=k//4;col=k%4
        z=pz0+20.0+row*(h-pz0-40.0)/3+rnd.uniform(-h*.03,h*.03)
        x=-xr+col*(2*xr)/3+rnd.uniform(-w*.06,w*.06)
        x=max(-xr,min(xr,x))
        shape=shapes[(k*3+row)%4]
        mat=HOLD_COLOURS[(k*2+col)%len(HOLD_COLOURS)]
        s=rnd.uniform(.8,1.25)
        n="hold_%02d_%s"%(k,shape)
        if shape=="jug":
            ry=3.4;r=4.2*s
            ob=_ellipsoid(o,n,(r,ry,r*.8),(x,yp-ry+1.4,z),mat);front=yp-2*ry+1.4
        elif shape=="sloper":
            ry=2.6;r=6.5*s
            ob=_ellipsoid(o,n,(r,ry,r*.75),(x,yp-ry+1.4,z),mat);front=yp-2*ry+1.4
        elif shape=="pinch":
            dep=4.2
            ob=_cone_y(o,n,3.4*s,1.3*s,dep,(x,yp-dep/2+1.2,z),mat);front=yp-dep+1.2
        else:
            ob=_b(o,n,(9.0*s,3.6,2.6*s),(x,yp-1.8+1.2,z),mat,9);front=yp-3.6+1.2
        ob.rotation_euler[1]=rnd.uniform(-.5,.5) if shape!="pinch" else 0.0
        bolt=cylinder(o,"hold_bolt_%02d"%k,.6,.4,(x,front+.15,z),"metal_dark",vertices=12,bevel_mm=.3)
        bolt.rotation_euler[0]=math.pi/2
    return base.F(o,"climbing panel with 16 varied bolt-on holds (jugs, slopers, pinches, crimps), T-nut grid, rear steel frame, floor outriggers and braces")


def install(register):
    w,d,h=120,35,240
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for home_climbing_wall/panel; reference asset only, no safety certification."}
    register("home_climbing_wall","panel",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
