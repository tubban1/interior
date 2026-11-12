"""Flowers: bouquet_in_vase - PLACEHOLDER arrangement. Simple but clearly flowers: a turned vase
(glass with visible water, or glazed ceramic), seeded stems fanning out of the mouth into a dome,
cupped rose-like heads (two petal whorls), flat daisy-like heads with a centre disc, and lanceolate
leaves. Later to be replaced by arrangements from the Bloomroom catalogue (metadata.description
and layout_rules say so; metadata.decor has no extra keys because item.v1 forbids them). Centred on x=y=0, standing on z=0 (mount: surface).
Deterministic: all variation from `seed`.
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.lamp import lathe, _round, _spline
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import rng, mesh_object, add_leaf, add_sweep, curve_pts, vessel_profile, decor_meta
from interior_engine.catalog.items._festive import lathe_into

PALETTES = {"blush": ["petal_blush", "petal_peony", "petal_cream"],
            "white": ["petal_cream", "petal_cream", "petal_blush"],
            "coral": ["petal_coral", "petal_blush", "petal_cream"],
            "mixed": ["petal_peony", "petal_coral", "petal_cream"]}


def bouquet_in_vase(p):
    o = root("flowers_bouquet_in_vase"); r = rng(p["seed"], 173)
    D, Hv, mat = p["vase_diameter"], p["vase_height"], p["vase"]
    R = D / 2; wall = .3 if mat == "glass" else .55
    outer = _spline([(R * .8, 0), (R, Hv * .3), (R * .92, Hv * .7), (R * .62, Hv * .9), (R * .7, Hv)], 22)
    lathe(o, "vase", vessel_profile(outer, wall, .8, .25, .6), mat, 64)
    mouth_r = R * .62 - wall
    if mat == "glass":
        wz = Hv * .55
        wp = [(0, .82), (R * .8 - wall - .25, .82)] + [(rr - wall - .05, zz) for rr, zz in outer if .9 < zz < wz] + [(0, wz)]
        wp[-1] = (0, wz); wp.insert(-1, (max(.2, wp[-2][0]), wz))
        lathe(o, "vase_water", wp, "water", 64)
    pal = PALETTES[p["palette"]]
    n = int(p["stems"]); spread = p["spread"]; above = p["height"] - Hv
    V, F, FM = [], [], []          # heads + leaves: mats 0 leaf_green, 1 leaf_dark, 2..4 petals, 5 centre
    SV, SF, SM = [], [], []
    for i in range(n):
        yaw = i * math.radians(137.5) + r.uniform(-.2, .2)
        rad = (i + .5) / n
        lean = math.radians(5 + 30 * rad ** .7 * spread / 30)
        foot = Vector((math.cos(yaw) * mouth_r * .2, math.sin(yaw) * mouth_r * .2, 1.2))
        mouth = Vector((math.cos(yaw) * mouth_r * .55 * rad ** .5, math.sin(yaw) * mouth_r * .55 * rad ** .5, Hv))
        d = Vector((math.sin(lean) * math.cos(yaw), math.sin(lean) * math.sin(yaw), math.cos(lean)))
        Ls = above * (1.0 - .35 * rad ** 1.5) * r.uniform(.9, 1.05)
        pts = [foot] + curve_pts(mouth, d, Ls, math.radians(r.uniform(5, 18)), 7)
        add_sweep(SV, SF, SM, 0, pts, [.22] * len(pts), 6)
        head = pts[-1]
        for k in (2, 4):            # leaves on the stem above the mouth
            if r.random() < .75:
                add_leaf(V, F, FM, r.randrange(2), pts[k], yaw + r.uniform(-1.6, 1.6), math.radians(r.uniform(15, 35)),
                         r.uniform(6, 8.5), r.uniform(1.6, 2.3), "lanceolate", .7, .3, 7, 2)
        col = 2 + (i % 3 if p["palette"] != "white" else (0 if i % 4 else 2))
        size = p["head_size"] * r.uniform(.85, 1.1)
        if i % 3 != 2:              # cupped rose-like head: three ruffled whorls + bud core
            # 2026-11-11 P1: petals were identical stiff cards (origami look). Each petal now has its
            # own size, opening angle, outward rolled lip (negative droop) and a ruffled margin.
            for wi, (cnt, sc, el, lip, zc) in enumerate(((r.randint(6, 8), .64, (34, 48), (-.55, -.25), 0.0),
                                                          (r.randint(5, 6), .50, (55, 66), (-.35, -.12), .22),
                                                          (4, .36, (72, 80), (-.15, .05), .42))):
                for k in range(cnt):
                    a = k * 2 * math.pi / cnt + wi * .45 + r.uniform(-.2, .2)
                    s_ = size * sc * r.uniform(.88, 1.1)
                    add_leaf(V, F, FM, col, head + Vector((0, 0, zc)), a, math.radians(r.uniform(*el)), s_, s_ * .9,
                             "petal", r.uniform(*lip), r.uniform(.4, .6), 7, 3,
                             twist=r.uniform(-.25, .25), wave=r.uniform(.05, .12), waves=1.5, wave_phase=r.uniform(0, 6.28))
            lathe_into(V, F, FM, col, [(0, 0), (size * .16, size * .1), (size * .14, size * .3), (0, size * .36)], head + Vector((0, 0, .2)), 10)
        else:                       # flat daisy / cosmos head with a centre disc
            for k in range(11):
                a = k * 2 * math.pi / 11 + r.uniform(-.08, .08)
                add_leaf(V, F, FM, col, head, a, math.radians(r.uniform(8, 18)), size * .55, size * .2, "lanceolate", .15, .2, 5, 1)
            lathe_into(V, F, FM, 5, [(0, -.05), (size * .17, 0), (size * .14, size * .1), (0, size * .14)], head, 12)
    mesh_object(o, "flowers", V, F, ["leaf_green", "leaf_dark"] + pal + ["fabric_ochre"], FM)
    mesh_object(o, "stems", SV, SF, ["stem_green"], SM)
    dm = decor_meta(o, "flowers", "round", "surface", 1, base_part="vase")
    set_dynamic(o, decor=dm)
    return o


def install(register):
    register("flowers", "bouquet_in_vase", bouquet_in_vase, {
        "vase": choice("glass", ["glass", "ceramic", "ceramic_sage", "terracotta"], "Vase: clear glass (with water) or glazed / raw ceramic"),
        "vase_diameter": number("vase_diameter", 12, 8, 20, "Widest vase diameter"),
        "vase_height": number("vase_height", 18, 10, 30, "Vase height"),
        "height": number("height", 42, 25, 70, "Overall height to the top flower"),
        "spread": number("spread", 30, 10, 50, "How far the stems fan out (outer stem lean, degrees)"),
        "stems": {"type": "integer", "default": 11, "minimum": 5, "maximum": 21, "unit": "unitless", "description": "Number of flower stems"},
        "head_size": number("head_size", 6.5, 4, 10, "Flower head diameter"),
        "palette": choice("blush", list(PALETTES), "Flower colour palette"),
        "seed": {"type": "integer", "default": 5, "minimum": 0, "maximum": 9999, "unit": "unitless", "description": "Variation seed"}},
        {"bbox_cm": {"min": [-15, -15, 0], "max": [15, 15, 42], "size": [30, 30, 42]}, "mount": "surface", "clearance_cm": {"top": 10},
         "support_surfaces": [], "role": "decor",
         "description": "PLACEHOLDER bouquet in a vase (simple rose- and daisy-like heads, leaves, glass vase with water). To be replaced later by the Bloomroom catalogue.",
         "decor": {"category": "flowers", "footprint_cm": [12, 12], "footprint_area_cm2": 113.1, "footprint_shape": "round", "groups": 1,
                   "host_surface": "surface", "canopy_cm": [30, 30]}},
        [{"relation": "on_top", "description": "Centrepiece of a dining table (low enough to see across: overall height <= 45 cm or >= 75 cm), or on a sideboard / coffee / side table support_surface, vase >= 6 cm from the edge; one bouquet = one decor group. PLACEHOLDER: later replaced by a Bloomroom catalogue arrangement (以后接 Bloomroom 目录)",
          "room_functions": ["dining", "living", "bedroom", "multi_use"]}],
        catalog_label_params=["vase", "height", "palette"])
