"""Coffee tables: round, rect (rounded corners) and nesting (a pair of nesting tables).

Low living-room tables, centred on x=y=0 and standing on z=0. Tops are turned (round) or
rounded-rectangle slabs with a 3 mm edge radius and an under-chamfer so the edge reads thin; stone
(travertine) tops are thicker. Bases: splayed turned tripod legs, a solid drum pedestal, tapered
legs with aprons, waterfall end panels or a slim square-tube metal frame; optional lower shelf.
Every top / shelf is written to metadata.support_surfaces (shape, height, usable size, centre,
clear height) per instance via ob["interior_dynamic_metadata"]. Inputs in cm. No random numbers.
"""
import math
from interior_engine.catalog.modeling import root, cube, cylinder, tapered_leg
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.lamp import lathe, rod, ring, _round
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._occasional import TOPS, frame_for, outline_rrect, slab, surface


def top_thickness(top):
    return 4.0 if top == "travertine" else 3.0


def round_top(o, part, R, h, t, mat, offset=(0, 0)):
    """Turned round top: flat face, 3 mm rounded rim, under-chamfer so the edge looks ~60% thick."""
    ch = min(1.8, t * .45)
    prof = _round([(0, h - t), (R - ch * 1.2, h - t), (R, h - t + ch), (R, h), (0, h)], .3)
    ob = lathe(o, part, prof, mat, 96)
    ob.location = (offset[0] / 100, offset[1] / 100, 0)
    return ob


# ---------------------------------------------------------------- round
def round_table(p):
    o = root("coffee_table_round")
    d, h, top, base = p["diameter"], p["height"], p["top"], p["base"]
    R = d / 2; t = top_thickness(top)
    round_top(o, "top", R, h, t, top)
    if base == "drum":
        mat = top if p["frame"] == "match_top" else p["frame"]
        rc = d * .30
        # recessed toe (1.2 cm shadow gap) so the drum floats visually above the floor
        prof = _round([(0, 0), (rc - 1.5, 0), (rc - 1.5, 1.2), (rc, 1.2), (rc, h - t), (0, h - t)], .3)
        lathe(o, "drum_pedestal", prof, mat, 96)
    else:  # tripod: splayed turned legs into a round apron
        mat = frame_for(top, p["frame"])
        cylinder(o, "under_apron", d * .30, 3.0, (0, 0, h - t - 1.5), mat, 64, 2)
        for i in range(3):
            a = math.radians(90 + 120 * i)
            run, rise = d * .15, h - t - 1.0
            lift = 2.3 * run / math.hypot(run, rise)  # tilted round foot: keep its rim on z=0
            foot = (d * .40 * math.cos(a), d * .40 * math.sin(a), lift)
            head = (d * .25 * math.cos(a), d * .25 * math.sin(a), h - t - 1.0)
            rod(o, "leg_%d" % i, foot, head, 1.5, 2.3, mat, 24, .4)
    set_dynamic(o, support_surfaces=[surface("top", "top", h, (d, d), (0, 0, h), 25, "round")])
    return o


