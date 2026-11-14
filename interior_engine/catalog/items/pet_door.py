"""Independent S1 parametric form pet_door/door, Windows slots 101-110.

2026-11-14 form QA r1b (oversized ~10 cm post-and-rail gate frame, flap gaps): standalone
generator (no longer forwards to _win_batch_101_110.pet_door). A real pet door is a slim
tunnel: a thin bevelled surround flange on each wall face, a liner tunnel through the wall
(depth = param depth), and a top-hung flap that fills the tunnel opening with only a 3 mm
clearance, plus a brush/magnet strip at the sill. Same params/defaults/ranges/metadata.
"""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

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
    # Hinge rod spans the tunnel and is housed in the liner walls; flap hangs from it.
    hz=oz0+oh-1.1
    rod=cylinder(o,"hinge_pin",.45,ow+2*lt*.6,(0,0,hz),"stainless",vertices=24,bevel_mm=0)
    rod.rotation_euler[1]=1.5707963
    cube(o,"hinge_cover_strip",(ow,1.8,1.2),(0,0,oz0+oh-.6),"metal_dark",bevel_mm=.8)
    gap=.3
    flap_h=hz-.2-(oz0+gap)   # flap top tucked into the hinge knuckles
    cube(o,"swinging_flap",(ow-2*gap,.6,flap_h),(0,0,oz0+gap+flap_h/2),"lacquer_sage",bevel_mm=1.5)
    for sx in (-1,1):
        line(o,"hinge_knuckle_%s"%("left" if sx<0 else "right"),
             [(sx*(ow/2-6),0,hz),(sx*(ow/2-2.5),0,hz)],8,"metal_dark")
    # Magnetic weighted bottom bar on the flap and brush seal on the sill (closes the gap).
    cube(o,"magnetic_bottom_latch",(ow-2*gap-1,.9,1.4),(0,0,oz0+gap+.7),"metal_dark",bevel_mm=.6)
    cube(o,"sill_brush_seal",(ow-.2,1.6,.35),(0,0,oz0+.17),"rubber_black",bevel_mm=.3)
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
