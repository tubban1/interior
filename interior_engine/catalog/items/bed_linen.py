"""S1 slot 61: sewn duvet cover with open lower envelope, inset seam and button placket."""
import math
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

def generate(p):
    w,d,h=p["width"],p["depth"],p["height"]
    o=root("bed_linen_duvet_cover")
    fabric=p["fabric"]
    # Thin top and bottom fabric sheets, separated by a genuine hollow pocket.
    cube(o,"upper_fabric",(w,d,0.38),(0,0,h-0.19),fabric,bevel_mm=1)
    cube(o,"lower_fabric",(w,d,0.38),(0,0,0.19),fabric,bevel_mm=1)
    for side,x in (("left",-w/2+1.2),("right",w/2-1.2)):
        cube(o,"stitched_side_"+side,(2.4,d, h),(x,0,h/2),fabric,bevel_mm=1)
        line(o,"edge_piping_"+side,[(x,-d/2,h),(x,d/2,h)],0.55,"lacquer_cream")
    cube(o,"head_seam",(w-4,2.4,h),(0,d/2-1.2,h/2),fabric,bevel_mm=.5)
    # Foot edge stays open with a narrow separate button placket and repeated buttons.
    cube(o,"foot_placket",(w-4,5,0.7),(0,-d/2+2.5,0.35),fabric,bevel_mm=.6)
    for i in range(7):
        x=(i-3)*(w-20)/7
        cube(o,"closure_button_%02d"%i,(2,1.4,.45),(x,-d/2+2.5,.85),"brass",bevel_mm=.3)
    set_dynamic(o,component_rules={"topology":"hollow_sewn_envelope_open_foot_with_button_closure",
        "material_slots":{"shell":fabric,"piping":"lacquer_cream","closure":"brass"},
        "stretch_zone":["width","depth"],"not_physical_simulation":True})
    return o

def install(register):
    w,d,h=200,220,6
    ps={"width":number("width",w,140,260,"Duvet cover outer width cm"),
        "depth":number("depth",d,180,260,"Duvet cover length cm"),
        "height":number("height",h,4,12,"Filled envelope thickness cm"),
        "fabric":choice("linen",["linen","cotton","velvet"],"Shell fabric PBR material")}
    md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"surface","role":"bedding","clearance_cm":{"front":0,"side":0,"behind":0},
        "support_surfaces":[],"description":"Hollow sewn duvet cover with separate seams, open foot placket and seven buttons; simplified filled envelope."}
    register("bed_linen","duvet_cover",generate,ps,md,
        [{"relation":"surface","description":"Place on mattress, not a load-bearing support."}],
        catalog_label_params=["width","depth","height","fabric"])
