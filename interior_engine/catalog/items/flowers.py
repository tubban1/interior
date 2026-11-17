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
from interior_engine.catalog.items._decor import rng, mesh_object, add_leaf, add_sweep, curve_pts, vessel_profile, decor_meta, GOLDEN, SHAPES
from interior_engine.catalog.items._festive import lathe_into
from interior_engine.catalog.items.tableware import material_variant, tinted_glass, tinted_water, use_material

# 2026-11-17 repair r3 (petals washed out pale pink-white in three.js): richer, deeper petal
# variants of the festive petal materials (same textured graph, darker / more saturated ramps).
PETALS = {"petal_blush_rich": ("petal_peony", ("#CF8794", "#EAB0B9")),
          "petal_rose_deep": ("petal_peony", ("#AD4F66", "#CC778B")),
          "petal_coral_deep": ("petal_coral", ("#BC5B3C", "#DA8264")),
          "petal_cream_warm": ("petal_cream", ("#DFCBA6", "#F3E5CA"))}
PALETTES = {"blush": ["petal_blush_rich", "petal_rose_deep", "petal_cream_warm"],
            "white": ["petal_cream_warm", "petal_cream_warm", "petal_blush_rich"],
            "coral": ["petal_coral_deep", "petal_blush_rich", "petal_cream_warm"],
            "mixed": ["petal_rose_deep", "petal_coral_deep", "petal_cream_warm"]}


def _rose(V, F, FM, r, head, size, col):
    """Open garden rose: four whorls of broad obovate petals (outer ones turning out at the lip,
    inner ones cupped and closing), a tight spiral core and a green receptacle."""
    k_ = size / 6.5
    lathe_into(V, F, FM, 0, [(0, -.75 * k_), (.32 * k_, -.55 * k_), (.5 * k_, -.12 * k_), (.2 * k_, .05), (0, .08)], head, 16)
    for wi, (cnt, sc, el, dr, fold, zc) in enumerate(((5, .62, 44, -.1, .34, 0.0), (5, .52, 58, -.45, .4, .2),
                                                      (4, .40, 70, -.6, .45, .38), (3, .28, 80, -.5, .5, .52))):
        for k in range(cnt):
            a = k * 2 * math.pi / cnt + wi * .63 + r.uniform(-.12, .12)
            s_ = size * sc * r.uniform(.92, 1.08)
            add_leaf(V, F, FM, col, head + Vector((0, 0, zc * k_)), a, math.radians(el + r.uniform(-4, 4)), s_, s_ * .95,
                     "obovate", dr, fold, 9, 4, twist=r.uniform(-.15, .15), wave=r.uniform(.04, .08), waves=1.5,
                     wave_phase=r.uniform(0, 6.28))
    lathe_into(V, F, FM, col, [(0, .4 * k_), (size * .13, .55 * k_), (size * .12, 1.2 * k_), (size * .05, 1.55 * k_), (0, 1.6 * k_)], head, 16)


def _daisy(V, F, FM, r, head, size, col):
    lathe_into(V, F, FM, 0, [(0, -.5), (.3, -.35), (.42, -.05), (0, .02)], head, 14)
    for k in range(13):
        a = k * 2 * math.pi / 13 + r.uniform(-.08, .08)
        add_leaf(V, F, FM, col, head, a, math.radians(r.uniform(8, 18)), size * .52, size * .2, "lanceolate", .15, .2, 7, 2)
    lathe_into(V, F, FM, 5, [(0, -.05), (size * .1, -.02), (size * .17, .05), (size * .14, size * .1), (size * .07, size * .14), (0, size * .15)], head, 20)


