"""Independent S1 parametric form computer_keyboard/compact, Windows slots 111-120.

2026-11-14 form QA round 2: standalone generator (no longer forwards to the shared batch
builder). The previous build was a cream plate stacked on a black slab with uniform white
cube keys and no visible finish. Now the case is ONE rounded wedge in the requested finish
(oak by default) that rises from a low front lip to the back, on four rubber pads; it carries a
real 60%-style five-row layout (wide Backspace/Tab/Caps/Enter/Shift keys and a 6.25u space
bar) of tapered, rounded keycaps whose tops follow the case slope, cream alpha keys with small
dark legends, sage modifier keys, a clay Esc accent and a status LED.
Front faces -Y. All parts inside the declared bbox. Visual reference only.
"""
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items import _win_batch_111_120 as base

ROWS=(
    (1,)*13+(2,),
    (1.5,)+(1,)*12+(1.5,),
    (1.75,)+(1,)*11+(2.25,),
    (2.25,)+(1,)*10+(2.75,),
    (1.25,)*3+(6.25,)+(1.25,)*4,
)


def _taper_top(ob,f):
    # shrink the top face of a freshly built (scale-applied) box: keycap side draft
    for v in ob.data.vertices:
        if v.co.z>0:
            v.co.x*=f;v.co.y*=f


def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("computer_keyboard_compact")
    pad=.2
    total=h*.9
    key_h=min(1.5,total*.40)
    hb=total-key_h+.05-pad          # case height at the back (above pads)
    hf=max(hb-.7,hb*.62)            # case height at the front lip
    case=cube(o,"case",(w,d,hb),(0,0,pad+hb/2),m,bevel_mm=4,segments=4)
    for v in case.data.vertices:    # wedge: lower the front top edge
        if v.co.z>0 and v.co.y<0:
            v.co.z-=(hb-hf)/100.0
    for sx in (-1,1):
        for sy in (-1,1):
            cube(o,"rubber_pad_%s_%s"%("l" if sx<0 else "r","f" if sy<0 else "b"),(2.4,1.6,pad+.1),(sx*(w/2-3.0),sy*(d/2-1.6),(pad+.1)/2),"rubber_black",bevel_mm=.5)

    def deck(y):
        return pad+hf+(hb-hf)*(y+d/2)/d

    mx=1.4;my=1.3
    ux=(w-2*mx)/15.0;uy=(d-2*my-1.0)/5.0
    gap=min(.3,ux*.12)
    for r,row in enumerate(ROWS):
        y=d/2-my-1.0-uy*(r+.5)
        x=-w/2+mx
        for c,u in enumerate(row):
            kw=u*ux-gap;kd=uy-gap
            cx=x+u*ux/2
            zb=deck(y)-.25
            top=deck(y)+key_h-.25
            spacebar=(r==4 and u>3)
            modifier=(u!=1 and not spacebar) or r==4
            mat="lacquer_sage" if modifier else "lacquer_cream"
            if r==0 and c==0:mat="fabric_clay"
            if spacebar:mat="lacquer_cream"
            k=cube(o,"keycap_r%d_%02d"%(r,c),(kw,kd,top-zb),(cx,y,(zb+top)/2),mat,bevel_mm=1.2,segments=3)
            _taper_top(k,.84 if u<2 else .94)
            if not modifier and not (r==0 and c==0):
                cube(o,"legend_r%d_%02d"%(r,c),(min(.55,kw*.25),min(.55,kd*.25),.06),(cx-kw*.18,y+kd*.18,top-.02),"cable_dark",bevel_mm=0)
            x+=u*ux
    # status LED on the rear deck
    cube(o,"status_led",(1.0,.3,.2),(w/2-mx-1.2,d/2-my*.55,deck(d/2-my*.55)-.05),"glass_opal",bevel_mm=0)
    set_dynamic(o,component_rules={"topology":"compact five-row keyboard: single rounded wedge case, tapered keycaps on a sloped deck, wide modifiers and 6.25u space bar",
                                   "material_slots":{"main":m,"keys":"lacquer_cream","modifiers":"lacquer_sage"}},support_surfaces=[])
    return o


def install(register):
    w,d,h=45,16,4
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for computer_keyboard/compact; reference asset only, no safety certification."}
    register("computer_keyboard","compact",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
