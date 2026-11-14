"""Independent S1 parametric form blind/roller, Windows slots 121-130.

Form QA round 2 (2026-11-14): standalone generator (previously forwarded to
_win_batch_121_130.blind, whose roller tube stood vertically). Now: a wooden (finish)
head board, two end brackets, a HORIZONTAL roller tube carrying a visible roll of fabric,
a woven fabric drop that leaves the roll tangentially, a wooden (finish) bottom rail and a
side ball-chain operator. All parts touch the part that carries them.
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._casework import set_dynamic

# Same choices as the former shared builder (_win_batch_121_130.FIN); kept identical.
FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")

def _cyl_x(o,part,r,length,pos,mat,verts=40,bevel=.5):
    c=cylinder(o,part,r,length,pos,mat,vertices=verts,bevel_mm=bevel)
    c.rotation_euler[1]=math.pi/2
    return c

def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("blind_roller")
    fabric="linen" if m!="lacquer_cream" else "linen_oat"
    hw="metal_dark" if m!="metal_dark" else "metal_light"
    board_t=1.8
    zc=h-board_t-4.2                       # roller axis height
    tube_r=1.9;roll_r=3.0
    fw=w-12.0                              # fabric / roll width between the brackets
    # Head board (finish): the mounting board the brackets hang from.
    cube(o,"head_board",(w,d,board_t),(0,0,h-board_t/2),m,bevel_mm=2.5)
    # End brackets: L-plates screwed to the head board, holding the tube ends.
    for sx in (-1,1):
        x=sx*(w/2-2.4)
        cube(o,"end_bracket_%s"%("left" if sx<0 else "right"),(1.0,7.2,8.6),(x,0,h-board_t-4.3),hw,bevel_mm=.8)
        _cyl_x(o,"bracket_axle_cap_%s"%sx,1.2,1.4,(x-sx*1.2,0,zc),hw,24,.3)
    # Horizontal roller tube between the brackets with the rolled fabric on it.
    _cyl_x(o,"roller_tube",tube_r,w-6.2,(0,0,zc),"metal_light",40,.4)
    _cyl_x(o,"fabric_roll",roll_r,fw,(0,0,zc),fabric,56,1.2)
    # Fabric drop leaves the roll at its front tangent and hangs to the bottom rail.
    rail_h=3.2;drop_y=-roll_r+.15
    drop_top=zc;drop_bot=rail_h-.6
    cube(o,"fabric_drop",(fw,.3,drop_top-drop_bot),(0,drop_y,(drop_top+drop_bot)/2),fabric,bevel_mm=.5)
    # Subtle hem pocket seam just above the bottom rail.
    cube(o,"hem_pocket",(fw,.55,4.0),(0,drop_y,rail_h+1.6),fabric,bevel_mm=.8)
    # Wooden (finish) bottom rail with end caps and a centre pull.
    cube(o,"bottom_rail",(fw+1.0,1.8,rail_h),(0,drop_y,rail_h/2),m,bevel_mm=3)
    for sx in (-1,1):
        cube(o,"rail_end_cap_%s"%sx,(.6,2.0,rail_h-.2),(sx*(fw/2+.8),drop_y,rail_h/2),hw,bevel_mm=.4)
    cube(o,"bottom_pull_tab",(3.0,.6,1.4),(0,drop_y-1.2,rail_h/2),hw,bevel_mm=.3)
    # Ball-chain operator loop on the right, hanging from the clutch at the bracket.
    cx=w/2-4.0
    _cyl_x(o,"chain_clutch",2.4,2.2,(cx,0,zc),hw,32,.4)
    cl=h*.42
    for k,yy in enumerate((-2.0,2.0)):
        line(o,"ball_chain_%d"%k,[(cx,yy,zc),(cx,yy,cl)],1.6,"metal_light")
    line(o,"ball_chain_loop",[(cx,-2.0,cl),(cx,-1.2,cl-1.5),(cx,0,cl-2.0),(cx,1.2,cl-1.5),(cx,2.0,cl)],1.6,"metal_light")
    cube(o,"chain_tensioner",(1.4,1.4,3.0),(cx,0,cl-3.4),hw,bevel_mm=.5)
    set_dynamic(o,support_surfaces=[],component_rules={
        "topology":"head board, end brackets, horizontal roller tube with fabric roll, woven drop, wooden bottom rail, ball-chain operator",
        "material_slots":{"fabric":fabric,"wood":m,"hardware":hw}})
    return o

def install(register):
    w,d,h=110,12,180
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for blind/roller; reference asset only, no safety certification."}
    register("blind","roller",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
