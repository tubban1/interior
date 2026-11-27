"""Side tables: round_pedestal (turned column on a disc foot) and c_shape (tube C-frame that slides
under a sofa with the top over the seat).

Centred on x=y=0, standing on z=0. c_shape: the upright is on the -Y side; base runners and top
extend towards +Y, so +Y is the side that slides under the sofa. Tops have a 3 mm edge radius.
The top is written to metadata.support_surfaces per instance. Inputs in cm. No random numbers.
"""
import math
from interior_engine.catalog.modeling import root, cube
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.lamp import lathe, rod, tube, _round
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._occasional import TOPS, frame_for, outline_rrect, slab, surface
from interior_engine.catalog.items.coffee_table import round_top, top_thickness


def round_pedestal(p):
    o = root("side_table_round_pedestal")
    d, h, top = p["diameter"], p["height"], p["top"]
    t = top_thickness(top) - .5
    round_top(o, "top", d / 2, h, t, top)
    mat = (top if p["frame"] == "match_top" else p["frame"]) if p["column"] == "drum" else frame_for(top, p["frame"])
    under = h - t
    if p["column"] == "turned":
        rb = d * .40; c = max(2.6, d * .065)
        # disc foot with rounded rim, cove into a slim column that swells slightly and flares into a top flange
        prof = [(0, 0), (rb - .6, 0), (rb, .6), (rb, 1.8), (rb - 1.2, 2.6), (c * 1.9, 3.2), (c * 1.35, 5.0),
                (c * 1.05, 9.0), (c, under * .45), (c * .95, under - 8), (c * 1.25, under - 3), (c * 2.4, under - 1.2), (c * 2.4, under), (0, under)]
        lathe(o, "pedestal", _round(prof, .4), mat, 64)
    else:  # drum: solid cylinder with a recessed toe, narrower than the top
        rc = d * .33
        lathe(o, "drum_pedestal", _round([(0, 0), (rc - 1.2, 0), (rc - 1.2, 1.0), (rc, 1.0), (rc, under), (0, under)], .3), mat, 64)
    set_dynamic(o, support_surfaces=[surface("top", "top", h, (d, d), (0, 0, h), 10, "round")])
    return o


def _fillet(points, r):
    return _round(points, r, 5)


def c_shape(p):
    o = root("side_table_c_shape")
    w, d, h, top = p["width"], p["depth"], p["height"], p["top"]
    mat = "metal_dark" if p["frame"] == "match_top" else p["frame"]
    tr = 1.0                     # 2 cm tube
    t = 2.2 if top != "travertine" else 3.0
    under = h - t
    slab(o, "top", outline_rrect(w, d, 3.0), under, h, top, 3.0)
    y_up = -d / 2 + tr + .5      # upright line
    y_end = d / 2 - tr - .5      # runner end (under the sofa)
    for s, side in ((-1, "left"), (1, "right")):
        x = s * (w / 2 - tr - 2.0)
        yz = _fillet([(y_end, tr), (y_up, tr), (y_up, under - tr), (d / 2 - 6.0, under - tr)], 4.0)
        tube(o, "frame_" + side, [(x, y, z) for y, z in yz], tr * 10, mat)
        cube(o, "glide_%s" % side, (2.6, 2.6, .4), (x, y_end - 1.0, .2), "dark_wood", 1.0)
        # 2026-11-11 P2 (audit: tube ends / joints): domed weld caps on both free tube ends and a
        # flat mounting tab with two screws where the upper return carries the top
        rod(o, "end_cap_runner_" + side, (x, y_end - .2, tr), (x, y_end + .45, tr), tr * 1.04, tr * .9, mat, 20, .45)
        rod(o, "end_cap_top_" + side, (x, d / 2 - 6.2, under - tr), (x, d / 2 - 5.55, under - tr), tr * 1.04, tr * .9, mat, 20, .45)
        for q, ym in enumerate((y_up + 7.0, d / 2 - 10.0)):
            cube(o, "top_tab_%s_%d" % (side, q), (3.4, 4.0, .35), (x, ym, under - .175), mat, .6)
            for e, ys in enumerate((ym - 1.1, ym + 1.1)):
                rod(o, "tab_screw_%s_%d_%d" % (side, q, e), (x + s * 1.1, ys, under - .35), (x + s * 1.1, ys, under - .55), .3, .26, "stainless", 12, .06)
    xs = w / 2 - tr - 2.0
    rod(o, "cross_bar_foot", (-xs, y_up + 1.5, tr), (xs, y_up + 1.5, tr), tr, tr, mat, 20, .2)
    rod(o, "cross_bar_end", (-xs, y_end, tr), (xs, y_end, tr), tr, tr, mat, 20, .2)
    rod(o, "cross_bar_top", (-xs, y_up + 1.5, under - tr), (xs, y_up + 1.5, under - tr), tr, tr, mat, 20, .2)
    rod(o, "cross_bar_top_end", (-xs, d / 2 - 7.0, under - tr), (xs, d / 2 - 7.0, under - tr), tr * .8, tr * .8, mat, 20, .2)
    set_dynamic(o, support_surfaces=[surface("top", "top", h, (w, d), (0, 0, h), 6)])
    return o


