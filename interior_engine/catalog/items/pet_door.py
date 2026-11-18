"""Independent S1 parametric form pet_door/door, Windows slots 101-110.

2026-11-14 form QA r1b (oversized ~10 cm post-and-rail gate frame, flap gaps): standalone
generator (no longer forwards to _win_batch_101_110.pet_door). A real pet door is a slim
tunnel: a thin bevelled surround flange on each wall face, a liner tunnel through the wall
(depth = param depth), and a top-hung flap that fills the tunnel opening with only a 3 mm
clearance, plus a brush/magnet strip at the sill. Same params/defaults/ranges/metadata.
"""
import math
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items.tableware import clear_glass,use_material

FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")  # == _win_batch_101_110.FIN


def generate(p):
    w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    o=root("pet_door_door")
    fw=min(4.2,w*.1)       # surround (flange) face width
    ft=1.1                 # flange thickness
    lt=.9                  # tunnel liner wall thickness
    # Clear tunnel opening inside the liner.
    ow=w-2*fw; oh=h-2*fw; oz0=fw
    for side,sy in (("front",-1),("rear",1)):
        y=sy*(d/2-ft/2)
        cube(o,"surround_%s_top"%side,(w,ft,fw),(0,y,h-fw/2),m,bevel_mm=3)
        cube(o,"surround_%s_bottom"%side,(w,ft,fw),(0,y,fw/2),m,bevel_mm=3)
        for sx,n in ((-1,"left"),(1,"right")):
            cube(o,"surround_%s_%s"%(side,n),(fw,ft,h-2*fw+.4),(sx*(w-fw)/2,y,h/2),m,bevel_mm=3)
    # Liner tunnel joins the two flanges (its edges sit inside the flange openings).
    tl=d-2*ft+.4
    cube(o,"tunnel_liner_top",(ow+2*lt,tl,lt),(0,0,oz0+oh+lt/2),m,bevel_mm=1)
    cube(o,"tunnel_liner_sill",(ow+2*lt,tl,lt),(0,0,oz0-lt/2),m,bevel_mm=1)
    for sx,n in ((-1,"left"),(1,"right")):
        cube(o,"tunnel_liner_"+n,(lt,tl,oh+2*lt),(sx*(ow/2+lt/2),0,oz0+oh/2),m,bevel_mm=1)
    # 2026-11-18 repair r11 (review: the sage flap read as a solid backing, hinge/latch/brush
    # barely visible, no flap edge): the flap now hangs just behind the FRONT surround from a
    # dark hinge housing that is socketed into both liner walls. It is a smoked translucent
    # panel (the tunnel shows through it) with a black rubber border and a weighted magnetic
    # bottom bar, left swung 7 deg inward so it reads as a swinging flap. Brush seals line the
    # liner jambs and sill at the closed-flap plane.
    yh=-d/2+ft+1.4           # hinge axis, just behind the front surround
    hz=oz0+oh-1.4
    cube(o,"hinge_housing",(ow+2*lt*.6,2.6,2.6),(0,yh,hz),"metal_dark",bevel_mm=1)
    th=math.radians(7);c,s=math.cos(th),math.sin(th)
    fw2=ow-1.0
    L=hz-1.0-(oz0+.5)
    def flap_part(part,size,lx,ly,lz,mat,bev):
        ob=cube(o,part,size,(lx,yh+ly*c-lz*s,hz+ly*s+lz*c),mat,bevel_mm=bev)
        ob.rotation_euler[0]=th
        return ob
    smoke=clear_glass("pet_door_smoked_flap_r11",color="#5E6663",alpha=.55,rough=.2)
    use_material(flap_part("swinging_flap",(fw2,.5,L),0,0,-1.0-L/2,"glass",1.0),smoke)
    flap_part("flap_border_top",(fw2,.9,1.6),0,0,-1.0-.8,"rubber_black",.4)
    for sx,n in ((-1,"left"),(1,"right")):
        flap_part("flap_border_"+n,(1.6,.9,L),sx*(fw2/2-.8),0,-1.0-L/2,"rubber_black",.4)
    flap_part("magnetic_bottom_bar",(fw2,1.1,2.0),0,0,-1.0-L+1.0,"metal_dark",.6)
    # Brush seals on the jambs and the sill at the closed-flap plane.
    for sx,n in ((-1,"left"),(1,"right")):
        cube(o,"jamb_brush_seal_"+n,(.5,1.2,oh-3.0),(sx*(ow/2-.2),yh,oz0+.3+(oh-3.0)/2),"rubber_black",bevel_mm=.3)
    cube(o,"sill_brush_seal",(ow-.2,1.6,.35),(0,yh,oz0+.17),"rubber_black",bevel_mm=.3)
    set_dynamic(o,component_rules={"topology":"slim surround flanges, through-wall tunnel liner, top pivot flap and magnetic bottom closure",
                                   "opening_cm":[round(ow,2),round(oh,2)]},support_surfaces=[])
    return o


def install(register):
    w,d,h=45,18,65
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for pet_door/door; reference asset only, no safety certification."}
    register("pet_door","door",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
