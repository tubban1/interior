"""Shared parameter metadata; topology belongs exclusively to each Form's module."""
from interior_engine.catalog.registry import number,choice

def install_form(register,family,form,fn,dims,description,mount="floor",role="storage"):
    w,d,h=dims
    p={"width":number("width",w,round(w*.8,1),round(w*1.2,1),"External width cm"),
       "depth":number("depth",d,round(d*.8,1),round(d*1.2,1),"External depth cm"),
       "height":number("height",h,round(h*.8,1),round(h*1.2,1),"External height cm"),
       "body":choice("lacquer_sage",("lacquer_sage","lacquer_cream","oak","metal_dark"),"Main surface"),
       "trim":choice("metal_dark",("metal_dark","brass","oak"),"Structural hardware")}
    md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":mount,"role":role,"clearance_cm":{"front":55,"behind":6},
        "support_surfaces":[],"description":description}
    register(family,form,fn,p,md,[{"relation":mount,"description":"Ensure safe physical support and usable access clearance"}],
             catalog_label_params=["width","depth","height","body"])