def install(register):
    top_p = lambda dflt: choice(dflt, TOPS, "Top material: solid wood, honed travertine or cream lacquer")
    rules_round = [{"relation": "beside", "description": "Beside a sofa arm or lounge chair, top within -5..+5 cm of the arm height, 5-10 cm gap; or beside the bed as a nightstand alternative", "room_functions": ["living", "multi_use", "bedroom"]},
                   {"relation": "floor", "description": "Pedestal on the floor; top holds a table lamp, cup or book (support_surfaces)"}]
    rules_c = [{"relation": "beside", "description": "Upright (-Y) in front of the sofa beside the arm, base runners (+Y) slide under the sofa (needs >= 3 cm under-sofa clearance), top overhangs the seat; top 5-15 cm above the seat", "room_functions": ["living", "multi_use", "bedroom"]},
               {"relation": "floor", "description": "Runners with glides on the floor"}]

    def meta(w, d, h, clear, surf, desc):
        return {"bbox_cm": {"min": [-w / 2, -d / 2, 0], "max": [w / 2, d / 2, h], "size": [w, d, h]},
                "mount": "floor", "clearance_cm": clear, "support_surfaces": [surf], "role": "occasional_table", "description": desc}

    rp = {"diameter": number("diameter", 45, 32, 60, "Top diameter"),
          "height": number("height", 55, 42, 68, "Top height"),
          "column": choice("turned", ["turned", "drum"], "Slim turned column on a disc foot, or a solid drum"),
          "top": top_p("walnut"),
          "frame": choice("match_top", ["match_top", "oak", "walnut", "dark_wood", "brass"], "Pedestal material; match_top = same as the top (stone / lacquer tops: oak column, drum takes the top material)")}
    register("side_table", "round_pedestal", round_pedestal, rp,
             meta(45, 45, 55, {"perimeter": 10}, surface("top", "top", 55, (45, 45), (0, 0, 55), 10, "round"),
                  "Round pedestal side table: turned column on a disc foot, or drum."),
             rules_round, catalog_label_params=["diameter", "height", "column"])

    cp = {"width": number("width", 45, 35, 60, "Overall width (x)"),
          "depth": number("depth", 35, 28, 45, "Overall depth (y): how far the top reaches over the seat"),
          "height": number("height", 60, 50, 70, "Top height"),
          "top": top_p("oak"),
          "frame": choice("match_top", ["match_top", "metal_dark", "brass"], "Tube frame; match_top = dark metal")}
    register("side_table", "c_shape", c_shape, cp,
             meta(45, 35, 60, {"front": 10}, surface("top", "top", 60, (45, 35), (0, 0, 60), 6),
                  "C-shaped side table: 2 cm tube C-frame, upright on -Y, runners slide under the sofa (+Y)."),
             rules_c, catalog_label_params=["width", "depth", "height", "frame"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_rect(params):
    return _group05_create(467, params)
