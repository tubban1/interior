"""S1 ranked new parametric Form 98, distinct mechanism: planter/long_box.

2026-11-14 form QA r1b (soil split by crate-like cross bars, chunky grey placeholder bracket
blocks, flat salmon walls, bbox 128.8x47.4x32.4 vs 130x40x39): standalone generator (no longer
forwards to _win_batch_94_100.planter). Wall-hung trough: walls with a rolled top rim band and
a stepped foot band (profile instead of a flat slab), one continuous slightly mounded soil bed,
and two slim powder-coated L brackets (wall plate + arm under the trough + diagonal brace)
that sit inside the declared depth. Everything fits the declared width/depth/height.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

FIN=("jute_rug","wool_rug","oak","walnut","lacquer_sage","metal_dark","stainless","terracotta","lacquer_cream")  # == _win_batch_94_100.FIN


def generate(p):
    o=root("planter_long_box");w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    br=5.0                      # bracket zone behind the trough (wall plate + clearance)
    bd=d-br                     # trough outer depth incl. rim
    yc=-d/2+bd/2                # trough centre (front face at -d/2)
    arm=1.2                     # bracket arm thickness under the trough
    z0=arm                      # trough bottom
    rim=1.0                     # rim band projection
    tw,td=w-2*rim,bd-2*rim      # wall outer size below the rim band
    th=2.4                      # wall thickness
    rim_h=3.2; foot_h=2.6
    wall_h=h-z0
    for sy,n in ((-1,"front"),(1,"back")):
        cube(o,"long_wall_"+n,(tw,th,wall_h),(0,yc+sy*(td/2-th/2),z0+wall_h/2),m,bevel_mm=2)
    for sx,n in ((-1,"left"),(1,"right")):
        cube(o,"end_wall_"+n,(th,td-2*th+.2,wall_h),(sx*(tw/2-th/2),yc,z0+wall_h/2),m,bevel_mm=2)
    cube(o,"bottom_pan",(tw-2*th+.2,td-2*th+.2,2.0),(0,yc,z0+1.0),m,bevel_mm=1)
    # Rolled rim band and stepped foot band: a real moulded profile, not a flat box.
    for part,zc,hh,pr in (("rim_band",h-rim_h/2,rim_h,rim),("foot_band",z0+foot_h/2,foot_h,rim*.55)):
        cube(o,part+"_front",(tw+2*pr,pr+.6,hh),(0,yc-td/2-pr/2+.3,zc),m,bevel_mm=4)
        cube(o,part+"_back",(tw+2*pr,pr+.6,hh),(0,yc+td/2+pr/2-.3,zc),m,bevel_mm=4)
        for sx,n in ((-1,"left"),(1,"right")):
            cube(o,"%s_%s"%(part,n),(pr+.6,td,hh),(sx*(tw/2+pr/2-.3),yc,zc),m,bevel_mm=4)
    # One continuous soil bed, gently mounded, 3.5 cm below the rim.
    soil_top=h-3.5
    cube(o,"soil_bed",(tw-2*th+.1,td-2*th+.1,soil_top-z0-2.0),(0,yc,(soil_top+z0+2.0)/2),"soil",bevel_mm=0)
    cube(o,"soil_mound",(tw-2*th-6,td-2*th-3,1.0),(0,yc,soil_top+.1),"soil",bevel_mm=6)
    # Slim wall brackets: wall plate (back), arm under the trough, diagonal brace, screw heads.
    bw=3.0; plate_t=.6
    for sx,n in ((-1,"left"),(1,"right")):
        x=sx*w*.30
        plate_h=min(h*.75,h-2)
        cube(o,"wall_bracket_plate_"+n,(bw,plate_t,plate_h),(x,d/2-plate_t/2,plate_h/2),"metal_dark",bevel_mm=.6)
        cube(o,"wall_bracket_arm_"+n,(bw,d-1.0,arm),(x,0,arm/2),"metal_dark",bevel_mm=.6)
        # Corner gusset brace stays in the bracket zone behind the trough (never through it).
        line(o,"wall_bracket_brace_"+n,[(x,d/2-plate_t,min(9.0,plate_h*.4)),(x,yc+bd/2+.3,arm*.9)],5,"metal_dark")
        # Back strap from the plate over the trough back wall (ties trough to bracket).
        sy0=yc+td/2-.2; sy1=d/2-plate_t+.1
        cube(o,"wall_bracket_strap_"+n,(bw,sy1-sy0,1.0),(x,(sy0+sy1)/2,h-rim_h-1.2),"metal_dark",bevel_mm=.4)
        for zz in (plate_h*.3,plate_h*.8):
            s=cylinder(o,"bracket_screw_%s_%d"%(n,int(zz)),.45,.4,(x,d/2-plate_t-.15,zz),"stainless",vertices=16,bevel_mm=.5)
            s.rotation_euler[0]=math.pi/2
    set_dynamic(o,support_surfaces=[],component_rules={"mount":"wall/railing long trough on two L wall brackets",
                "drainage":"not modeled (illustrative)","not_same_as":"garden_planter/rect raised planting bed"})
    return o


def install(register):
    w,d,h=130,40,39
    params={
        "width":number("width",w,round(w*.82,1),round(w*1.18,1),"Physical assembled width in cm"),
        "depth":number("depth",d,round(d*.82,1),round(d*1.18,1),"Physical assembled depth in cm"),
        "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Physical assembled height in cm"),
        "finish":choice("terracotta",FIN,"Existing PBR finish for primary material")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
       "mount":"wall","role":"plants_floral",
       "clearance_cm":{"front":40,"side":10,"behind":10},"support_surfaces":[],
       "description":"planter/long_box, independent functional geometry with component identities and material slots. No building-code/structural certification."}
    register("planter","long_box",generate,params,metadata,
        [{"relation":"wall","description":"Observe independent mounting and access requirements; reference-scale asset only."}],
        catalog_label_params=["width","depth","height","finish"])
