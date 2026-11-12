"""Cushioned 2/3 seat and handed L sofa models, each rooted independently."""
from interior_engine.catalog.modeling import root,cube,soft,line,tapered_leg
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._soft import puffed

def sofa_core(o,width,depth,p,chaise=False):
    w,d=width,depth;f=p["fabric"]
    # Recessed dark plinth (shadow gap) on turned feet; the upholstered body sits on it and
    # overhangs, so no bare slab reads below the cushions (2026-11-11 P1 review).
    cube(o,"structural_platform",(w-16,d-16,6),(0,0,14),"dark_wood",2.5)
    for x,name in ((-w/2+13,"left"),(w/2-13,"right")):
        for y,side in ((-d/2+12,"front"),(d/2-12,"rear")):
            tapered_leg(o,name+"_"+side+"_foot",5,3,11,(x,y,5.5),"walnut")
    # Arms and back stand on the body base instead of hovering above the plinth.
    soft(o,"left_padded_arm",(17,d-3,48),(-w/2+8.5,0,41.5),f,5)
    soft(o,"right_padded_arm",(17,d-3,48),(w/2-8.5,0,41.5),f,5)
    soft(o,"continuous_back",(w-34,18,59),(0,d/2-11,47.5),f,6)
    # Upholstered seat deck carrying the loose cushions (was an open dark gap).
    soft(o,"seat_deck",(w-33,d-21,17),(0,-1.5,25.5),f,4)
    count=2 if w<210 else 3
    seatw=(w-35)/count
    for i in range(count):
        x=-w/2+17.5+seatw*(i+.5)
        # Cushions bed 0.8 cm into the deck; compression varies slightly per seat (lived-in).
        puffed(o,"seat_cushion_%d"%i,(seatw-1.2,d-31,14),(x,-7,40.2),f,.075+.012*((i*7)%3),i,welts=(7,21))
        puffed(o,"back_cushion_%d"%i,(seatw-3,14,31),(x,d/2-24,62),f,.045,i+13,welts=(7,21),welt_r=.38)
    # Optional throw pillows add upholstered silhouettes rather than naked block geometry.
    for i,s in enumerate((-1,1)):
        x=s*(w/2-34)
        ob=puffed(o,"loose_pillow_%d"%i,(30,11,30),(x,d/2-36,66),f,.05,i+21)
        ob.rotation_euler[1]=s*.14
    return o

def two_seat(p):
    o=root("sofa_two_seat");return sofa_core(o,p["width"],p["depth"],p)
def three_seat(p):
    o=root("sofa_three_seat");return sofa_core(o,p["width"],p["depth"],p)
def L_corner(p):
    o=root("sofa_L_corner")
    w,d=p["width"],p["depth"];f=p["fabric"]
    sofa_core(o,w,d,p)
    side=-1 if p["chaise_side"]=="left" else 1
    x=side*(w/2-47)
    length=p["chaise_depth"]
    extension=length-d
    soft(o,"chaise_extended_base",(77,extension+11,26),(x,-d/2-extension/2+4,21),f,5)
    puffed(o,"chaise_seat",(77,extension+14,14),(x,-d/2-extension/2+4,40.2),f,.06,5,welts=(7,21))
    soft(o,"chaise_end_roll",(75,12,13),(x,d/2-length+10,42),f,5)
    tapered_leg(o,"chaise_front_foot",4.6,3.3,10,(x,d/2-length+15,5),"walnut")
    line(o,"chaise_stitch",[(x-33,d/2-length+13,48),(x+33,d/2-length+13,48)],1.5,"linen_oat")
    return o

def install(register):
    def meta(w,d):
        return {"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,83],"size":[w,d,83]},"mount":"floor","clearance_cm":{"front":75,"side":25},"support_surfaces":[],"role":"sofa","description":"Soft multi-cushion sofa with upholstery seams and rounded pads"}
    common={"depth":number("depth",89,78,110,"Sofa depth"),"fabric":choice("sofa_fabric",["sofa_fabric","linen","fabric_clay"],"Upholstery textile")}
    rules=[{"relation":"wall","description":"Place sofa back near wall while preserving main walking line","room_functions":["living","multi_use","attic_study"]},{"relation":"floor","description":"All support feet rest on finished floor"}]
    register("sofa","two_seat",two_seat,{"width":number("width",182,150,208,"Overall width"),**common},meta(182,89),rules)
    register("sofa","three_seat",three_seat,{"width":number("width",235,211,290,"Overall width"),**common},meta(235,89),rules)
    register("sofa","L_corner",L_corner,{"width":number("width",265,225,320,"Overall width"),**common,"chaise_depth":number("chaise_depth",163,135,205,"Full chaise projection"),"chaise_side":choice("left",["left","right"],"Orientation from sofa front")},meta(265,163),[{"relation":"corner","description":"Place long back against main wall and chaise along adjacent wall","room_functions":["living","multi_use"]},{"relation":"floor","description":"Support feet and chaise foot rest on floor"}],catalog_label_params=["width","depth","chaise_depth","chaise_side"])
