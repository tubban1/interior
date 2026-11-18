"""Glass-door model display cabinet on tapered legs.

2026-11-18 repair r11: the r10 piece had side boards running above the top and down to the floor
(H-section silhouette), grey noisy transmission glass, thin door frames and block handles. It is
now built on the shared casework conventions: a closed carcass (top board over the sides, bottom,
back) standing on four tapered oak legs, two inset framed glass doors (4 cm stiles, 5 / 7 cm rails,
3 mm reveals) whose panes use the Form-local alpha-blended clear glass (tableware.clear_glass
precedent) so the three body-coloured shelves read through them in EEVEE and three.js, and turned
vertical bar pulls on the meeting stiles. Lacquer bodies use a Form-local satin variant.
"""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items._casework import carcass,base,handle,GAP,FRONT_T,PANEL_T,TOP_T
from interior_engine.catalog.items.tableware import material_variant,use_material,clear_glass


def _painted(o,base_mat,key):
    if not base_mat.startswith("lacquer"):
        return
    mat=material_variant(base_mat,key+"_"+base_mat,rough=.30,bump_strength=.45)
    for ob in o.children:
        if ob.type=="MESH" and any(m and m.name=="Interior/"+base_mat for m in ob.data.materials):
            use_material(ob,mat)


def cabinet(p):
    o=root("model_display_cabinet")
    w,d,h=p["width"],p["depth"],p["height"]
    b,t=p["body"],p["trim"]
    legs=10.0
    zi0=legs+PANEL_T;zi1=h-TOP_T
    shelves=[(-w/2+PANEL_T,w/2-PANEL_T,zi0+(zi1-zi0)*k/4) for k in (1,2,3)]
    carcass(o,w,d,legs,h,b,shelves=shelves)
    base(o,w,d,legs,"legs",b)
    yf=-d/2
    glass=clear_glass("model_display_glass_r11","#A8C3BD",.24,.04)
    fw,rt,rb=4.0,5.0,7.0
    x_in=w/2-PANEL_T
    for s in (-1,1):
        a,c=(-x_in+GAP,-GAP/2) if s<0 else (GAP/2,x_in-GAP)
        z0,z1=zi0+GAP,zi1-GAP
        dw,dh=c-a,z1-z0;cx=(a+c)/2;yc=yf+FRONT_T/2
        for q,(sx0,sx1) in enumerate(((a,a+fw),(c-fw,c))):
            cube(o,"door_stile_%d_%d"%(s,q),(fw,FRONT_T,dh),((sx0+sx1)/2,yc,(z0+z1)/2),t,1.2)
        cube(o,"door_rail_top_%d"%s,(dw-2*fw,FRONT_T,rt),(cx,yc,z1-rt/2),t,1.2)
        cube(o,"door_rail_bottom_%d"%s,(dw-2*fw,FRONT_T,rb),(cx,yc,z0+rb/2),t,1.2)
        pane=cube(o,"glass_panel_%d"%s,(dw-2*fw+1.0,.6,dh-rt-rb+1.0),(cx,yc,z0+rb+(dh-rt-rb)/2),"glass",.5)
        use_material(pane,glass)
        kind="bar_brass" if t=="brass" else "bar_dark"
        hx=c-fw/2 if s<0 else a+fw/2
        handle(o,"handle_%d"%s,hx,(z0+z1)/2,yf,kind,False,16.0,b)
    _painted(o,b,"model_display_satin_r11")
    return o


def install(register):
    install_form(register,"model_display","cabinet",cabinet,[94, 40, 182],"Glass-door model display cabinet on tapered legs with three interior shelves",role="equipment")
