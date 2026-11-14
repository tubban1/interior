"""Independent S1 parametric form sewing_cabinet/drop_leaf, Windows slots 101-110.

2026-11-14 form QA r1b (top and leaves hovered above the carcass, leaves read as loose planks
with wide gaps, plain box carcass): standalone generator (no longer forwards to
_win_batch_101_110.sewing_cabinet). The centre top now rests on the carcass, both leaves sit
flush with it across a 3 mm rule-joint line with brass butt hinges underneath, and each raised
leaf is carried by a swing-out wooden fly bracket fixed to the carcass side. The carcass has a
recessed plinth, framed sides and inset drawer fronts with reveals. Same params/metadata.
"""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")  # == _win_batch_101_110.FIN


def generate(p):
    w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    o=root("sewing_cabinet_drop_leaf")
    tt=3.0                        # top / leaf thickness
    cw=w*.52; cd=d*.80            # carcass footprint
    tw=cw+3                       # centre top overhangs the carcass 1.5 cm a side
    gap=.3                        # rule-joint line
    lw=(w-tw)/2-gap               # leaf width; leaves end exactly at +-w/2
    plinth=7.0
    body_z0=plinth; body_z1=h-tt
    # Recessed plinth (shadow gap) under the carcass.
    cube(o,"recessed_plinth",(cw-3,cd-3,plinth),(0,.5,plinth/2),m,bevel_mm=1)
    # Carcass: two side panels, back, bottom and a top rail, so it reads as built casework.
    st=1.8; bh=body_z1-body_z0
    for sx,n in ((-1,"left"),(1,"right")):
        cube(o,"side_panel_"+n,(st,cd,bh),(sx*(cw/2-st/2),0,body_z0+bh/2),m,bevel_mm=2)
    cube(o,"back_panel",(cw-2*st+.2,1.2,bh),(0,cd/2-.6,body_z0+bh/2),m,bevel_mm=.8)
    cube(o,"bottom_panel",(cw-2*st+.2,cd-1,st),(0,0,body_z0+st/2),m,bevel_mm=.8)
    cube(o,"front_top_rail",(cw-2*st+.2,st,4),(0,-cd/2+st/2,body_z1-2),m,bevel_mm=1)
    cube(o,"carcass_core",(cw-2*st+.1,cd-2.4,bh-.2),(0,.2,body_z0+bh/2),m,bevel_mm=0)
    # Three inset drawers with 3 mm reveals, slightly proud of the core.
    dz0=body_z0+st+.3; dz1=body_z1-4-.3; n=3
    dh=(dz1-dz0-(n-1)*.3)/n
    fy=-cd/2+.9
    for i in range(n):
        zc=dz0+dh/2+i*(dh+.3)
        cube(o,"thread_drawer_%d"%i,(cw-2*st-.6,1.8,dh),(0,fy,zc),"lacquer_cream",bevel_mm=1.5)
        y0=fy-.8; y1=y0-2.2
        line(o,"pull_%d"%i,[(-7,y0,zc),(-7,y1,zc),(7,y1,zc),(7,y0,zc)],5,"brass")
    # Centre worktop rests on the carcass; leaves flush with it.
    cube(o,"main_worktop",(tw,d,tt),(0,0,h-tt/2),m,bevel_mm=2.5)
    for sx,n in ((-1,"left"),(1,"right")):
        xc=sx*(tw/2+gap+lw/2)
        cube(o,"folding_leaf_"+n,(lw,d,tt),(xc,0,h-tt/2),m,bevel_mm=2.5)
        # Two brass butt hinges per leaf screwed under the joint (bridge the 3 mm line).
        xj=sx*(tw/2+gap/2)
        for yy in (-d*.32,d*.32):
            cube(o,"leaf_hinge_%s_%d"%(n,0 if yy<0 else 1),(5.2,3.2,.3),(xj,yy,h-tt-.15),"brass",bevel_mm=.3)
            k=cylinder(o,"hinge_knuckle_%s_%d"%(n,0 if yy<0 else 1),.35,3.2,(xj,yy,h-tt-.35),"brass",vertices=16,bevel_mm=0)
            k.rotation_euler[0]=1.5707963
        # Swing-out fly bracket: pivots on the carcass side, top edge under the leaf.
        bl=min(lw*.8,lw-2)
        bx=sx*(cw/2+bl/2-.2)
        cube(o,"fly_bracket_"+n,(bl,2.2,9),(bx,0,h-tt-4.5),m,bevel_mm=1.5)
        cylinder(o,"fly_bracket_pivot_"+n,.6,10,(sx*(cw/2+.6),0,h-tt-5),"brass",vertices=16,bevel_mm=0)
    set_dynamic(o,component_rules={"topology":"centre top on carcass, two flush hinged drop leaves on swing-out fly brackets, recessed plinth and three thread drawers"},
                support_surfaces=[])
    return o


def install(register):
    w,d,h=110,57,88
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for sewing_cabinet/drop_leaf; reference asset only, no safety certification."}
    register("sewing_cabinet","drop_leaf",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
