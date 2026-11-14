"""Independent S1 parametric form storage_organizer/compartments, Windows slots 101-110.

2026-11-14 form-QA r2: standalone generator (no longer forwards to _win_batch_101_110). A cube
organizer with a real carcass (sides, top, plinth bottom, two shelves, back panel in the same
finish), 3 x 3 cubbies, and fabric storage bins in the lower two rows. Every pull is a strap
attached to a bin front (no handles floating inside open cubbies); the top row stays open.
Front = -Y, back against the wall (+Y). Deterministic.
"""
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,soft,line
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items import _win_batch_101_110 as base

T=2.4        # board thickness (cm)
PLINTH=5.0   # recessed plinth height under the bottom board
BIN_FABRICS=("linen_oat","linen_oat","sofa_fabric")


def _board(o,name,size,center,m):
    return cube(o,name,size,center,m,bevel_mm=1.5)


def compartments(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("storage_organizer_compartments")
    # carcass: full-height sides, top board, bottom board on a recessed plinth
    for s in (-1,1):
        _board(o,"side_panel_%s"%("l" if s<0 else "r"),(T,d,h),(s*(w/2-T/2),0,h/2),m)
    inner=w-2*T
    _board(o,"top_board",(inner,d,T),(0,0,h-T/2),m)
    _board(o,"bottom_board",(inner,d-1.0,T),(0,.5,PLINTH+T/2),m)
    _board(o,"plinth_kick",(inner,T,PLINTH),(0,-d/2+3.0,PLINTH/2),m)
    _board(o,"plinth_rear",(inner,T,PLINTH),(0,d/2-2.0,PLINTH/2),m)
    # back panel in the carcass finish, set into the sides (not a flat cream sheet)
    _board(o,"back_panel",(inner,.9,h-T-PLINTH-T),(0,d/2-.45,PLINTH+T+(h-T-PLINTH-T)/2),m)
    zb=PLINTH+T; zt=h-T
    hr=(zt-zb-2*T)/3.0                    # clear height of one cubby row
    sd=d-1.0                              # shelf / divider depth (stops at the back panel)
    sy=-.5
    rows=[]
    for i in range(3):
        z0=zb+i*(hr+T)
        rows.append(z0)
        if i<2:
            _board(o,"shelf_%d"%i,(inner,sd,T),(0,sy,z0+hr+T/2),m)
    cw=(inner-2*T)/3.0                    # clear width of one cubby column
    cols=[-inner/2+cw/2+k*(cw+T) for k in range(3)]
    for i,z0 in enumerate(rows):
        for k in range(2):
            x=-inner/2+cw+T/2+k*(cw+T)
            _board(o,"cubby_divider_%d_%d"%(i,k),(T,sd,hr),(x,sy,z0+hr/2),m)
    # fabric bins in the two lower rows; each pull strap and label plate is fixed to its bin front
    bd=d-6.0; bh=hr-1.6; bw=cw-1.4
    for i in range(2):
        z0=rows[i]
        for k,x in enumerate(cols):
            fab=BIN_FABRICS[(i*3+k)%len(BIN_FABRICS)]
            yc=-d/2+1.6+bd/2
            soft(o,"fabric_bin_%d_%d"%(i,k),(bw,bd,bh),(x,yc,z0+bh/2+.05),fab,round_cm=1.2)
            yf=yc-bd/2                    # bin front face
            zc=z0+bh*.70
            line(o,"bin_pull_strap_%d_%d"%(i,k),
                 [(x-3.2,yf+.35,zc),(x-2.6,yf-.9,zc-.4),(x,yf-1.15,zc-.55),(x+2.6,yf-.9,zc-.4),(x+3.2,yf+.35,zc)],
                 3.5,"leather_brown")
            cube(o,"bin_label_plate_%d_%d"%(i,k),(6.0,.25,2.6),(x,yf-.05,z0+bh*.40),"brass",bevel_mm=.6)
    set_dynamic(o,component_rules={"topology":"3 x 3 cube organizer: open top row, fabric bins with strap pulls in the lower rows"},
                support_surfaces=[])
    return o


def generate(p):
    return compartments(p)


def install(register):
    w,d,h=90,38,115
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for storage_organizer/compartments; reference asset only, no safety certification."}
    register("storage_organizer","compartments",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
