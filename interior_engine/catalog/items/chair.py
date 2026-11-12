"""Wood dining and fabric-upholstered chairs, per-item generation."""
from interior_engine.catalog.modeling import root,cube,tapered_leg,soft,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._soft import puffed

def legs(o,p,material):
    w,d,sh=p["width"],p["depth"],p["seat_height"]
    for i,x in enumerate((-w/2+5.5,w/2-5.5)):
        for j,y in enumerate((-d/2+6,d/2-7)):
            tapered_leg(o,"leg_%d_%d"%(i,j),4.4,2.6,sh-4,(x,y,(sh-4)/2),material,12)

def dining_wood(p):
    o=root("chair_dining_wood")
    w,d,sh,bh=p["width"],p["depth"],p["seat_height"],p["back_height"];wood=p["wood"]
    legs(o,p,wood)
    cube(o,"shaped_wood_seat",(w-3,d-8,3.8),(0,-1,sh-1.9),wood,4)
    for x,name in ((-w/2+4,"left"),(w/2-4,"right")):
        cube(o,name+"_back_post",(3.3,3.8,bh-sh+6),(x,d/2-8,(sh+bh)/2-3),wood,2)
    # Articulated horizontal curved back is visibly different from a basic slat
    line(o,"bent_back_crest",[(-w/2+3,d/2-8,bh-4),(-w/4,d/2-5,bh),(0,d/2-4,bh+1),(w/4,d/2-5,bh),(w/2-3,d/2-8,bh-4)],18,"oak" if wood=="oak" else "walnut")
    for n,z in enumerate((sh+14,sh+27)):
        cube(o,"spindle_%d"%n,(w-13,2.3,3),(0,d/2-7,z),wood,3)
    return o

def upholstered(p):
    o=root("chair_upholstered")
    w,d,sh,bh=p["width"],p["depth"],p["seat_height"],p["back_height"];wood=p["wood"];fabric=p["fabric"]
    legs(o,p,wood)
    cube(o,"seat_support",(w-6,d-10,3),(0,-1,sh-4),wood,2.5)
    # 2026-11-11 P2 (audit: seat too regular, no compression): domed pad that dips where it is sat
    # on, with a sewn self-fabric welt around the top edge (same construction as the armchairs).
    puffed(o,"cushioned_seat",(w-4,d-8,8),(0,-1,sh),fabric,.12,1.7,welts=(21,))
    soft(o,"curved_back_pad",(w-5,10,bh-sh+11),(0,d/2-7,(bh+sh)/2+2),fabric,4.8)
    for x,name in ((-w/2+5,"left"),(w/2-5,"right")):
        cube(o,name+"_rear_upright",(3,4,bh-sh+4),(x,d/2-6,(bh+sh)/2-2),wood,2)
        line(o,name+"_piping",[(x,d/2-12,sh+12),(x,d/2-12,bh-7)],1.4,wood)
    line(o,"top_back_seam",[(-w/2+9,d/2-12,bh-3),(w/2-9,d/2-12,bh-3)],1.4,wood)
    return o

def install(register):
    def meta(w,d,h):
        return {"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":"floor","clearance_cm":{"pullback":75,"behind":55},"support_surfaces":[],"role":"seating","description":"Dining chair sized for seated adult"}
    params={"width":number("width",48,42,60,"Overall width"),"depth":number("depth",53,46,66,"Overall depth"),"seat_height":number("seat_height",45,40,51,"Seat height"),"back_height":number("back_height",84,75,99,"Backrest highest point"),"wood":choice("oak",["oak","walnut"],"Chair frame wood")}
    rule=[{"relation":"beside","description":"Near a table, front faces the table edge; keep chair pullback clearance","room_functions":["dining","living","multi_use"]},{"relation":"floor","description":"Feet must rest on floor"}]
    register("chair","dining_wood",dining_wood,params,meta(48,53,85),rule)
    register("chair","upholstered",upholstered,{**params,"fabric":choice("linen",["linen","sofa_fabric","fabric_clay"],"Upholstery")},meta(48,53,85),rule,catalog_label_params=["width","seat_height","back_height","fabric"])
