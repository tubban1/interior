"""S1 ranked new parametric Form 95, distinct mechanism: outdoor_shower/free_standing."""
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_94_100 as base

def generate(p):
    return base.outdoor_shower(p)

def install(register):
    w,d,h=78,78,214
    params={
        "width":number("width",w,round(w*.82,1),round(w*1.18,1),"Physical assembled width in cm"),
        "depth":number("depth",d,round(d*.82,1),round(d*1.18,1),"Physical assembled depth in cm"),
        "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Physical assembled height in cm"),
        "finish":choice("stainless",base.FIN,"Existing PBR finish for primary material")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
       "mount":"floor","role":"outdoor_garden",
       "clearance_cm":{"front":40,"side":10,"behind":10},"support_surfaces":[],
       "description":"outdoor_shower/free_standing, independent functional geometry with component identities and material slots. No building-code/structural certification."}
    register("outdoor_shower","free_standing",generate,params,metadata,
        [{"relation":"floor","description":"Observe independent mounting and access requirements; reference-scale asset only."}],
        catalog_label_params=["width","depth","height","finish"])