# ---------------------------------------------------------------- rect
def rect_table(p):
    o = root("coffee_table_rect")
    w, d, h, top, base = p["width"], p["depth"], p["height"], p["top"], p["base"]
    t = top_thickness(top); cr = p["corner_radius"]
    slab(o, "top", outline_rrect(w, d, cr), h - t, h, top, 3.0)
    under = h - t
    surfaces = [surface("top", "top", h, (w, d), (0, 0, h), 30)]
    shelf_z = None
    if base == "legs":
        mat = frame_for(top, p["frame"]); ins = 5.0 + min(cr, 8) * .4
        for i, x in enumerate((-w / 2 + ins, w / 2 - ins)):
            for j, y in enumerate((-d / 2 + ins, d / 2 - ins)):
                tapered_leg(o, "leg_%d_%d" % (i, j), 5.0, 3.2, under, (x, y, under / 2), mat, 16)
        for j, y in enumerate((-d / 2 + ins, d / 2 - ins)):
            cube(o, "long_apron_%d" % j, (w - 2 * ins - 3, 2.0, 6), (0, y, under - 3), mat, 1.5)
        for i, x in enumerate((-w / 2 + ins, w / 2 - ins)):
            cube(o, "short_apron_%d" % i, (2.0, d - 2 * ins - 3, 6), (x, 0, under - 3), mat, 1.5)
        inner = (w - 2 * ins + 2, d - 2 * ins + 2)
    elif base == "panel_ends":
        mat = top if p["frame"] == "match_top" else p["frame"]
        pt = 3.6 if top != "travertine" else 4.0
        for i, s in enumerate((-1, 1)):
            cube(o, "end_panel_%d" % i, (pt, d - 1.0, under), (s * (w / 2 - pt / 2 - .4), 0, under / 2), mat, 3.0)
        inner = (w - 2 * pt - 1.0, d - 3.0)
    else:  # metal_frame: 2 x 2 cm square tube posts and rails
        mat = "metal_dark" if p["frame"] == "match_top" else p["frame"]
        ins = 1.6; s2 = 2.0
        for i, x in enumerate((-w / 2 + ins + 1, w / 2 - ins - 1)):
            for j, y in enumerate((-d / 2 + ins + 1, d / 2 - ins - 1)):
                cube(o, "post_%d_%d" % (i, j), (s2, s2, under), (x, y, under / 2), mat, 1.5)
        for j, y in enumerate((-d / 2 + ins + 1, d / 2 - ins - 1)):
            cube(o, "top_rail_long_%d" % j, (w - 2 * ins - 2 * s2, s2, s2), (0, y, under - 1), mat, 1.5)
        for i, x in enumerate((-w / 2 + ins + 1, w / 2 - ins - 1)):
            cube(o, "top_rail_short_%d" % i, (s2, d - 2 * ins - 2 * s2, s2), (x, 0, under - 1), mat, 1.5)
        inner = (w - 2 * ins, d - 2 * ins)
    if p["lower_shelf"] == "shelf":
        st = 2.2; shelf_z = max(10.0, h * .30)
        smat = top if top != "travertine" or base != "legs" else "oak"
        if base == "metal_frame":
            for i, x in enumerate((-w / 2 + ins + 1, w / 2 - ins - 1)):
                cube(o, "shelf_rail_%d" % i, (s2, d - 2 * ins - 2 * s2, s2), (x, 0, shelf_z - st - 1), mat, 1.5)
            sw, sd = w - 2 * ins - 2 * s2, d - 2 * ins
        elif base == "legs":
            sw, sd = inner[0] - 6, inner[1] - 6  # sits on cleats between the legs
            for i, x in enumerate((-sw / 2 - .5, sw / 2 + .5)):
                cube(o, "shelf_cleat_%d" % i, (2.0, sd, 2.0), (x, 0, shelf_z - st - 1), mat, 1.0)
        else:
            sw, sd = inner
        cube(o, "lower_shelf", (sw, sd, st), (0, 0, shelf_z - st / 2), smat, 2.0)
        surfaces.append(surface("lower_shelf", "shelf", shelf_z, (sw, sd), (0, 0, shelf_z), 15, "rect", under - shelf_z))
    set_dynamic(o, support_surfaces=surfaces)
    return o


