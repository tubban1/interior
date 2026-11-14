"""S1 slot 81: washing_utility_sink/floor, true distinct topology and authorized PBR slots.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to the shared batch 74-83).
Free-standing stainless laundry tub: a deep open basin (four walls with a rolled 3 cm rim flange
overhanging the walls, so the opening and its depth read in 3/4 views; floor with a drain and
strainer) in front of a flat rear tap deck with a backsplash upstand. The gooseneck faucet and
two lever valves stand on the deck (no longer inside the basin). Four square legs with
levelling feet, a lower shelf and a P-trap under the drain. Front = -Y, centred, floor z=0.
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root, cube, cylinder, line
from interior_engine.catalog.items import _win_batch_74_83 as base


def generate(p):
    o = root("washing_utility_sink_floor")
    w, d, h, m = p["width"], p["depth"], p["height"], p["finish"]
    rim_z = h * .81
    deck_d = 12.0                                 # rear tap deck depth
    by0, by1 = -d / 2, d / 2 - deck_d              # basin footprint (y)
    bd = by1 - by0
    bowl_h = h * .30
    t = 1.2                                       # sheet wall thickness
    flange = 3.0
    zb = rim_z - bowl_h                           # basin floor
    # ---- basin walls (set in by the flange so the rim overhangs them)
    ix0, ix1 = -w / 2 + .8, w / 2 - .8
    iy0 = by0 + .8
    for k, x in enumerate((ix0 + t / 2, ix1 - t / 2)):
        cube(o, "basin_wall_%s" % ("left", "right")[k], (t, by1 - iy0, bowl_h), (x, (iy0 + by1) / 2, zb + bowl_h / 2), m, 3, 2)
    cube(o, "basin_wall_front", (ix1 - ix0 - 2 * t, t, bowl_h), (0, iy0 + t / 2, zb + bowl_h / 2), m, 3, 2)
    cube(o, "basin_wall_back", (ix1 - ix0 - 2 * t, t, bowl_h), (0, by1 - t / 2, zb + bowl_h / 2), m, 3, 2)
    cube(o, "basin_floor", (ix1 - ix0, by1 - iy0, 1.2), (0, (iy0 + by1) / 2, zb + .6), m, 2, 2)
    # rolled rim flange: four strips framing the opening, proud of the walls
    fz = rim_z - .7
    cube(o, "rim_flange_front", (w, flange, 1.4), (0, by0 + flange / 2, fz), m, 6, 3)
    for k, sx in enumerate((-1, 1)):
        cube(o, "rim_flange_%s" % ("left", "right")[k], (flange, bd, 1.4), (sx * (w / 2 - flange / 2), (by0 + by1) / 2, fz), m, 6, 3)
    # ---- rear tap deck + backsplash (the flange's back strip is the deck)
    cube(o, "tap_deck", (w, deck_d + flange, 1.4), (0, d / 2 - (deck_d + flange) / 2, fz), m, 6, 3)
    cube(o, "deck_apron", (w - 1.6, deck_d - 1.0, bowl_h * .45), (0, d / 2 - deck_d / 2 - .5, rim_z - 1.4 - bowl_h * .225), m, 3, 2)
    bs_h = min(14.0, h - rim_z - 1.0)
    cube(o, "backsplash", (w, 1.6, bs_h), (0, d / 2 - .8, rim_z + bs_h / 2 - .2), m, 6, 3)
    # drain, strainer holes and P-trap
    dy = (by0 + by1) / 2
    cylinder(o, "drain", 4.0, .8, (0, dy, zb + 1.3), "metal_dark", 48, .8)
    for a in range(8):
        phi = a * math.tau / 8
        cylinder(o, "drain_hole_%d" % a, .55, .3, (math.cos(phi) * 2.5, dy + math.sin(phi) * 2.5, zb + 1.7), "ceramic_charcoal", 12, 0)
    tail = zb - 14.0
    line(o, "drain_tailpiece_p_trap", [(0, dy, zb), (0, dy, tail + 4), (0, dy + 3, tail), (0, dy + 7, tail + 4), (0, dy + 7, tail + 7),
                                       (0, d / 2 - 4, tail + 7)], 19, "metal_light")
    # ---- faucet and valves on the deck
    yd = d / 2 - deck_d / 2 - .6
    ztop_deck = rim_z
    cylinder(o, "faucet_base", 2.6, 1.6, (0, yd, ztop_deck + .8), "stainless", 40, 2)
    spout_y = by0 + bd * .52
    line(o, "gooseneck_faucet", [(0, yd, ztop_deck + 1.2), (0, yd, h - 9.0), (0, yd - 3.0, h - 2.2), (0, yd - 7.5, h - 1.6),
                                 (0, spout_y + 2.5, h - 5.0), (0, spout_y, h - 11.0)], 12, "stainless")
    cylinder(o, "aerator", 1.5, 1.6, (0, spout_y, h - 11.6), "stainless", 32, 2)
    for side, x in (("hot", -w * .20), ("cold", w * .20)):
        cylinder(o, "valve_body_" + side, 1.9, 3.2, (x, yd, ztop_deck + 1.6), "stainless", 32, 2)
        line(o, "valve_lever_" + side, [(x, yd, ztop_deck + 3.0), (x, yd - 6.0, ztop_deck + 3.8)], 6, "stainless")
        cylinder(o, "valve_index_" + side, .8, .3, (x, yd, ztop_deck + 3.3), "berry_red" if side == "hot" else "fabric_ink", 16, 0)
    # ---- stand: four legs with feet, lower shelf
    for x in (-w / 2 + 4, w / 2 - 4):
        for y in (-d / 2 + 4, d / 2 - 4):
            # front legs carry the basin floor, rear legs run up into the deck apron
            lz = zb if y < by1 else rim_z - 1.4 - bowl_h * .45 + .5
            cube(o, "support_leg_%s_%s" % (x, y), (3.6, 3.6, lz - 1.0), (x, y, 1.0 + (lz - 1.0) / 2), m, 2, 2)
            cylinder(o, "levelling_foot_%s_%s" % (x, y), 1.9, 1.2, (x, y, .6), "rubber_black", 24, 1.5)
    cube(o, "lower_storage_shelf", (w - 6.0, d - 6.0, 1.8), (0, 0, 16), m, 3, 2)
    return base.metadata(o, w, d, h, None, parts={"basin": "open tub with rolled rim flange, walls and floor", "deck": "rear tap deck + backsplash",
                                                  "drain": "strainer + P-trap", "supply": "not connected"})


def install(register):
    w,d,h=74,55,96
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Physical front-to-rear depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Physical overall height (cm)"),
        "finish":choice("stainless",base.MATS,"Native PBR finish for exterior body")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"floor","role":"laundry_utility","clearance_cm":{"front":42,"side":10,"behind":15},
        "support_surfaces":[],"description":"washing_utility_sink/floor: independent physical subassemblies including functional geometry, true part names and assembly constraints. Illustrative only, no operating or safety certification."}
    register("washing_utility_sink","floor",generate,params,metadata,
        [{"relation":"floor","description":"Position and clearances must follow installation constraints; decorative model not a safety-certified device."}],
        catalog_label_params=["width","depth","height","finish"])
