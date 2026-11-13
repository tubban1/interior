"""Windows S1 #85 balcony_table/folding_rail, physically distinct assembly; all geometry in cm."""
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_84_93 as base

def generate(p):
    return base.balcony_table(p)

def install(register):
    w,d,h=95,50,74
    params={
        "width":number("width",w,round(w*.82,1),round(w*1.18,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.82,1),round(d*1.18,1),"Physical overall depth (cm)"),
        "height":number("height",h,round(h*.85,1),round(h*1.15,1),"Physical overall height (cm)"),
        "finish":choice("oak",base.FIN,"Outdoor frame or body native PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
      "mount":"wall","role":"outdoor_garden",
      "clearance_cm":{"front":40,"side":15,"behind":8},"support_surfaces":[],
      "description":"balcony_table/folding_rail, real assembled structural parts with functional shape and explicit physical constraints. Reference asset not safety/load certified."}
    register("balcony_table","folding_rail",generate,params,metadata,[{"relation":"wall",
      "description":"Verify real support, anchoring and clearance independently; this is visual outdoor reference only."}],
      catalog_label_params=["width","depth","height","finish"])
