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
from interior_engine.catalog.modeling import root,cube,cylinder,soft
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


# 2026-11-19 repair r13: rebuilt as an under-desk tray (board at the bottom, mechanism above).
# 2026-11-19 repair r15: the r13 slides/flanges/cross rail read as black plates floating over the
# board with no visible fold mechanism, and the pad and wrist rest read as flat slabs. Now each
# side carries a legible parallelogram fold-away linkage: a board bracket (foot plate screwed to the
# oak + vertical cheek) -> two parallel flat steel arms on stainless hinge knuckles with bolt caps ->
# a desk hanger cheek welded to an L mounting plate with exposed screw heads at the desk underside
# (z=h). A square cross tube ends inside the two hanger cheeks. Wrist rest = rubber base + leather
# cushion + crowned bolster; mouse pad = rubber base with a fabric top (visible border).
def _arm(o,n,x,a,b,mat,t=.6,hh=1.8,ext=.8):
    dy,dz=b[0]-a[0],b[1]-a[1];L=math.hypot(dy,dz)
    ob=_b(o,n,(t,L+2*ext,hh),(x,(a[0]+b[0])/2,(a[1]+b[1])/2),mat,.5)
    ob.rotation_euler[0]=math.atan2(dz,dy)
    return ob


def generate(p):
    w,d,h,m=base.D(p);o=root("keyboard_tray_foldaway")
    steel=material_variant("metal_dark","keyboard_tray_graphite_satin_r15",color="#6A6D71",rough=.3)
    bt=1.8                                   # tray board thickness (z 0..bt)
    _b(o,"tray_board",(w,d,bt),(0,0,bt/2),m,3)
    kx0,kx1=-w/2+2.0,w/2-27.0                # keyboard zone (left)
    mx0,mx1=w/2-25.0,w/2-6.0                 # mouse zone (right)
    # wrist rest: non-slip rubber base, leather cushion, crowned leather bolster on top
    L=kx1-kx0;yr=-d/2+3.8;xc=(kx0+kx1)/2
    _b(o,"wrist_rest_base",(L+.4,6.2,.5),(xc,yr,bt+.2),"rubber_black",.2)
    soft(o,"wrist_rest",(L,5.8,1.6),(xc,yr,bt+.4+.8),"leather_black",1.0)
    cr=cylinder(o,"wrist_rest_crown",1.2,L-1.6,(xc,yr,bt+1.6),"leather_black",vertices=32,bevel_mm=3)
    cr.rotation_euler[1]=math.pi/2;cr.scale[0]=1.0;cr.scale[1]=2.0
    # mouse pad: rubber base with a fabric top inset so a dark border shows
    pd=d-9.0;yc=-.5
    _b(o,"mouse_pad_base",(mx1-mx0,pd,.3),((mx0+mx1)/2,yc,bt+.1),"rubber_black",.4)
    cloth=_b(o,"mouse_pad",(mx1-mx0-.6,pd-.6,.25),((mx0+mx1)/2,yc,bt+.3),"fabric_ink",.5)
    use_material(cloth,material_variant("fabric_ink","keyboard_tray_mousepad_cloth_r15",color="#2A2D33",ramp=("#1C1F24","#3A3F48"),rough=.95))
    _b(o,"rear_keyboard_stop",(w-7.0,1.6,1.8),(0,d/2-.8,bt+.85),m,1.5)
    # fold-away parallelogram geometry in the (y,z) plane
    xs=w/2-2.0                               # bracket / hanger cheek centre line
    zl,zu=bt+1.6,h-2.0                       # lower / upper pivot heights
    A1,A2=(-d/2+10.5,zl),(-d/2+21.5,zl)      # board-side pivots
    B1,B2=(A2[0],zu),(A2[0]+11.0,zu)         # desk-side pivots
    parts=[];shiny=[]
    for sgn,side in ((-1,"left"),(1,"right")):
        x=sgn*xs
        # board bracket: foot plate screwed to the oak + vertical cheek
        by0,by1=A1[0]-2.0,A2[0]+2.0
        parts.append(_b(o,"bracket_foot_"+side,(3.2,by1-by0,.4),(sgn*(xs-1.3),(by0+by1)/2,bt+.15),"metal_dark",.15))
        parts.append(_b(o,"bracket_cheek_"+side,(.6,by1-by0,zl+1.2-(bt-.1)),(x,(by0+by1)/2,(bt-.1+zl+1.2)/2),"metal_dark",.25))
        for k,yy in enumerate((by0+1.2,(by0+by1)/2,by1-1.2)):
            shiny.append(cylinder(o,"bracket_screw_%s_%d"%(side,k),.35,.2,(sgn*(xs-1.9),yy,bt+.42),"stainless",vertices=16,bevel_mm=.5))
        # desk hanger: L mounting plate (top at h) + vertical cheek
        hy0,hy1=B1[0]-1.5,B2[0]+1.5
        zt=h-.8                                # mounting plate underside
        parts.append(_b(o,"desk_mount_plate_"+side,(5.0,hy1-hy0+.5,.5),(sgn*(xs-2.0),(hy0+hy1)/2,zt+.25),"metal_dark",.15))
        parts.append(_b(o,"hanger_cheek_"+side,(.6,hy1-hy0,zt+.1-(zu-1.4)),(x,(hy0+hy1)/2,(zt+.1+zu-1.4)/2),"metal_dark",.25))
        for k,yy in enumerate((hy0+1.2,(hy0+hy1)/2,hy1-1.2)):
            shiny.append(cylinder(o,"desk_screw_%s_%d"%(side,k),.45,.35,(sgn*(xs-3.0),yy,h-.175),"stainless",vertices=16,bevel_mm=.6))
        # two parallel fold arms just outboard of the cheeks
        xa=sgn*(xs+.55)
        parts.append(_arm(o,"fold_arm_front_"+side,xa,A1,B1,"metal_dark"))
        parts.append(_arm(o,"fold_arm_rear_"+side,xa,A2,B2,"metal_dark"))
        # hinge knuckles through cheek + arm, with outer bolt caps
        for n,(yy,zz) in (("a1",A1),("a2",A2),("b1",B1),("b2",B2)):
            kn=_knuckle(o,"hinge_knuckle_%s_%s"%(side,n),(sgn*(xs+.45),yy,zz),1.9)
            shiny.append(kn)
            cap=_knuckle(o,"hinge_bolt_cap_%s_%s"%(side,n),(sgn*(xs+1.5),yy,zz),.4,r=.5)
            shiny.append(cap)
    # square cross tube between the hanger cheeks (ends sunk .1 into each cheek)
    parts.append(_b(o,"hanger_cross_tube",(2*(xs-.3)+.2,1.6,1.6),(0,(B1[0]+B2[0])/2,zu-.4),"metal_dark",.4))
    for ob in parts:use_material(ob,steel)
    return base.F(o,"under-desk fold-away keyboard tray: oak tray with crowned wrist rest, fabric mouse pad and rear stop, two parallelogram fold linkages (board brackets, parallel steel arms on hinge knuckles, desk hangers on screw-on mounting plates) and a cross tube")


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
