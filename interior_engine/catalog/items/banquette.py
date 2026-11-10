"""Parametric wall-backed upholstered banquettes, standalone item forms."""
from interior_engine.catalog.modeling import root, cube, soft, line
from interior_engine.catalog.registry import number, choice


def _module(o, tag, length, depth, sh, bh, x, y, fabric, wood):
    """One independently supported upholstered bench unit; dimensions are centimetres."""
    cube(o, tag+"_plinth", (length-3,depth-3,sh-11), (x,y,(sh-11)/2),
         wood, 3)
    cube(o, tag+"_toe_recess", (length-7,depth-7,8), (x,y,4), "dark_wood", 1)
    soft(o, tag+"_seat", (length-3,depth-3,11), (x,y,sh-5.5),fabric,3)
    soft(o, tag+"_back", (length-3,12,bh-sh+10),
         (x,y+depth/2-7,(sh+bh)/2-5),fabric,3.5)
    # Individually stitched channels read as upholstery rather than one cube.
    n=max(2,int(length//58))
    for i in range(1,n):
        sx=x-length/2+i*length/n
        line(o,tag+"_seam_%02d"%i,
             [(sx,y+depth/2-13,sh+5),(sx,y+depth/2-13,bh-5)],
             1.1,"linen_oat")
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
    soft(o,"return_seat",(run-4,ret_depth,11),
         (x,-depth/2+ret_depth/2,p["seat_height"]-5.5),p["fabric"],3)
    soft(o,"return_back",(12,ret_depth,p["back_height"]-p["seat_height"]+10),
         (x-run/2+7,-depth/2+ret_depth/2,
          (p["seat_height"]+p["back_height"])/2-5),p["fabric"],3.4)
    for i in range(1,3):
        sy=-depth/2+ret_depth*i/3
        line(o,"return_seam_%02d"%i,
             [(x-run/2+13,sy,p["seat_height"]+5),
              (x-run/2+13,sy,p["back_height"]-5)],1.1,"linen_oat")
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
