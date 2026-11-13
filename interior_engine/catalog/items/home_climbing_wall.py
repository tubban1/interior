"""Independent S1 parametric form home_climbing_wall/panel, Windows slots 121-130."""
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_121_130 as base
def generate(p):
    return base.home_climbing_wall(p)
def install(register):
    w,d,h=120,35,240
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for home_climbing_wall/panel; reference asset only, no safety certification."}
    register("home_climbing_wall","panel",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
