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
from interior_engine.catalog.items.tableware import material_variant,use_material

# 2026-11-18 repair r11: the r2 mechanism sat at x=+/-0.36w under a 75 cm board, so in three-quarter
# views the board looked offset from a small dark frame, the light floor read as a grey pad and the
# fold arms were hidden. The mechanism now fills the tray footprint: a closed base frame (two side
# rails + front and rear cross tubes) directly under the two tray brackets at x=+/-(w/2-4.5), joined
# on each side by a visible scissor (X) pair of satin-steel arms with hinge knuckles at all four
# ends and a centre pivot bolt. Every part touches the next one (bracket -> knuckle -> arm -> knuckle
# -> rail), the tray overhangs the frame evenly by ~3 cm. Frame steel is a Form-local satin
# graphite (lower roughness, readable sheen) instead of flat metal_dark.


def _b(o,n,s,c,m,bev=.7):
    return cube(o,n,s,c,m,bevel_mm=bev)


def _knuckle(o,n,c,length,r=.8,mat="stainless"):
    k=cylinder(o,n,r,length,c,mat,vertices=24,bevel_mm=.4)
    k.rotation_euler[1]=math.pi/2
    return k


def generate(p):
    w,d,h,m=base.D(p);o=root("keyboard_tray_foldaway")
    steel=material_variant("metal_dark","keyboard_tray_graphite_satin_r11",color="#55575A",rough=.27)
    arm_steel=material_variant("stainless","keyboard_tray_arm_satin_r11",rough=.24)
    bt=1.8                           # tray board thickness
    zt0=h-bt                         # underside of the tray board
    # keyboard surface: clear board on top, rounded wrist edge and front fascia
    _b(o,"tray_board",(w,d-1.5,bt),(0,.75,h-bt/2),m,3)
    _b(o,"wrist_edge",(w,1.5,bt),(0,-d/2+.75,h-bt/2),m,7)
    _b(o,"front_fascia",(w-4,1.4,2.6),(0,-d/2+1.9,zt0-1.3),m,1.5)
    x0=w/2-4.5                       # rail / bracket / arm line (tray overhang ~3 cm)
    rw=3.0                           # rail and bracket width (x)
    rh=1.6                           # base rail height
    yr=d/2-2.0                       # cross tube centre lines (front / rear)
    bh=.8                            # tray bracket thickness
    zb_top=zt0-bh                    # underside of the brackets
    kr=.8                            # knuckle radius
    za=zb_top-kr+.1                  # upper hinge axis (knuckle touches the bracket)
    zb=rh+kr-.1                      # lower hinge axis (knuckle sits on the rail)
    ya=d*.30                         # hinge spread along y
    parts=[]
    for sgn,side in ((-1,"left"),(1,"right")):
        x=sgn*x0
        # flat steel bracket screwed under the tray, full rail length
        parts.append(_b(o,"tray_bracket_"+side,(rw,2*yr-2.0,bh),(x,0,zt0-bh/2),"metal_dark",.4))
        # base side rail (closed rectangular frame with the cross tubes below)
        parts.append(_b(o,"base_rail_"+side,(rw,2*yr+2.0,rh),(x,0,rh/2),"metal_dark",.5))
        # scissor pair: arm 0 front-top -> rear-bottom (inner), arm 1 rear-top -> front-bottom (outer)
        L=math.hypot(2*ya,za-zb)+2*kr
        for k,(y_top,y_bot,dx) in enumerate(((-ya,ya,-.55),(ya,-ya,.55))):
            arm=_b(o,"fold_arm_%s_%d"%(side,k),(1.0,L,1.8),(x+sgn*dx,0,(za+zb)/2),"stainless",.3)
            arm.rotation_euler[0]=math.atan2(zb-za,y_bot-y_top)
            use_material(arm,arm_steel)
        for k,(yy,zz,tag) in enumerate(((-ya,za,"top"),(ya,za,"top"),(-ya,zb,"bottom"),(ya,zb,"bottom"))):
            _knuckle(o,"arm_hinge_%s_%s_%d"%(tag,side,k),(x,yy,zz),rw+.4)
        _knuckle(o,"scissor_pivot_"+side,(x,0,(za+zb)/2),rw+.8,r=.6)
    # front and rear cross tubes close the base frame (ends run into the side rails)
    parts.append(_b(o,"front_cross_tube",(2*x0,1.8,rh),(0,-yr,rh/2),"metal_dark",.5))
    parts.append(_b(o,"rear_mount_crossbar",(2*x0,1.8,rh),(0,yr,rh/2),"metal_dark",.5))
    for ob in parts:use_material(ob,steel)
    return base.F(o,"foldaway keyboard tray: oak top on two full-length steel brackets, scissor fold arms with hinge knuckles and centre pivots, closed steel base frame")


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
