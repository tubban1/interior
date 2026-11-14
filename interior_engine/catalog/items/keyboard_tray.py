"""Independent S1 parametric form keyboard_tray/foldaway, Windows slots 121-130.

2026-11-14 form QA round 2 (standalone generator, no longer forwards to _win_batch_121_130):
the black rail frame lay on top of the tray blocking the keyboard area and the fold arms were
hairline. The keyboard surface is now the top of the assembly (clear oak board with a rounded
front wrist edge and a front fascia), and the whole mechanism sits underneath: two tray
brackets screwed to the underside, two pairs of flat parallelogram fold arms (flat steel
bars, 1.6 cm deep) with barrel hinge knuckles at both ends, two telescopic drawer slides (outer channel plus
inner slide) at the bottom and a rear mounting cross-bar joining the slides. Front faces -Y.
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items import _win_batch_121_130 as base


def _b(o,n,s,c,m,bev=.7):
    return cube(o,n,s,c,m,bevel_mm=bev)


def _knuckle(o,n,c,length,r=.7):
    k=cylinder(o,n,r,length,c,"stainless",vertices=24,bevel_mm=.4)
    k.rotation_euler[1]=math.pi/2
    return k


def generate(p):
    w,d,h,m=base.D(p);o=root("keyboard_tray_foldaway")
    bt=1.8                           # tray board thickness
    zt0=h-bt                         # underside of the tray board
    # keyboard surface: clear board on top, rounded wrist edge and front fascia
    _b(o,"tray_board",(w,d-1.5,bt),(0,.75,h-bt/2),m,3)
    _b(o,"wrist_edge",(w,1.5,bt),(0,-d/2+.75,h-bt/2),m,7)
    _b(o,"front_fascia",(w-4,1.4,2.6),(0,-d/2+1.9,zt0-1.3),m,1.5)
    # mechanism under the tray, kept inside x = +/- ax
    ax=w*.36
    rail_h=2.4;zr1=rail_h            # slide channels sit on z=0
    bw=2.6                           # arm / bracket width (x)
    for sgn,side in ((-1,"left"),(1,"right")):
        x=sgn*ax
        _b(o,"tray_bracket_"+side,(bw+.8,d*.62,.6),(x,-d*.06,zt0-.3),"metal_dark",.4)
        _b(o,"slide_outer_channel_"+side,(3.4,d-1.0,rail_h),(x,.5,rail_h/2),"metal_dark",.5)
        _b(o,"slide_inner_"+side,(2.2,d*.80,1.0),(x,-d*.06,rail_h+.5),"metal_light",.3)
        # parallelogram fold arms: tray bracket hinge (front) down-back to slide carriage hinge
        for k,(ya,yb) in enumerate(((-d*.30,-d*.02),(-d*.04,d*.24))):
            za,zb=zt0-.6-.7,rail_h+1.0+.7
            L=math.hypot(yb-ya,za-zb)
            arm=_b(o,"fold_arm_%s_%d"%(side,k),(.9,L,1.6),(x,(ya+yb)/2,(za+zb)/2),"metal_dark",.3)
            arm.rotation_euler[0]=math.atan2(zb-za,yb-ya)
            _knuckle(o,"arm_hinge_top_%s_%d"%(side,k),(x,ya,za),bw+.6)
            _knuckle(o,"arm_hinge_bottom_%s_%d"%(side,k),(x,yb,zb),bw+.6)
    # rear mounting cross-bar joining the two slides, front stop bar
    _b(o,"rear_mount_crossbar",(2*ax+3.4,3.0,1.6),(0,d/2-1.5,.8),"metal_dark",.5)
    _b(o,"front_stop_bar",(2*ax+3.4,1.6,1.0),(0,-d/2+1.8,.5),"metal_dark",.4)
    return base.F(o,"foldaway keyboard tray: clear top surface, parallelogram fold arms, telescopic slides and rear mount under it")


def install(register):
    w,d,h=75,35,12
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for keyboard_tray/foldaway; reference asset only, no safety certification."}
    register("keyboard_tray","foldaway",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
