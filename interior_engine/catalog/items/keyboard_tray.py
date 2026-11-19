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
def _arm(o,n,x,a,b,mat,t=.6,hh=2.2,ext=.8):
    dy,dz=b[0]-a[0],b[1]-a[1];L=math.hypot(dy,dz)
    ob=_b(o,n,(t,L+2*ext,hh),(x,(a[0]+b[0])/2,(a[1]+b[1])/2),mat,.5)
    ob.rotation_euler[0]=math.atan2(dz,dy)
    return ob


def generate(p):
    w,d,h,m=base.D(p);o=root("keyboard_tray_foldaway")
    steel=material_variant("metal_dark","keyboard_tray_graphite_satin_r15",color="#6A6D71",rough=.3)
    bt=1.8                                   # tray board thickness (z 0..bt)
    _b(o,"tray_board",(w,d,bt),(0,0,bt/2),m,3)
    # 2026-11-19 repair r17: full-width rounded oak front nosing and rear lip (flush-ish with the
    # board ends, 2 mm inset to avoid coplanar side faces) frame the work surface instead of the
    # old short inset strip; the keyboard zone is a light grey felt mat with a bound edge; the
    # mouse pad is a heathered cloth top with a woven stitched border on a rubber base.
    _b(o,"front_nosing",(w-.4,1.6,.9),(0,-d/2+.8,bt+.4),m,3)
    _b(o,"rear_lip",(w-.4,1.6,1.8),(0,d/2-.8,bt+.85),m,3)
    # 2026-11-19 repair r19: mats pulled 3 cm further in from both ends so the bracket feet and the
    # desk-side rails fix to bare oak (seen from above they no longer overlap the mat corners).
    kx0,kx1=-w/2+8.0,w/2-29.0                # keyboard zone (left, clear of the left bracket)
    mx0,mx1=w/2-26.0,w/2-8.0                 # mouse zone (right, clear of the right bracket)
    # wrist rest: non-slip rubber base, leather cushion, crowned leather bolster on top
    L=kx1-kx0;yr=-d/2+5.2;xc=(kx0+kx1)/2
    _b(o,"wrist_rest_base",(L+.4,6.2,.5),(xc,yr,bt+.2),"rubber_black",.2)
    soft(o,"wrist_rest",(L,5.8,1.6),(xc,yr,bt+.4+.8),"leather_black",1.0)
    cr=cylinder(o,"wrist_rest_crown",1.2,L-1.6,(xc,yr,bt+1.6),"leather_black",vertices=32,bevel_mm=3)
    cr.rotation_euler[1]=math.pi/2;cr.scale[0]=1.0;cr.scale[1]=2.0
    # keyboard mat: felt with a darker bound edge, between wrist rest and rear lip
    # 2026-11-19 repair r20: the work zone now ends at y=d/2-12 and the desk mounting plate sits
    # entirely behind it (over the bare rear strip of the oak), so the tray reads as deployed forward
    # of its mount instead of a keyboard mat buried under a steel plate.
    yb=d/2-12.0                              # rear edge of keyboard mat / mouse pad
    ky0,ky1=yr+3.6,yb
    # r19: keyboard mat and mouse pad share ONE fine-grained charcoal wool felt (dense small noise,
    # soft bump) so they read as a matched felt desk set instead of a grey concrete slab.
    felt=material_variant("wool_rug_charcoal","keyboard_tray_felt_mat_r19",color="#4A4C50",ramp=("#3E4044","#5A5D62"),rough=.96,noise_scale=900,bump_strength=.08)
    _b(o,"keyboard_mat_edge",(L,ky1-ky0,.3),(xc,(ky0+ky1)/2,bt+.1),"woven_binding_ink",.4)
    use_material(_b(o,"keyboard_mat",(L-.8,ky1-ky0-.8,.25),(xc,(ky0+ky1)/2,bt+.3),"wool_rug_charcoal",.5),felt)
    # mouse pad: rubber base, heathered cloth top, raised woven stitched border
    # r20: the mouse pad has its own darker, coarser felt (stronger bump) and felt stitching, so at
    # grazing angles it no longer reads as a pale metallic slab with a bright edge.
    pfelt=material_variant("wool_rug_charcoal","keyboard_tray_mousepad_felt_r20",color="#35373B",ramp=("#2C2E32","#45484D"),rough=1.0,noise_scale=500,bump_strength=.18)
    sfelt=material_variant("wool_rug_charcoal","keyboard_tray_mousepad_stitch_r20",color="#26282B",ramp=("#202225","#303236"),rough=1.0,noise_scale=1400,bump_strength=.12)
    py0_,py1_=-d/2+4.0,yb;pd=py1_-py0_;yc=(py0_+py1_)/2;mxc=(mx0+mx1)/2;mw=mx1-mx0
    _b(o,"mouse_pad_base",(mw,pd,.3),(mxc,yc,bt+.1),"rubber_black",.4)
    cloth=_b(o,"mouse_pad",(mw-.8,pd-.8,.25),(mxc,yc,bt+.3),"wool_rug_charcoal",.5)
    use_material(cloth,pfelt)
    for n,(sx,sy,cx,cy) in (("front",(mw,.5,mxc,yc-pd/2+.25)),("rear",(mw,.5,mxc,yc+pd/2-.25)),
                            ("left",(.5,pd-.9,mx0+.25,yc)),("right",(.5,pd-.9,mx1-.25,yc))):
        use_material(_b(o,"mouse_pad_stitch_"+n,(sx,sy,.42),(cx,cy,bt+.42),"woven_binding_ink",.6),sfelt)
    # fold-away parallelogram geometry in the (y,z) plane
    xs=w/2-2.0                               # bracket / hanger cheek centre line
    zl,zu=bt+1.6,h-2.0                       # lower / upper pivot heights
    # r20: linkage moved rearward (all pivots behind/at the work-zone rear edge) and the desk pivots
    # kept 3 cm inside the board's rear edge so no hardware projects past the tray footprint.
    A1,A2=(d/2-21.0,zl),(d/2-14.5,zl)        # board-side pivots
    B1,B2=(d/2-10.0,zu),(d/2-4.0,zu)         # desk-side pivots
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
        parts.append(_b(o,"hanger_cheek_"+side,(.6,hy1-hy0,zt+.1-(zu-1.4)),(x,(hy0+hy1)/2,(zt+.1+zu-1.4)/2),"metal_dark",.25))
        for k,yy in enumerate((hy0+1.2,(hy0+hy1)/2,hy1-1.2)):
            shiny.append(cylinder(o,"desk_screw_%s_%d"%(side,k),.45,.35,(sgn*(xs-3.0),yy,h-.175),"stainless",vertices=16,bevel_mm=.6))
        # 2026-11-19 repair r17: each side is now a symmetric sandwich (one arm pair outboard AND
        # one inboard of the cheeks), so both linkages read identically from every three-quarter view.
        for tag,off in (("outer",.55),("inner",-.55)):
            xa=sgn*(xs+off)
            parts.append(_arm(o,"fold_arm_front_%s_%s"%(tag,side),xa,A1,B1,"metal_dark"))
            parts.append(_arm(o,"fold_arm_rear_%s_%s"%(tag,side),xa,A2,B2,"metal_dark"))
        # hinge pins through arm + cheek + arm, with bolt caps on both faces
        for n,(yy,zz) in (("a1",A1),("a2",A2),("b1",B1),("b2",B2)):
            shiny.append(_knuckle(o,"hinge_knuckle_%s_%s"%(side,n),(x,yy,zz),1.8))
            for tag,off in (("outer",1.1),("inner",-1.1)):
                shiny.append(_knuckle(o,"hinge_bolt_cap_%s_%s_%s"%(tag,side,n),(sgn*(xs+off),yy,zz),.4,r=.55))
    # 2026-11-19 repair r19: the desk side is a closed sheet-steel mounting plate (ends sunk into the
    # two side mount plates, top below z=h) with folded front/rear stiffening flanges, a centre
    # C-channel slide rail with a carriage and rubber end stops underneath, and screw heads on top,
    # so the upper hardware reads as one finished screw-on desk plate instead of an open frame.
    # r20: ONE continuous mounting plate spans both hangers (no separate lighter end caps / seams);
    # the hanger cheeks weld into its underside.
    px=2*(xs+.3);py0,py1=hy0,hy1;pyc=(py0+py1)/2
    parts.append(_b(o,"desk_plate",(px,py1-py0,.7),(0,pyc,h-.45),"metal_dark",.2))
    for n,yy in (("front",py0+.3),("rear",py1-.3)):
        parts.append(_b(o,"desk_plate_flange_"+n,(px-.4,.5,1.4),(0,yy,h-1.4),"metal_dark",.15))
        for k,xx in enumerate((-w/6,0,w/6)):
            shiny.append(cylinder(o,"frame_screw_%s_%d"%(n,k),.4,.3,(xx,yy+(1.2 if n=="front" else -1.2),h-.15),"stainless",vertices=16,bevel_mm=.5))
    ry0,ry1=py0+1.0,py1-1.0;rl=ry1-ry0;ryc=(ry0+ry1)/2
    parts.append(_b(o,"slide_rail_web",(3.6,rl,.4),(0,ryc,h-.9),"metal_dark",.15))
    for sx in (-1,1):
        parts.append(_b(o,"slide_rail_lip_%s"%("l" if sx<0 else "r"),(.35,rl,1.3),(sx*1.62,ryc,h-1.6),"metal_dark",.1))
    shiny.append(_b(o,"slide_carriage",(2.6,4.0,1.0),(0,ryc-1.5,h-1.55),"stainless",.3))
    for k,yy in enumerate((ryc-2.7,ryc-.3)):
        shiny.append(cylinder(o,"slide_carriage_bolt_%d"%k,.35,.3,(0,yy,h-2.1),"stainless",vertices=16,bevel_mm=.5))
    for n,yy in (("front",ry0+.5),("rear",ry1-.5)):
        _b(o,"slide_end_stop_"+n,(2.8,.9,1.0),(0,yy,h-1.55),"rubber_black",.2)
    for ob in parts:use_material(ob,steel)
    return base.F(o,"under-desk fold-away keyboard tray: oak tray with front nosing and rear lip, crowned wrist rest, felt keyboard mat, stitched cloth mouse pad, two symmetric parallelogram fold linkages (board brackets, paired steel arms either side of each cheek on hinge pins, desk hangers) and a screw-on desk mounting frame")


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
