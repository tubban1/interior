"""Independent S1 parametric form changing_table/dresser, Windows slots 101-110.

2026-11-14 form QA round 2: standalone generator (no longer forwards to the shared batch
builder). The previous build had a changing tray hovering above the dresser, drawer fronts
protruding past the carcass and the whole carcass starting 3.9 cm above the floor. Now:
side panels stand on the floor, a recessed kick plinth closes the base, three drawer fronts are
inset flush between the side panels, bar pulls stay inside the declared depth, and the changing
top (padded mat, back rail, two side rails, low front lip) rests directly on the carcass top.
Front faces -Y. All parts inside the declared bbox. Visual reference only, no safety claim.
"""
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,line,soft
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items import _win_batch_101_110 as base


def _board(o,n,size,center,mat):
    return cube(o,n,size,center,mat,bevel_mm=1.5)


def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("changing_table_dresser")
    pull=2.2                      # pull projection; carcass front sits this far behind -d/2
    yf=-d/2+pull                  # carcass / drawer front plane
    yb=d/2
    cd=yb-yf;cy=(yf+yb)/2
    top_t=2.5
    hc=h-12.0                     # top of carcass top board; changing rails rise above to h
    side_t=2.0
    side_h=hc-top_t
    # carcass: floor-standing side panels, top board, back core, recessed kick plinth
    for s in (-1,1):
        _board(o,"side_panel_%s"%("left" if s<0 else "right"),(side_t,cd,side_h),(s*(w/2-side_t/2),cy,side_h/2),m)
    _board(o,"carcass_top",(w,cd,top_t),(0,cy,hc-top_t/2),m)
    iw=w-2*side_t
    _board(o,"carcass_core",(iw,cd-2.0,side_h),(0,cy+1.0,side_h/2),m)
    kick=8.0
    _board(o,"kick_plinth",(iw,2.0,kick),(0,yf+2.0,kick/2),m)
    # three inset drawer fronts flush with the side panel front edges
    gap=.6
    z0=kick+gap;z1=hc-top_t-gap
    dh=(z1-z0-2*gap)/3
    fw=iw-2*gap
    for i in range(3):
        zc=z0+dh/2+i*(dh+gap)
        _board(o,"drawer_front_%d"%i,(fw,2.0,dh),(0,yf+1.0,zc),"lacquer_cream")
        hw=min(fw*.32,34.0)
        for sx in (-1,1):
            cube(o,"drawer_pull_post_%d_%s"%(i,"l" if sx<0 else "r"),(1.0,pull-.5,1.0),(sx*hw/2,yf-(pull-.5)/2,zc+dh*.22),"metal_dark",bevel_mm=.8)
        line(o,"drawer_pull_bar_%d"%i,[(-hw/2-1.0,-d/2+.6,zc+dh*.22),(hw/2+1.0,-d/2+.6,zc+dh*.22)],6,"metal_dark")
    # changing top resting on the carcass top board (z = hc)
    rail_h=h-hc
    rail_t=2.0
    _board(o,"changing_back_rail",(w,rail_t,rail_h),(0,yb-rail_t/2,hc+rail_h/2),m)
    for s in (-1,1):
        _board(o,"changing_side_rail_%s"%("left" if s<0 else "right"),(rail_t,cd-rail_t,rail_h),(s*(w/2-rail_t/2),cy-rail_t/2,hc+rail_h/2),m)
    lip_h=4.0
    _board(o,"changing_front_lip",(w-2*rail_t,rail_t,lip_h),(0,yf+rail_t/2,hc+lip_h/2),m)
    pad_w=w-2*rail_t-.6
    pad_d=cd-2*rail_t-.6
    pad_h=6.0
    soft(o,"padded_changing_mat",(pad_w,pad_d,pad_h),(0,cy,hc+pad_h/2),"linen_oat",round_cm=2.5)
    for s in (-1,1):
        soft(o,"mat_side_bolster_%s"%("left" if s<0 else "right"),(5.0,pad_d,pad_h+2.0),(s*(pad_w/2-2.5),cy,hc+(pad_h+2.0)/2),"linen_oat",round_cm=2.2)
    set_dynamic(o,component_rules={"topology":"floor-standing three-drawer dresser with inset drawers and a railed changing top resting on it",
                                   "material_slots":{"carcass":m,"drawers":"lacquer_cream","mat":"linen_oat"}},support_surfaces=[])
    return o


def install(register):
    w,d,h=110,58,98
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for changing_table/dresser; reference asset only, no safety certification."}
    register("changing_table","dresser",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
