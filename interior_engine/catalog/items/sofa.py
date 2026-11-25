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
    # 2026-11-14 form QA r1b (chaise sat on the floor on a skirt while the sofa stood on legs and a
    # plinth; chaise read as a separate ottoman butted against a two-arm sofa): own L builder.
    # sofa_core() is NOT used/changed here (two_seat / three_seat are signed Ready). One L body:
    # the chaise side has no inner arm; its arm runs along the chaise's outer side for the full
    # projection; one L-shaped seat deck and dark plinth at the same heights as the sofa, walnut
    # feet at every corner of the L, one long chaise cushion continuous with the seat cushions.
    o=root("sofa_L_corner")
    w,d=p["width"],p["depth"];f=p["fabric"]
    s=-1 if p["chaise_side"]=="left" else 1
    L=max(p["chaise_depth"],d+20)
    def X(u):                       # u = distance from the chaise-side outer edge
        return s*(w/2-u)
    arm=17.0; cw=min(82.0,(w-2*arm)*.42)   # chaise seat width (between arm and main seats)
    yf=d/2-L                        # chaise front edge (y)
    # --- dark recessed plinth (L) and walnut feet: same heights as the sofa body
    cube(o,"structural_platform",(w-16,d-16,6),(0,0,14),"dark_wood",2.5)
    pl=(d/2-8)-(yf+8)
    cube(o,"chaise_platform",(arm+cw-16,pl,6),(X(8+(arm+cw-16)/2),yf+8+pl/2,14),"dark_wood",2.5)
    feet=[(X(13),d/2-12),(X(13),yf+12),(X(arm+cw-13),yf+12),(X(arm+cw-13),-d/2+12),
          (X(w-13),-d/2+12),(X(w-13),d/2-12)]
    if w>240:feet.append((X(w*.55),d/2-12))
    for i,(x,y) in enumerate(feet):
        tapered_leg(o,"foot_%d"%i,5,3,11,(x,y,5.5),"walnut")
    # --- arms: far arm full sofa depth; chaise arm along the chaise outer side, full projection
    soft(o,"far_padded_arm",(arm,d-3,48),(X(w-arm/2),0,41.5),f,5)
    soft(o,"chaise_padded_arm",(arm,L-3,48),(X(arm/2),d/2-L/2,41.5),f,5)
    # --- continuous back between the arms
    soft(o,"continuous_back",(w-34,18,59),(0,d/2-11,47.5),f,6)
    # --- one L seat deck (main run + chaise run overlap, no seam gap)
    soft(o,"seat_deck",(w-33,d-21,17),(0,-1.5,25.5),f,4)
    cdl=(-d/2+12)-(yf+1.5)
    soft(o,"chaise_seat_deck",(cw+1,cdl,17),(X(arm+cw/2),yf+1.5+cdl/2,25.5),f,4)
    # --- cushions: chaise cushion runs from the back cushions to the chaise front
    cy0=yf+1.0; cy1=d/2-24-7+.5
    puffed(o,"chaise_seat",(cw-1.2,cy1-cy0,14),(X(arm+cw/2),(cy0+cy1)/2,40.2),f,.07,5,welts=(7,21))
    main_w=w-2*arm-cw
    count=2 if main_w<170 else 3
    seatw=main_w/count
    for i in range(count):
        x=X(arm+cw+seatw*(i+.5))
        puffed(o,"seat_cushion_%d"%i,(seatw-1.2,d-31,14),(x,-7,40.2),f,.075+.012*((i*7)%3),i,welts=(7,21))
    backs=[(X(arm+cw/2),cw-3)]+[(X(arm+cw+seatw*(i+.5)),seatw-3) for i in range(count)]
    for i,(x,bw) in enumerate(backs):
        puffed(o,"back_cushion_%d"%i,(bw,14,31),(x,d/2-24,62),f,.045,i+13,welts=(7,21),welt_r=.38)
    for i,u in enumerate((arm+16,w-34)):
        ob=puffed(o,"loose_pillow_%d"%i,(30,11,30),(X(u),d/2-36,66),f,.05,i+21)
        ob.rotation_euler[1]=.14 if X(u)>0 else -.14
    return o

def install(register):
    def meta(w,d):
        return {"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,83],"size":[w,d,83]},"mount":"floor","clearance_cm":{"front":75,"side":25},"support_surfaces":[],"role":"sofa","description":"Soft multi-cushion sofa with upholstery seams and rounded pads"}
    common={"depth":number("depth",89,78,110,"Sofa depth"),"fabric":choice("sofa_fabric",["sofa_fabric","linen","fabric_clay"],"Upholstery textile")}
    rules=[{"relation":"wall","description":"Place sofa back near wall while preserving main walking line","room_functions":["living","multi_use","attic_study"]},{"relation":"floor","description":"All support feet rest on finished floor"}]
    register("sofa","two_seat",two_seat,{"width":number("width",182,150,208,"Overall width"),**common},meta(182,89),rules)
    register("sofa","three_seat",three_seat,{"width":number("width",235,211,290,"Overall width"),**common},meta(235,89),rules)
    register("sofa","L_corner",L_corner,{"width":number("width",265,225,320,"Overall width"),**common,"chaise_depth":number("chaise_depth",163,135,205,"Full chaise projection"),"chaise_side":choice("left",["left","right"],"Orientation from sofa front")},meta(265,163),[{"relation":"corner","description":"Place long back against main wall and chaise along adjacent wall","room_functions":["living","multi_use"]},{"relation":"floor","description":"Support feet and chaise foot rest on floor"}],catalog_label_params=["width","depth","chaise_depth","chaise_side"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_sleeper(params):
    return _group05_create(355, params)
