"""Independent S1 parametric form toy_storage/open_bin, Windows slots 101-110."""
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_101_110 as base
def generate(p):
    return base.toy_storage(p)
def install(register):
    w,d,h=105,48,65
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for toy_storage/open_bin; reference asset only, no safety certification."}
    register("toy_storage","open_bin",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
