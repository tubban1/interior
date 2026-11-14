"""Independent S1 parametric form decorative_bowl/deep, Windows slots 101-110.

2026-11-14 form QA round 2: the bowl was nine stacked solid discs (closed white top, stepped
bands) with a 16-segment polygonal brass rim. It is now one turned, hollow ceramic vessel (real
wall thickness, open mouth, inner floor) on a separate turned terracotta foot ring, with a smooth
96-segment brass lip ring seated on the rim. Deterministic, no external assets.
"""
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_101_110 as base
from interior_engine.catalog.items.lamp import lathe,ring,_round,_spline
from interior_engine.catalog.items._decor import vessel_profile
from interior_engine.catalog.items._casework import set_dynamic


def generate(p):
    w,d,h=p["width"],p["depth"],p["height"]
    o=root("decorative_bowl_deep")
    R=min(w,d)/2                      # outer radius incl. brass lip
    tube=.45                          # brass lip tube radius
    foot_h=1.6
    r_lip=R-tube                      # centre line of the lip ring
    z_lip=h-tube*2                    # top of the ceramic wall, lip ring sits on it
    # Turned foot ring (terracotta), slightly wider at the floor.
    rf=R*.40
    lathe(o,"foot_ring",_round([(0,0),(rf,0),(rf-.35,foot_h),(0,foot_h)],.3),"terracotta",96)
    # Deep hollow ceramic body: open mouth, real wall, inner floor, smooth curve.
    zb=foot_h-.2                      # body seated .2 cm into the foot ring
    hb=z_lip-zb
    outer=_spline([(R*.36,0),(R*.62,hb*.16),(R*.84,hb*.40),(R*.95,hb*.70),(r_lip,hb)],28)
    body=lathe(o,"ceramic_body",vessel_profile(outer,.7,.8,.2,.6),"ceramic_white",128)
    body.location=(0,0,zb/100)
    # Brass lip ring, smooth (96 segments around, 12 round the tube).
    ring(o,"brass_rim",r_lip,z_lip+tube*.9,tube,"brass",128)
    set_dynamic(o,component_rules={"topology":"hollow turned ceramic vessel on terracotta foot ring with brass lip",
                                   "material_slots":{"body":"ceramic_white","foot":"terracotta","rim":"brass"}},
                support_surfaces=[])
    return o


def install(register):
    w,d,h=34,34,17
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for decorative_bowl/deep; reference asset only, no safety certification."}
    register("decorative_bowl","deep",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
