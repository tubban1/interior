"""Independent S1 parametric form fruit_bowl/round, Windows slots 111-120.

2026-11-14 form QA round 2: the bowl was an open cone of twelve 3 mm rods converging on an
improvised hub (fruit would fall through). It is now a solid turned bowl in the chosen finish:
closed, hollow vessel with real wall thickness and inner floor, seated on a turned foot ring
that is glued flush to its underside. Deterministic, no external assets.
"""
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_111_120 as base
from interior_engine.catalog.items.lamp import lathe,_round,_spline
from interior_engine.catalog.items._decor import vessel_profile
from interior_engine.catalog.items._casework import set_dynamic


def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("fruit_bowl_round")
    R=min(w,d)/2
    foot_h=min(2.2,h*.16)
    rf=R*.34
    # Turned foot ring; its top face is the seat of the bowl (no hub, no gap).
    lathe(o,"turned_foot",_round([(0,0),(rf,0),(rf*.9,foot_h),(0,foot_h)],.35),m,96)
    zb=foot_h-.15
    hb=h-zb-.6                         # leave the rounded lip (wall/2) inside the declared height
    outer=_spline([(rf*.95,0),(R*.62,hb*.22),(R*.86,hb*.52),(R*.96,hb*.82),(R,hb)],28)
    body=lathe(o,"bowl_body",vessel_profile(outer,1.1,1.0,.25,.8),m,128)
    body.location=(0,0,zb/100)
    set_dynamic(o,component_rules={"topology":"solid turned bowl with real wall and inner floor on a turned foot ring",
                                   "material_slots":{"main":m}},
                support_surfaces=[])
    return o


def install(register):
    w,d,h=34,34,14
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for fruit_bowl/round; reference asset only, no safety certification."}
    register("fruit_bowl","round",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