# ---------------------------------------------------------------- nesting pair
def nesting_layout(p):
    """Large / small sizes, heights and centres. Round: the small table tucks under the large one
    from +X (large legs at 60/180/300 deg, so the small top passes between them). Square: the small
    table slides fully between the large table's legs and is pulled out 45% to the front (-Y)."""
    S, h, shape = p["size"], p["height"], p["shape"]
    hs = min(p["small_height"], h - 6.0)
    if shape == "round":
        Ss = min(p["small_size"], S * .85)
        Rl, Rs = S / 2, Ss / 2
        dx = Rl * .95
        lo, hi = -Rl, dx + Rs
        shift = -(lo + hi) / 2
        cl, cs = (shift, 0.0), (dx + shift, 0.0)
    else:
        ins, leg = 2.6, 2.0
        Ss = min(p["small_size"], S - 2 * ins - 2 * leg - 2.0)
        cy = -S / 2 + .05 * Ss
        lo, hi = cy - Ss / 2, S / 2
        shift = -(lo + hi) / 2
        cl, cs = (0.0, shift), (0.0, cy + shift)
    return S, Ss, h, hs, cl, cs


def nesting(p):
    o = root("coffee_table_nesting")
    top, shape = p["top"], p["shape"]
    mat = "metal_dark" if p["frame"] == "match_top" else p["frame"]
    S, Ss, h, hs, cl, cs = nesting_layout(p)
    t = 2.6 if top != "travertine" else 3.0
    for tag, size, zh, c in (("large", S, h, cl), ("small", Ss, hs, cs)):
        under = zh - t
        if shape == "round":
            R = size / 2
            round_top(o, tag + "_top", R, zh, t, top, c)
            fr = ring(o, tag + "_frame_ring", R * .80, under - .7, .6, mat)
            fr.location = (c[0] / 100, c[1] / 100, 0)
            angles = (60, 180, 300) if tag == "large" else (0, 120, 240)
            for i, a in enumerate(angles):
                x = c[0] + R * .80 * math.cos(math.radians(a)); y = c[1] + R * .80 * math.sin(math.radians(a))
                rod(o, "%s_leg_%d" % (tag, i), (x, y, 0), (x, y, under - .2), .75, .95, mat, 20, .3)
        else:
            slab(o, tag + "_top", outline_rrect(size, size, 1.5), under, zh, top, 3.0, c)
            ins = 2.6
            for i, sx in enumerate((-1, 1)):
                for j, sy in enumerate((-1, 1)):
                    x = c[0] + sx * (size / 2 - ins); y = c[1] + sy * (size / 2 - ins)
                    cube(o, "%s_leg_%d_%d" % (tag, i, j), (2.0, 2.0, under), (x, y, under / 2), mat, 1.5)
            for j, sy in enumerate((-1, 1)):
                cube(o, "%s_rail_x_%d" % (tag, j), (size - 2 * ins - 2, 1.6, 1.6), (c[0], c[1] + sy * (size / 2 - ins), under - .8), mat, 1.2)
            for i, sx in enumerate((-1, 1)):
                cube(o, "%s_rail_y_%d" % (tag, i), (1.6, size - 2 * ins - 2, 1.6), (c[0] + sx * (size / 2 - ins), c[1], under - .8), mat, 1.2)
    shp = "round" if shape == "round" else "rect"
    set_dynamic(o, support_surfaces=[
        surface("large_top", "top", h, (S, S), (cl[0], cl[1], h), 20, shp),
        surface("small_top", "top", hs, (Ss, Ss), (cs[0], cs[1], hs), 12, shp, h - t - hs)])
    return o