def bouquet_in_vase(p):
    """2026-11-17 repair r3 (reviewer: washed-out petals, near-invisible vase in three.js but a dark
    olive bottle in EEVEE, faceted blob heads, sparse 45 cm bouquet with long bare stems).
    Thick tinted glass vase (4.5 mm wall, 1 cm base) with tinted water; heads placed on a dome
    (golden-angle spiral on a spherical cap from the mouth, inner heads highest) so the bouquet is
    a full, rounded arrangement; finer roses (4 whorls, 9x8 petal grid) and daisies; a collar of
    solid leaves arching over the rim and solid leaves on the stems hide bare stems; deeper petal
    colour variants. Defaults: 36 cm overall, 15 stems."""
    from interior_engine.catalog.items.plant import thick_blade
    o = root("flowers_bouquet_in_vase"); r = rng(p["seed"], 173)
    D, Hv, mat = p["vase_diameter"], p["vase_height"], p["vase"]
    R = D / 2; glass = mat == "glass"
    wall = .45 if glass else .55
    floor_t = 1.0 if glass else .8
    outer = _spline([(R * .8, 0), (R, Hv * .3), (R * .92, Hv * .7), (R * .62, Hv * .9), (R * .7, Hv)], 22)
    vob = lathe(o, "vase", vessel_profile(outer, wall, floor_t, .25, .6), mat, 64)
    mouth_r = R * .62 - wall
    if glass:
        use_material(vob, tinted_glass("glass_vase", "#D6E5DF", .05, .88, wall))
        wz = Hv * .55
        pts = [(rr - wall - .05, zz) for rr, zz in outer if floor_t + .45 < zz < wz]
        wp = [(0, floor_t + .03), (max(.2, pts[0][0] - .4), floor_t + .03)] + pts + [(pts[-1][0], wz), (0, wz)]
        use_material(lathe(o, "vase_water", wp, "water_clear", 64), tinted_water())
    pal = PALETTES[p["palette"]]
    n = int(p["stems"]); above = p["height"] - Hv
    th_max = math.radians(p["spread"] + 18)
    V, F, FM = [], [], []          # mats 0 leaf_green, 1 leaf_dark, 2..4 petals, 5 centre
    SV, SF, SM = [], [], []
    lance = SHAPES["lanceolate"]
    for i in range(n):
        f = (i + .5) / n
        th = th_max * math.sqrt(f)
        az = i * GOLDEN + r.uniform(-.15, .15)
        dv = Vector((math.sin(th) * math.cos(az), math.sin(th) * math.sin(az), math.cos(th)))
        size = p["head_size"] * r.uniform(.85, 1.1)
        Lh = max(4.0, (above - size * .45) * (1 - .2 * f) * r.uniform(.94, 1.03))
        mouth = Vector((math.cos(az) * mouth_r * .55 * math.sqrt(f), math.sin(az) * mouth_r * .55 * math.sqrt(f), Hv))
        foot = Vector((math.cos(az + 2.6) * mouth_r * .35, math.sin(az + 2.6) * mouth_r * .35, floor_t + .4))
        pts = [foot] + curve_pts(mouth, dv, Lh, math.radians(3 + 8 * f), 8)
        add_sweep(SV, SF, SM, 0, pts, [.21] * len(pts), 8)
        head = pts[-1]
        if r.random() < .7:          # a solid leaf on the upper stem
            k = r.choice((3, 4, 5))
            yaw = az + r.uniform(-1.4, 1.4)
            m = r.randrange(2)
            thick_blade(V, F, FM, pts[k], yaw, math.radians(r.uniform(20, 40)), r.uniform(6, 8), r.uniform(1.7, 2.2), lance,
                        .7, .4, 12, 3, (.06, .025), 0.0, r.uniform(-.3, .3), mat=m, edge_mat=m, min_half=.02)
        col = 2 + (i % 3 if p["palette"] != "white" else (0 if i % 4 else 2))
        if i % 3 != 2:
            _rose(V, F, FM, r, head, size, col)
        else:
            _daisy(V, F, FM, r, head, size, col)
    for k in range(9):               # collar of leaves arching out over the rim
        az = k * 2 * math.pi / 9 + r.uniform(-.2, .2)
        b = Vector((math.cos(az) * mouth_r * .55, math.sin(az) * mouth_r * .55, Hv - .3))
        m = k % 2
        thick_blade(V, F, FM, b, az, math.radians(r.uniform(32, 46)), r.uniform(7, 9.5), r.uniform(2.0, 2.6), lance,
                    r.uniform(.9, 1.2), .45, 14, 3, (.07, .025), 0.0, r.uniform(-.3, .3), mat=m, edge_mat=m, min_half=.02,
                    wave=.03, waves=2.0, wave_phase=az)
    fo = mesh_object(o, "flowers", V, F, ["leaf_green", "leaf_dark"] + [PETALS[x][0] for x in pal] + ["fabric_ochre"], FM)
    for slot, key in enumerate(pal):
        fo.data.materials[2 + slot] = material_variant(PETALS[key][0], key, ramp=PETALS[key][1])
    mesh_object(o, "stems", SV, SF, ["stem_green"], SM)
    dm = decor_meta(o, "flowers", "round", "surface", 1, base_part="vase")
    set_dynamic(o, decor=dm)
    return o


def install(register):
    register("flowers", "bouquet_in_vase", bouquet_in_vase, {
        "vase": choice("glass", ["glass", "ceramic", "ceramic_sage", "terracotta"], "Vase: clear glass (with water) or glazed / raw ceramic"),
        "vase_diameter": number("vase_diameter", 12, 8, 20, "Widest vase diameter"),
        "vase_height": number("vase_height", 18, 10, 30, "Vase height"),
        "height": number("height", 36, 25, 70, "Overall height to the top flower"),
        "spread": number("spread", 30, 10, 50, "How far the stems fan out (outer stem lean, degrees)"),
        "stems": {"type": "integer", "default": 15, "minimum": 5, "maximum": 21, "unit": "unitless", "description": "Number of flower stems"},
        "head_size": number("head_size", 6.5, 4, 10, "Flower head diameter"),
        "palette": choice("blush", list(PALETTES), "Flower colour palette"),
        "seed": {"type": "integer", "default": 5, "minimum": 0, "maximum": 9999, "unit": "unitless", "description": "Variation seed"}},
        {"bbox_cm": {"min": [-11.727, -12.215, 0.0], "max": [14.18, 13.36, 35.917], "size": [25.907, 25.576, 35.917]}, "mount": "surface", "clearance_cm": {"top": 10},
         "support_surfaces": [], "role": "decor",
         "description": "PLACEHOLDER domed bouquet in a vase (cupped garden roses and daisies, a collar of leaves, thick tinted glass vase with water). To be replaced later by the Bloomroom catalogue.",
         "decor": {"category": "flowers", "footprint_cm": [12, 12], "footprint_area_cm2": 113.1, "footprint_shape": "round", "groups": 1,
                   "host_surface": "surface", "canopy_cm": [25.91, 25.58]}},
        [{"relation": "on_top", "description": "Centrepiece of a dining table (low enough to see across: overall height <= 45 cm or >= 75 cm), or on a sideboard / coffee / side table support_surface, vase >= 6 cm from the edge; one bouquet = one decor group. PLACEHOLDER: later replaced by a Bloomroom catalogue arrangement (以后接 Bloomroom 目录)",
          "room_functions": ["dining", "living", "bedroom", "multi_use"]}],
        catalog_label_params=["vase", "height", "palette"])
