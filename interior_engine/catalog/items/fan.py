"""S0/S1 slot 71 fan/ceiling; authored parametric Form with actual functional topology."""
from interior_engine.catalog.items import _win_batch_64_73 as base
from interior_engine.catalog.registry import number,choice

def generate(params):
    return base.fan(params)

def install(register):
    w,d,h,material=118,118,35,"oak"
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Outside physical width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Outside physical depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Outside physical height (cm)"),
        "finish":choice(material,base.FINS,"Approved visible PBR material slot")
    }
    params["blade_count"]={"type":"integer","default":5,"minimum":3,"maximum":6,"unit":"count","description":"Actual number of separate rotor blades"}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"ceiling","role":"appliances","clearance_cm":{"front":40,"side":10,"behind":15},
        "support_surfaces":[],
        "description":"fan/ceiling: distinct physically assembled geometry with individual components and material slots; visual reference only, not functional hardware."}
    register("fan","ceiling",generate,params,metadata,
       [{"relation":"ceiling","description":"Functional clearance and mounting conditions to be checked against actual room and manufacturer."}],
       catalog_label_params=["width","depth","height","finish"])
