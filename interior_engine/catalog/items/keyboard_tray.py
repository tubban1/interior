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


# 2026-11-19 repair r13: the r11 scissor lift on a floor frame read as a mini coffee table (no
# keyboard-tray features, no way to fix it to a desk, stepped apron on one side). Rebuilt as a
# conventional under-desk slide-out keyboard tray inside the same 75x35x12 envelope: the tray
# board at the bottom (z 0..1.8) with a padded wrist rest along the front of the keyboard zone, a
# dark mouse pad inset on the right, a low oak keyboard stop along the back; two vertical steel
# side brackets rise from the board edges into two telescopic slides (inner slide + outer
# channel) whose screw-on mounting flanges are the top of the assembly (z=12, the desk
# underside). A rear cross brace ties the brackets. Symmetric overhangs, no floor frame.
# Chain of contact: board -> bracket -> inner slide -> outer channel -> flange.
def generate(p):
    w,d,h,m=base.D(p);o=root("keyboard_tray_foldaway")
    steel=material_variant("metal_dark","keyboard_tray_graphite_satin_r11",color="#55575A",rough=.27)
    bt=1.8                                   # tray board thickness (z 0..bt)
    _b(o,"tray_board",(w,d,bt),(0,0,bt/2),m,3)
    # zones: keyboard on the left, mouse on the right
    kx0,kx1=-w/2+2.0,w/2-27.0
    mx0,mx1=w/2-25.0,w/2-6.0
    # padded wrist rest along the front edge of the keyboard zone (sinks 0.1 into the board)
    rest=soft(o,"wrist_rest",(kx1-kx0,5.6,2.3),((kx0+kx1)/2,-d/2+3.6,bt+1.05),"leather_black",1.0)
    # mouse pad inset (dark vinyl, 4 mm, embedded 1 mm into the board)
    _b(o,"mouse_pad",(mx1-mx0,d-9.0,.4),((mx0+mx1)/2,-.5,bt+.1),"vinyl_charcoal",.6)
    # low oak keyboard stop along the rear edge, between the side brackets
    xb=w/2-1.9                               # side bracket centre line
    _b(o,"rear_keyboard_stop",(2*xb-.8,1.6,1.8),(0,d/2-.8,bt+.85),m,1.5)
    zr0=h-2.6                                # outer channel underside
    parts=[]
    for sgn,side in ((-1,"left"),(1,"right")):
        # vertical side bracket: from the board (overlap .1) up into the inner slide
        parts.append(_b(o,"side_bracket_"+side,(.8,d-10.0,zr0-.4-bt+.1),(sgn*xb,2.5,(bt-.1+zr0-.4)/2),"metal_dark",.3))
        # foot flange of the bracket screwed onto the board
        parts.append(_b(o,"bracket_foot_"+side,(3.0,d-10.0,.4),(sgn*(xb-1.2),2.5,bt+.15),"metal_dark",.15))
        # telescopic slide: inner slide (overlaps bracket top and channel bottom), outer channel
        parts.append(_b(o,"inner_slide_"+side,(1.6,d-3.0,1.4),(sgn*(w/2-2.5),.5,zr0-.6),"metal_dark",.3))
        parts.append(_b(o,"outer_channel_"+side,(2.6,d,2.0),(sgn*(w/2-2.5),0,zr0+1.0),"metal_dark",.4))
        # screw-on mounting flanges at the desk underside (top of the assembly)
        for k,yy in enumerate((-d/2+2.5,d/2-2.5)):
            parts.append(_b(o,"desk_mount_flange_%s_%d"%(side,k),(4.0,4.0,.7),(sgn*(w/2-2.5),yy,h-.35),"metal_dark",.25))
    # rear cross brace between the brackets keeps the frame square
    parts.append(_b(o,"rear_cross_brace",(2*xb,1.6,1.4),(0,d/2-4.0,zr0-1.4),"metal_dark",.4))
    for ob in parts:use_material(ob,steel)
    return base.F(o,"under-desk keyboard tray: oak tray with padded wrist rest, mouse pad and rear stop, steel side brackets on two telescopic slides with desk mounting flanges")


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
