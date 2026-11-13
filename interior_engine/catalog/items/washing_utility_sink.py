"""S1 slot 81: washing_utility_sink/floor, true distinct topology and authorized PBR slots."""
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_74_83 as base

def generate(p):
    return base.washing_utility_sink(p)

def install(register):
    w,d,h=74,55,96
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Physical front-to-rear depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Physical overall height (cm)"),
        "finish":choice("stainless",base.MATS,"Native PBR finish for exterior body")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"floor","role":"laundry_utility","clearance_cm":{"front":42,"side":10,"behind":15},
        "support_surfaces":[],"description":"washing_utility_sink/floor: independent physical subassemblies including functional geometry, true part names and assembly constraints. Illustrative only, no operating or safety certification."}
    register("washing_utility_sink","floor",generate,params,metadata,
        [{"relation":"floor","description":"Position and clearances must follow installation constraints; decorative model not a safety-certified device."}],
        catalog_label_params=["width","depth","height","finish"])
