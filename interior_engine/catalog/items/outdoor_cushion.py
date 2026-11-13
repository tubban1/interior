"""S1 slot 62: outdoor bench cushion with segmented foam and tie straps."""
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

def generate(p):
    w,d,h=p["width"],p["depth"],p["height"]
    o=root("outdoor_cushion_bench")
    m=p["fabric"]
    cube(o,"water_resistant_cushion_shell",(w,d,h-1),(0,0,h/2),m,bevel_mm=8)
    for i in range(3):
        x=(i-1)*w/3
        line(o,"stitched_channel_%d"%i,[(x,-d/2+4,h-.25),(x,d/2-4,h-.25)],.5,"lacquer_cream")
    for side,x in (("left",-w/2+4),("right",w/2-4)):
        cube(o,"rear_tie_"+side,(3,22,.8),(x,d/2+9,h*.55),m,bevel_mm=1)
        cube(o,"front_tie_"+side,(3,19,.8),(x,-d/2-7,h*.55),m,bevel_mm=1)
    cube(o,"rear_piping",(w-3,1.2,1.2),(0,d/2-1,h-.8),"lacquer_cream",bevel_mm=.5)
    cube(o,"front_piping",(w-3,1.2,1.2),(0,-d/2+1,h-.8),"lacquer_cream",bevel_mm=.5)
    set_dynamic(o,component_rules={"topology":"bench_pad_with_quilt_channels_four_external_ties",
        "material_slots":{"shell":m,"piping":"lacquer_cream"},"stretch_zone":["width","depth"]})
    return o

def install(register):
    w,d,h=130,45,8
    ps={"width":number("width",w,90,180,"Bench pad width cm"),
        "depth":number("depth",d,35,65,"Bench pad depth cm"),
        "height":number("height",h,5,13,"Foam and shell thickness cm"),
        "fabric":choice("linen",["linen","cotton","velvet"],"Outdoor-look upholstery finish")}
    md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"surface","role":"seating_accessory","clearance_cm":{"front":0,"side":0,"behind":0},
        "support_surfaces":[],"description":"Three-channel bench pad with four independent securing ties and contrast edge piping; no weather certification."}
    register("outdoor_cushion","bench",generate,ps,md,
        [{"relation":"surface","description":"Rest on bench seat and tie to its frame."}],
        catalog_label_params=["width","depth","height","fabric"])
