"""Independent S1 parametric form children_desk/adjustable, Windows slots 101-110.

2026-11-14 form QA round 2: standalone generator (no longer forwards to the shared batch
builder). The previous build had an under-desk shelf pierced by the right column without any
support, a plain white rear block and only a thin apron as underframe, and the inner column
poked 3 cm above the declared height. Now: two T-foot telescoping columns (outer sleeve, inner
tube with adjustment holes and a clamp knob) carry a metal underframe (two side arms plus front
and rear crossbars) under the oak top; a low stretcher ties the columns; the book cubby hangs
between the crossbars on two oak cheeks screwed under the top (clear of both columns); the
rear pencil-stop lip is oak and profiled. Front faces -Y. All parts inside the declared bbox.
Visual reference only, no safety claim.
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items import _win_batch_101_110 as base


def _board(o,n,size,center,mat,bev=1.5):
    return cube(o,n,size,center,mat,bevel_mm=bev)


def _disc_y(o,n,r,t,c,mat):
    ob=cylinder(o,n,r,t,c,mat,vertices=32,bevel_mm=0)
    ob.rotation_euler[0]=math.pi/2
    return ob


def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("children_desk_adjustable")
    lip=2.5
    top_t=3.0
    tz1=h-lip;tz0=tz1-top_t            # work surface underside / top
    _board(o,"work_surface",(w,d,top_t),(0,0,tz0+top_t/2),m,2.5)
    # profiled oak pencil-stop lip at the rear edge (two stepped strips)
    _board(o,"rear_pencil_stop",(w-2,2.2,lip),(0,d/2-1.1,tz1+lip/2),m,4.0)
    _board(o,"pencil_groove_step",(w-2,1.6,lip*.45),(0,d/2-2.2-.8,tz1+lip*.45/2),m,2.0)
    # metal underframe
    fr_h=4.0;fz=tz0-fr_h/2
    xc=w*.40
    arm_w=5.0
    for s in (-1,1):
        _board(o,"frame_side_arm_%s"%("left" if s<0 else "right"),(arm_w,d*.84,fr_h),(s*xc,0,fz),"metal_dark",1.0)
    yfb=-d*.36;yrb=d*.40
    bar_len=2*xc-arm_w+.4
    _board(o,"frame_front_crossbar",(bar_len,3.0,fr_h-.6),(0,yfb,fz),"metal_dark",1.0)
    _board(o,"frame_rear_crossbar",(bar_len,3.0,fr_h-.6),(0,yrb,fz),"metal_dark",1.0)
    # T-foot telescoping columns
    foot_h=5.0
    outer=7.0;inner=5.4
    oz1=foot_h+(tz0-fr_h-foot_h)*.55
    for s in (-1,1):
        x=s*xc;tag="left" if s<0 else "right"
        _board(o,"floor_foot_%s"%tag,(8.0,d*.74,foot_h),(x,0,foot_h/2),"metal_dark",1.5)
        for yy in (-d*.33,d*.33):
            _board(o,"foot_glide_%s_%s"%(tag,"f" if yy<0 else "b"),(6.0,3.0,.6),(x,yy,.3),"rubber_black",.5)
        _board(o,"outer_column_%s"%tag,(outer,outer,oz1-foot_h+.2),(x,0,foot_h-.1+(oz1-foot_h+.2)/2),"metal_dark",1.0)
        _board(o,"outer_column_collar_%s"%tag,(outer+.8,outer+.8,1.6),(x,0,oz1-.8),"metal_dark",1.0)
        iz0=oz1-6.0;iz1=tz0-fr_h+.2
        _board(o,"inner_column_%s"%tag,(inner,inner,iz1-iz0),(x,0,(iz0+iz1)/2),"metal_light",1.0)
        for i in range(5):
            zh=oz1+3.0+i*(iz1-oz1-6.0)/4
            _disc_y(o,"height_hole_%s_%d"%(tag,i),.55,.2,(x,-inner/2-.05,zh),"rubber_black")
        _disc_y(o,"clamp_knob_%s"%tag,1.6,1.4,(x,-outer/2-.7,oz1-3.0),"stainless")
    # low stretcher between the outer columns
    _board(o,"column_stretcher",(2*xc-outer+.4,3.0,3.0),(0,0,foot_h+(oz1-foot_h)*.45),"metal_dark",1.0)
    # book cubby hung under the top between the crossbars, clear of the columns
    cw=min(w*.60,2*xc-outer-8.0)
    cy0=yfb+1.5+1.0;cy1=yrb-1.5-1.0
    cdp=cy1-cy0;ccy=(cy0+cy1)/2
    drop=12.0
    sz=tz0-drop
    sh_t=1.8
    _board(o,"cubby_shelf",(cw,cdp,sh_t),(0,ccy,sz+sh_t/2),m)
    for s in (-1,1):
        _board(o,"cubby_cheek_%s"%("left" if s<0 else "right"),(sh_t,cdp,drop+.1),(s*(cw/2-sh_t/2),ccy,sz+(drop+.1)/2),m)
    _board(o,"cubby_back",(cw-2*sh_t,1.2,drop-sh_t+.1),(0,cy1-.6,sz+sh_t+(drop-sh_t+.1)/2),m)
    set_dynamic(o,component_rules={"topology":"height-adjustable child desk: T-foot telescoping columns, metal underframe, hung book cubby and profiled rear lip",
                                   "material_slots":{"top":m,"frame":"metal_dark","inner_column":"metal_light"}},support_surfaces=[])
    return o


def install(register):
    w,d,h=110,65,92
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for children_desk/adjustable; reference asset only, no safety certification."}
    register("children_desk","adjustable",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
