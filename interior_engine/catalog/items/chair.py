"""Wood dining and fabric-upholstered chairs, per-item generation."""
from interior_engine.catalog.modeling import root,cube,tapered_leg,soft,line,cylinder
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

def folding(p):
    """Plausible open folding chair with angled crossed supports and pivot hubs."""
    o=root("chair_folding")
    w,d,sh,bh=p["width"],p["depth"],p["seat_height"],p["back_height"]
    wood=p["wood"]
    cube(o,"hinged_seat",(w-4,d-13,3.1),(0,-3,sh-1.6),wood,3)
    # Crossing rear and front leg pairs support the seat when open;
    # visible pivots and rail distinguish this from a static dining chair.
    for i,x in enumerate((-w/2+7,w/2-7)):
        front=cube(o,"front_folding_leg_%d"%i,(3.9,4.2,sh-4),
                   (x,-d*.26,(sh-4)/2),wood,2.6)
        front.rotation_euler[0]=-.13
        rear=cube(o,"rear_crossed_leg_%d"%i,(3.9,4.2,sh-4),
                  (x,d*.26,(sh-4)/2),wood,2.6)
        rear.rotation_euler[0]=.13
        cylinder(o,"seat_pivot_hub_%d"%i,2.3,1.1,(x,0,sh-3),"brass",16,.3)
        cube(o,"upright_back_%d"%i,(3.7,4.1,bh-sh+8),
             (x,d*.31,(bh+sh)/2-2),wood,2.4)
    cube(o,"back_slat",(w-11,4.2,8),(0,d*.31,bh-6),wood,2.8)
    cube(o,"lower_spreader",(w-12,3.2,3.7),(0,-d*.16,sh*.28),wood,1.4)
    return o

def rocking(p):
    """Curved runner rocking chair with a backed seat and independent rockers."""
    o=root("chair_rocking")
    w,d,sh,bh=p["width"],p["depth"],p["seat_height"],p["back_height"]
    wood=p["wood"]
    cube(o,"wide_rocking_seat",(w-5,d-12,4.4),(0,-1,sh-2.2),wood,4.0)
    for i,x in enumerate((-w/2+7,w/2-7)):
        for j,y in enumerate((-d*.25,d*.25)):
            cube(o,"support_post_%d_%d"%(i,j),(4.7,4.7,sh-9),
                 (x,y,(sh-9)/2+5),wood,2.1)
        # Actual curved foot in Y/Z profile; ends rise to hold a rocker.
        pts=[]
        for k in range(21):
            yy=-d*.62+d*1.24*k/20
            zz=2.2+5.5*(yy/(d*.62))**2
            pts.append((x,yy,zz))
        line(o,"curved_rocker_%d"%i,pts,21.0,wood)
        cube(o,"upright_back_%d"%i,(4.3,4.8,bh-sh+8),
             (x,d*.32,(bh+sh)/2-1),wood,2.4).rotation_euler[0]=-.11
        cube(o,"wooden_arm_%d"%i,(6.5,d*.62,4),
             (x,-1,sh+18),wood,3.0)
        cube(o,"arm_front_support_%d"%i,(4.2,4.2,19),
             (x,-d*.24,sh+7.5),wood,2.0)
    for j,z in enumerate((sh+18,sh+31,bh-7)):
        cube(o,"curved_back_slat_%d"%j,(w-16,3.3,5),(0,d*.32,z),wood,2)
    return o

def install(register):
    def meta(w,d,h):
        return {"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":"floor","clearance_cm":{"pullback":75,"behind":55},"support_surfaces":[],"role":"seating","description":"Dining chair sized for seated adult"}
    params={"width":number("width",48,42,60,"Overall width"),"depth":number("depth",53,46,66,"Overall depth"),"seat_height":number("seat_height",45,40,51,"Seat height"),"back_height":number("back_height",84,75,99,"Backrest highest point"),"wood":choice("oak",["oak","walnut"],"Chair frame wood")}
    rule=[{"relation":"beside","description":"Near a table, front faces the table edge; keep chair pullback clearance","room_functions":["dining","living","multi_use"]},{"relation":"floor","description":"Feet must rest on floor"}]
    register("chair","dining_wood",dining_wood,params,meta(48,53,85),rule)
    register("chair","upholstered",upholstered,{**params,"fabric":choice("linen",["linen","sofa_fabric","fabric_clay"],"Upholstery")},meta(48,53,85),rule,catalog_label_params=["width","seat_height","back_height","fabric"])
    register("chair","folding",folding,{**params,"width":number("width",46,40,54,"Foldable chair width"),"depth":number("depth",53,44,60,"Depth while open")},meta(46,53,84),rule)
    register("chair","rocking",rocking,{**params,"width":number("width",62,54,78,"Rocker width"),"depth":number("depth",83,70,98,"Rocking runner depth"),"seat_height":number("seat_height",42,38,47,"Rocking seat height"),"back_height":number("back_height",93,82,106,"Back height")},meta(62,83,93),rule)
