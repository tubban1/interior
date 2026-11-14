"""S0/S1 slot 73 humidifier/evaporative; authored parametric Form with actual functional topology.

2026-11-14 form QA round 2 (standalone generator, no longer forwards to _win_batch_64_73): the
unit was two stacked boxes with a wider top-heavy upper box, no intake, outlet or tank window and
a metal bar sticking out like a drawer pull. It is now one rounded tower of constant footprint:
a recessed charcoal plinth, a removable lower water tank (same footprint, separated by a shadow
seam) with a recessed finger pull and a tall water-level window, an upper fan/wick housing with
framed louvred air-intake grilles on both sides and the back, a top outlet grille, and a slim
top-front control strip with a display and three buttons. Front faces -Y; all parts in bbox.
"""
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items import _win_batch_64_73 as base
from interior_engine.catalog.registry import number,choice


def _b(o,n,s,c,m,bev=1.0,seg=3):
    return cube(o,n,s,c,m,bevel_mm=bev,segments=seg)


def generate(params):
    p=params
    o=root("humidifier_evaporative");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    pl=1.5                          # recessed plinth
    seam=.6
    zt=h-.5                         # top of the shell; outlet grille rises to h
    tz1=pl+(h-pl)*.40               # top of the water tank
    rad=12.0                        # shell edge radius in mm
    _b(o,"plinth",(w-3,d-3,pl),(0,0,pl/2),"ceramic_charcoal",3)
    # removable water tank, same footprint as the housing
    _b(o,"water_tank",(w,d,tz1-pl),(0,0,(pl+tz1)/2),m,rad,5)
    _b(o,"tank_seam",(w-1.2,d-1.2,seam+.4),(0,0,tz1+seam/2),"ceramic_charcoal",3)
    yf=-d/2
    _b(o,"tank_finger_pull",(w*.36,.6,1.8),(0,yf+.2,tz1-2.6),"ceramic_charcoal",4)
    wz0,wz1=pl+4.0,tz1-6.0
    _b(o,"tank_window_frame",(4.2,.5,wz1-wz0+1.2),(w*.24,yf+.1,(wz0+wz1)/2),"ceramic_charcoal",1)
    _b(o,"tank_window",(3.0,.5,wz1-wz0),(w*.24,yf-.05,(wz0+wz1)/2),"glass_opal",1)
    _b(o,"tank_water_level",(2.6,.5,(wz1-wz0)*.6),(w*.24,yf-.1,wz0+(wz1-wz0)*.3),"water",.8)
    # upper fan / wick housing, identical footprint (no overhang)
    hz0=tz1+seam
    _b(o,"upper_housing",(w,d,zt-hz0),(0,0,(hz0+zt)/2),m,rad,5)
    # framed louvred intake grilles on both sides and on the back
    gz0,gz1=hz0+3.0,zt-6.0
    gh=gz1-gz0
    nl=max(4,int((gh-2.0)/2.2))
    def grille(tag,axis,sgn,span):
        # dark backing just proud of the shell face, louvres 0.1 cm proud of the backing
        zc=(gz0+gz1)/2
        if axis=="x":
            _b(o,"intake_%s_backing"%tag,(.4,span,gh),(sgn*(w/2-.1),0,zc),"ceramic_charcoal",1)
        else:
            _b(o,"intake_%s_backing"%tag,(span,.4,gh),(0,sgn*(d/2-.1),zc),"ceramic_charcoal",1)
        for i in range(nl):
            z=gz0+1.2+i*(gh-2.4)/(nl-1)
            if axis=="x":
                _b(o,"intake_%s_louvre_%02d"%(tag,i),(.4,span-2.4,1.0),(sgn*w/2,0,z),m,.4)
            else:
                _b(o,"intake_%s_louvre_%02d"%(tag,i),(span-2.4,.4,1.0),(0,sgn*d/2,z),m,.4)
    grille("left","x",-1,d*.62)
    grille("right","x",1,d*.62)
    grille("back","y",1,w*.66)
    # top outlet grille: recessed dark field with raised slats, behind the control strip
    oy0,oy1=-d*.12,d/2-3.5
    _b(o,"outlet_field",(w-6,oy1-oy0,.4),(0,(oy0+oy1)/2,zt+.1),"ceramic_charcoal",1)
    ns=7
    for i in range(ns):
        y=oy0+1.2+i*(oy1-oy0-2.4)/(ns-1)
        _b(o,"outlet_slat_%d"%i,(w-8,.8,.4),(0,y,zt+.3),m,.3)
    # top-front control strip with display and three buttons
    cs0,cs1=-d/2+3.0,-d*.12-.5
    cy=(cs0+cs1)/2
    _b(o,"control_strip",(w*.62,cs1-cs0,.3),(0,cy,zt+.15),"ceramic_charcoal",.8)
    _b(o,"display_window",(w*.16,1.4,.2),(-w*.18,cy,zt+.35),"glass_opal",.3)
    for i in range(3):
        cylinder(o,"control_button_%d"%i,.9,.35,(w*.02+i*w*.11,cy,zt+.32),"lacquer_cream",vertices=24,bevel_mm=.8)
    return base.metadata(o,w,d,h,None,components={"principle":"fan draws air through side/back intakes across a wick, out of the top grille",
        "water_tank":"removable lower tank with level window and finger pull","controls":"top-front strip with display and 3 buttons"})


def install(register):
    w,d,h,material=35,28,62,"lacquer_cream"
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Outside physical width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Outside physical depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Outside physical height (cm)"),
        "finish":choice(material,base.FINS,"Approved visible PBR material slot")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"floor","role":"appliances","clearance_cm":{"front":40,"side":10,"behind":15},
        "support_surfaces":[],
        "description":"humidifier/evaporative: distinct physically assembled geometry with individual components and material slots; visual reference only, not functional hardware."}
    register("humidifier","evaporative",generate,params,metadata,
       [{"relation":"floor","description":"Functional clearance and mounting conditions to be checked against actual room and manufacturer."}],
       catalog_label_params=["width","depth","height","finish"])
