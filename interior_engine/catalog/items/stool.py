"""A backless four-legged stool: first true new stool family/form.

The seat is dimension-driven (board/cushion) while tapered support legs retain
a fixed ergonomic cross-section and are repositioned. A high stool receives
additional lower bracing. Distinct named surfaces allow later real Three.js
component/mat-slot mapping; different sizes are NOT new forms.
"""
from interior_engine.catalog.modeling import root,cube,soft,tapered_leg
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

SEAT_MATS=("oak","walnut","linen_oat","linen","fabric_clay")
LEG_MATS=("oak","walnut","dark_wood")

def backless(p):
    r=root("stool_backless")
    w=float(p["width"]);d=float(p["depth"]);h=float(p["height"])
    seat=p["seat_material"];wood=p["legs"]
    t=4.0 if seat in ("oak","walnut") else 6.0
    frame_top=h-t
    if frame_top<35:
        raise ValueError("support legs would be shorter than 35cm")
    if seat in ("oak","walnut"):
        cube(r,"seat_board",(w,d,t),(0,0,h-t/2),seat,bevel_mm=9)
    else:
        soft(r,"upholstered_seat",(w,d,t),(0,0,h-t/2),seat,round_cm=2)
    cube(r,"underseat_wood_frame",(w-4,d-4,2.5),(0,0,frame_top-1.25),wood,bevel_mm=2.2)
    lx=w/2-4.7;ly=d/2-4.7
    for i,(x,y) in enumerate(((-lx,-ly),(-lx,ly),(lx,-ly),(lx,ly))):
        tapered_leg(r,"leg_%d"%i,4.5,3.0,frame_top-2.5,(x,y,(frame_top-2.5)/2),wood,vertices=12)
    if h>=58:
        # Additional structure, a realistic comfortable bar-stool footrest.
        for side,x in (("left",-lx),("right",lx)):
            cube(r,"side_footrest_"+side,(2.3,2*ly,2.3),(x,0,22),wood,bevel_mm=1.5)
        cube(r,"front_footrest",(2*lx,2.3,2.3),(0,-ly,22),wood,bevel_mm=1.5)
    set_dynamic(r,support_surfaces=[{"name":"seat","kind":"seat",
         "surface_height_cm":h,"size_cm":[w-2,d-2],"center_cm":[0,0,h],
         "max_load_kg":100}],
         component_rules={"fixed_parts":["leg_0","leg_1","leg_2","leg_3"],
             "stretch_zone":["seat_board","underseat_wood_frame"],
             "reposition_supports":["leg_0","leg_1","leg_2","leg_3"],
             "material_slots":{"seat":"wood_or_fabric","support":"wood"},
             "height_threshold_footrest_cm":58})
    return r

def install(register):
    params={
      "width":number("width",41,32,52,"Overall stool seat width"),
      "depth":number("depth",36,28,48,"Overall stool seat depth"),
      "height":number("height",46,42,74,"Top of seat"),
      "seat_material":choice("oak",SEAT_MATS,"Wood seat or padded fabric"),
      "legs":choice("walnut",LEG_MATS,"Fixed-section support material")
    }
    meta={
      "bbox_cm":{"min":[-20.5,-18,0],"max":[20.5,18,46],"size":[41,36,46]},
      "mount":"floor","clearance_cm":{"front":50,"side":20,"behind":15},
      "support_surfaces":[{"name":"seat","kind":"seat","surface_height_cm":46,
                          "size_cm":[39,34],"center_cm":[0,0,46],"max_load_kg":100}],
      "role":"seating","description":"Backless wood or upholstered stool, fixed-section tapered legs, parametric seat and optional upper-height brace."
    }
    register("stool","backless",backless,params,meta,
       [{"relation":"floor","description":"Four stable legs, seat top accessible."},
        {"relation":"near","description":"Beside a small table or kitchen bar if height and leg clearance match."}],
       catalog_label_params=["width","height","seat_material"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_bar(params):
    return _group05_create(356, params)