# ---------------------------------------------------------------- registration
def install(register):
    top_p = lambda d: choice(d, TOPS, "Top material: solid wood, honed travertine (4 cm) or cream lacquer")

    def meta(w, d, h, surfaces, desc):
        return {"bbox_cm": {"min": [-w / 2, -d / 2, 0], "max": [w / 2, d / 2, h], "size": [w, d, h]},
                "mount": "floor", "clearance_cm": {"to_sofa_front": 40, "walkway": 60},
                "support_surfaces": surfaces, "role": "occasional_table", "description": desc}

    rules = [{"relation": "center", "description": "Centred on the sofa axis in front of the sofa, 40-45 cm from the seat front; length about 1/2-2/3 of the sofa width; height within -5 cm of the seat height", "room_functions": ["living", "multi_use"]},
             {"relation": "on_top", "description": "Stands on the living-room rug when there is one (the rug attaches to the sofa + coffee table group)", "room_functions": ["living", "multi_use"]},
             {"relation": "floor", "description": "Legs / pedestal on the floor; top holds tray, books, vase (support_surfaces)"}]

    rp = {"diameter": number("diameter", 90, 60, 120, "Top diameter"),
          "height": number("height", 40, 30, 48, "Top height"),
          "base": choice("tripod", ["tripod", "drum"], "Three splayed turned legs under a round apron, or a solid drum pedestal with a recessed toe"),
          "top": top_p("oak"),
          "frame": choice("match_top", ["match_top", "oak", "walnut", "dark_wood", "metal_dark", "brass"], "Base material; match_top = same as the top (stone / lacquer tops: oak legs, but a drum takes the top material)")}
    rd = {k: v["default"] for k, v in rp.items()}
    register("coffee_table", "round", round_table, rp,
             meta(90, 90, 40, [surface("top", "top", 40, (90, 90), (0, 0, 40), 25, "round")],
                  "Round coffee table: turned top with thin-looking chamfered rim; tripod legs or drum pedestal."),
             rules, catalog_label_params=["diameter", "height", "base"])

    xp = {"width": number("width", 120, 80, 160, "Overall width (x)"),
          "depth": number("depth", 60, 45, 85, "Overall depth (y)"),
          "height": number("height", 38, 30, 48, "Top height"),
          "corner_radius": number("corner_radius", 4, 0.5, 20, "Plan corner radius of the top"),
          "base": choice("legs", ["legs", "panel_ends", "metal_frame"], "Tapered legs with aprons, waterfall end panels, or a 2 cm square-tube metal frame"),
          "lower_shelf": choice("none", ["none", "shelf"], "Optional lower shelf"),
          "top": top_p("oak"),
          "frame": choice("match_top", ["match_top", "oak", "walnut", "dark_wood", "metal_dark", "brass"], "Base material; match_top = same as the top (metal_frame: dark metal)")}
    register("coffee_table", "rect", rect_table, xp,
             meta(120, 60, 38, [surface("top", "top", 38, (120, 60), (0, 0, 38), 30)],
                  "Rectangular coffee table with rounded plan corners; legs, waterfall ends or metal frame; optional lower shelf."),
             rules, catalog_label_params=["width", "depth", "height", "base"])

    np_ = {"shape": choice("round", ["round", "square"], "Round pair (small tucks in from the side) or square pair (small slides between the large one's legs)"),
           "size": number("size", 70, 50, 90, "Large table diameter / side"),
           "small_size": number("small_size", 52, 35, 75, "Small table diameter / side (limited so it nests)"),
           "height": number("height", 42, 36, 50, "Large table top height"),
           "small_height": number("small_height", 35, 28, 44, "Small table top height (at most height - 6 cm)"),
           "top": top_p("travertine"),
           "frame": choice("match_top", ["match_top", "metal_dark", "brass", "oak"], "Leg frame; match_top = dark metal")}
    nd = {k: v["default"] for k, v in np_.items()}
    S, Ss, h, hs, cl, cs = nesting_layout(nd)
    register("coffee_table", "nesting", nesting, np_,
             meta(S * .95 + S / 2 + Ss / 2, S, h,
                  [surface("large_top", "top", h, (S, S), (cl[0], cl[1], h), 20, "round"),
                   surface("small_top", "top", hs, (Ss, Ss), (cs[0], cs[1], hs), 12, "round", h - 3.0 - hs)],
                  "Pair of nesting coffee tables on slim metal legs; the small one is partly under the large top (small_top clear_height applies to the covered part)."),
             rules, catalog_label_params=["size", "small_size", "height", "shape"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_lift_top(params):
    return _group05_create(465, params)
