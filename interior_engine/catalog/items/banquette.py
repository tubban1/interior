"""Parametric wall-backed upholstered banquettes, standalone item forms."""
import math
from interior_engine.catalog.modeling import root, cube, soft, line
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._soft import puffed

BACK_RAKE = math.radians(8)


def _seat_cushions(o, tag, length, depth, sh, x, y, fabric, along="x"):
    """Loose welted box cushions (~55-65 cm each) on a thin upholstered deck."""
    n = max(1, round(length / 60))
    for i in range(n):
        c = -length / 2 + length * (i + .5) / n
        size = (length / n - 1.2, depth, 9) if along == "x" else (depth, length / n - 1.2, 9)
        ctr = (x + c, y, sh - 4.3) if along == "x" else (x, y + c, sh - 4.3)
        puffed(o, tag + "_seat_cushion_%d" % i, size, ctr, fabric, .05, i + 3, welts=(7, 21), welt_r=.36)


def _channel_back(o, tag, length, sh, bh, x, y, fabric, along="x"):
    """Raked back of vertical upholstered channels (replaces a slab with painted seam lines)."""
    h = bh - sh - 2
    n = max(3, round(length / 22))
    zc = sh + h / 2 + 1
    for i in range(n):
        c = -length / 2 + length * (i + .5) / n
        if along == "x":
            ob = puffed(o, tag + "_channel_%02d" % i, (length / n - .5, 10, h), (0, 0, 0), fabric, .03, i + 7)
            ob.location = ((x + c) / 100, y / 100, zc / 100); ob.rotation_euler[0] = -BACK_RAKE
        else:
            ob = puffed(o, tag + "_channel_%02d" % i, (10, length / n - .5, h), (0, 0, 0), fabric, .03, i + 7)
            ob.location = (x / 100, (y + c) / 100, zc / 100); ob.rotation_euler[1] = -BACK_RAKE  # lean toward the -X wall


def _module(o, tag, length, depth, sh, bh, x, y, fabric, wood):
    """One independently supported upholstered bench unit; dimensions are centimetres."""
    cube(o, tag+"_plinth", (length-3,depth-3,sh-11), (x,y,(sh-11)/2),
         wood, 3)
    cube(o, tag+"_toe_recess", (length-7,depth-7,8), (x,y,4), "dark_wood", 1)
    # Upholstered deck + wall-side back panel, loose welted cushions, channel-tufted raked back.
    soft(o, tag+"_seat", (length-3,depth-3,4), (x,y,sh-10.5),fabric,1.5)
    soft(o, tag+"_back", (length-3,6,bh-sh+10),
         (x,y+depth/2-4.5,(sh+bh)/2-5),fabric,2.5)
    _seat_cushions(o, tag, length-4, depth-14, sh, x, y-4.5, fabric)
    _channel_back(o, tag, length-4, sh, bh, x, y+depth/2-12.5, fabric)
    return o


def straight(p):
    o=root("banquette_straight")
    _module(o,"straight",p["length"],p["depth"],p["seat_height"],
            p["back_height"],0,0,p["fabric"],p["wood"])
    return o


def L_corner(p):
    o=root("banquette_L_corner")
    length, depth=p["length"],p["depth"]
    run=62
    # Main unit spans X. Return unit follows the left wall toward room centre.
    spine_y=depth/2-run/2
    _module(o,"main",length,run,p["seat_height"],p["back_height"],
            0,spine_y,p["fabric"],p["wood"])
    ret_depth=max(60,depth-run)
    x=-length/2+run/2
    # A second seat and wall-side back, with a back cushion along the left edge.
    cube(o,"return_plinth",(run-4,ret_depth, p["seat_height"]-11),
         (x,-depth/2+ret_depth/2,(p["seat_height"]-11)/2),p["wood"],2)
    sh,bh,fab=p["seat_height"],p["back_height"],p["fabric"]
    soft(o,"return_seat",(run-4,ret_depth,4),
         (x,-depth/2+ret_depth/2,sh-10.5),fab,1.5)
    soft(o,"return_back",(6,ret_depth,bh-sh+10),
         (x-run/2+4.5,-depth/2+ret_depth/2,(sh+bh)/2-5),fab,2.5)
    # Return cushions stop at the main bench's seat front so the inside corner reads as two
    # butting cushions; the return channels run on into the main bench's back corner.
    _seat_cushions(o,"return",ret_depth-2,run-14,sh,x+4.5,-depth/2+ret_depth/2-1,fab,along="y")
    _channel_back(o,"return",ret_depth+run-18,sh,bh,x-run/2+12.5,-depth/2+(ret_depth+run-18)/2,fab,along="y")
    return o


def install(register):
    common={
        "length":number("length",180,110,260,"Bench length along the wall"),
        "seat_height":number("seat_height",46,40,52,"Seat top height"),
        "back_height":number("back_height",91,75,112,"Back upper edge"),
        "fabric":choice("linen",["linen","sofa_fabric","fabric_clay"],"Upholstery"),
        "wood":choice("oak",["oak","walnut"],"Joinery and base"),
    }
    def meta(length,depth):
        return {
            "bbox_cm":{"min":[-length/2,-depth/2,0],
                       "max":[length/2,depth/2,91],
                       "size":[length,depth,91]},
            "mount":"floor",
            "clearance_cm":{"front":65,"side":12},
            "support_surfaces":[{"name":"seat","max_load_kg":250,
                                 "surface_height_cm":46}],
            "role":"seating",
            "description":"Upholstered wall-backed dining banquette with visible timber plinth"
        }
    rules=[
        {"relation":"wall","description":"Back of bench is placed flush toward a room wall; preserve access at the front",
         "room_functions":["dining","multi_use","living"]},
        {"relation":"floor","description":"Entire joinery base contacts the floor"}
    ]
    register("banquette","straight",straight,
             {"depth":number("depth",65,52,84,"Full front-to-back depth"),**common},
             meta(180,65),rules,catalog_label_params=["length","depth","fabric","wood"])
    register("banquette","L_corner",L_corner,
             {"depth":number("depth",150,120,220,"Corner return overall depth"),**common},
             meta(180,150),
             [{"relation":"corner","description":"Two upholstered backs hug adjacent walls","room_functions":["dining","multi_use"]},*rules[1:]],
             catalog_label_params=["length","depth","fabric","wood"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_standard(params):
    return _group05_create(351, params)
