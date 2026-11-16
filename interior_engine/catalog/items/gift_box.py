"""Gift boxes: cube and flat. Wrapped box body + overlapping lid (both with baked 2-4 mm edge
radius), satin ribbon bands that step out over the lid edge, and a bow (two swept ribbon loops,
two tails lying on the lid, a wrapped knot). Ribbon can cross (both directions) or run one way.
Centred on x=y=0, standing on z=0 (mount: surface or floor). Deterministic: no random numbers
except the seeded tail angles.
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import rng, mesh_object, decor_meta
from interior_engine.catalog.items._festive import rounded_box, strip

PAPERS = ["gift_kraft", "gift_cream", "gift_sage", "gift_ink", "gift_clay"]
RIBBONS = ["ribbon_ivory", "ribbon_rust", "ribbon_sage", "ribbon_gold"]
RT = .12   # ribbon thickness (cm)


def _band(V, F, FM, W, D, H, lid_h, inset, rw, lift, axis, gap=0.0):
    """Ribbon band around the box along X (axis 0) or Y (axis 1), stepping out over the lid.
    `gap` lifts the band's inner face off the paper (0 = flush, as built for gift_box/cube)."""
    half_b = (W if axis == 0 else D) / 2 - inset + RT / 2 + lift + gap
    half_l = (W if axis == 0 else D) / 2 + RT / 2 + lift + gap
    zt = H + RT / 2 + lift + gap; zl = H - lid_h
    path = [(-half_b, .25), (-half_b, zl - .3), (-half_l, zl), (-half_l, zt - .4), (-half_l + .4, zt),
            (half_l - .4, zt), (half_l, zt - .4), (half_l, zl), (half_b, zl - .3), (half_b, .25)]
    pts = [Vector((u, 0, z)) if axis == 0 else Vector((0, u, z)) for u, z in path]
    side = (0, 1, 0) if axis == 0 else (1, 0, 0)
    # densify so the band bends cleanly at the lid corners
    dense = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, int((b - a).length / 2))
        dense += [a.lerp(b, k / n) for k in range(n)]
    dense.append(pts[-1])
    strip(V, F, FM, 0, dense, [side] * len(dense), rw, RT)


def _bow(V, F, FM, H, rw, size, r, axis_yaw, tail_scale=1.0):
    zk = H + 2 * RT + .9 * size / 6
    for s in (0, 1):
        yaw = axis_yaw + math.pi * s + r.uniform(-.12, .12)
        u = Vector((math.cos(yaw), math.sin(yaw), 0)); side = Vector((-math.sin(yaw), math.cos(yaw), 0))
        L = size * r.uniform(.46, .52); hl = size * .22; tilt = math.radians(r.uniform(18, 28))
        # 2026-11-14 form QA r2 (bow_loop: seen end-on a loop stood up like a flat tag): roll each
        # loop plane ~32 deg about its own axis so the loop opens sideways and reads as a loop from
        # every view. Fixed angle (no extra random draw) keeps the seeded tail angles unchanged.
        roll = math.radians(32)
        up_r = Vector((0, 0, 1)) * math.cos(roll) + side * math.sin(roll)
        side_r = side * math.cos(roll) - Vector((0, 0, 1)) * math.sin(roll)
        pts = []
        for i in range(33):
            ph = 2 * math.pi * i / 32
            x = L * (1 - math.cos(ph)) / 2
            z = hl * math.sin(ph) * ((1 - math.cos(ph)) / 2) ** .6
            x, z = x * math.cos(tilt) - z * math.sin(tilt), x * math.sin(tilt) + z * math.cos(tilt)
            z = max(z, H + 2 * RT + .2 - zk)
            pts.append(Vector((0, 0, zk)) + u * x + up_r * z)
        # slight twist toward the knot keeps the two loop ends from coinciding
        sides = [side_r.lerp(up_r, .15 * math.sin(math.pi * i / 32)) for i in range(33)]
        strip(V, F, FM, 0, pts, sides, rw * 1.05, RT)
        # tail: from the knot down onto the lid, lying on it, ending in a soft curl
        ty = yaw + math.radians(r.uniform(28, 40)) * (1 if s else -1)
        tu = Vector((math.cos(ty), math.sin(ty), 0)); ts = Vector((-math.sin(ty), math.cos(ty), 0))
        Lt = size * r.uniform(.55, .7) * tail_scale
        tp = [Vector((0, 0, zk - .3))]
        for i in range(1, 13):
            t = i / 12
            zz = max(H + 2.3 * RT, zk - .3 - (zk - H) * min(1, t * 3)) + .25 * max(0, t - .85) * 6
            tp.append(tu * (Lt * t) + Vector((0, 0, zz)))
        strip(V, F, FM, 0, tp, [ts] * len(tp), rw, RT)


def _box(p, name, r, gap=0.0, tail_scale=1.0):
    o = root(name)
    W, D, H = p["width"], p["depth"], p["height"]
    lid_h = min(4.0, max(1.6, H * .22)); inset = .25
    rounded_box(o, "box", (W - 2 * inset, D - 2 * inset, H - .2), (0, 0, (H - .2) / 2), p["paper"], .25, 3)
    rounded_box(o, "lid", (W, D, lid_h), (0, 0, H - lid_h / 2), p["paper"], .35, 3)
    rw = p["ribbon_width"]
    V, F, FM = [], [], []
    _band(V, F, FM, W, D, H, lid_h, inset, rw, 0, 0, gap)
    if p["ribbon"] == "cross":
        _band(V, F, FM, W, D, H, lid_h, inset, rw, RT + gap, 1, gap)
    mesh_object(o, "ribbon", V, F, [p["ribbon_color"]], FM)
    if p["bow"] == "on":
        V, F, FM = [], [], []
        size = min(W, D) * .55 + 3
        Hb = H + (RT + 2 * gap if p["ribbon"] == "cross" else gap)
        _bow(V, F, FM, Hb, rw, size, r, math.radians(35), tail_scale)
        mesh_object(o, "bow", V, F, [p["ribbon_color"]], FM)
        zk = Hb + 2 * RT + .9 * size / 6
        rounded_box(o, "bow_knot", (rw * .95, rw * 1.25, max(1.2, size * .16)), (0, 0, zk - .1), p["ribbon_color"], .45, 3)
    set_dynamic(o, decor=decor_meta(o, "gift", "rect", "surface", 1, base_part="lid"))
    return o


def cube(p):
    return _box(p, "gift_box_cube", rng(p["seed"], 151))


def flat(p):
    # 2026-11-16 batch1 QA: the flush ribbon z-fought the paper on the box sides (whitish smudges)
    # and a full-length tail hung over the lid edge as a stray sliver. The flat box lifts the
    # ribbon 0.4 mm off the paper and keeps the tails on the lid. gift_box/cube (published) is unchanged.
    return _box(p, "gift_box_flat", rng(p["seed"], 157), gap=.04, tail_scale=.62)


def install(register):
    def params(w, d, h, rng_w, rng_h, paper, ribbon, rw):
        return {"width": number("width", w, *rng_w, "Box width (X)"),
                "depth": number("depth", d, *rng_w, "Box depth (Y)"),
                "height": number("height", h, *rng_h, "Box height including the lid"),
                "paper": choice(paper, PAPERS, "Wrapping paper / box board colour"),
                "ribbon_color": choice(ribbon, RIBBONS, "Satin ribbon colour"),
                "ribbon": choice("cross", ["cross", "single"], "Ribbon both ways or one band along X"),
                "ribbon_width": number("ribbon_width", rw, 1.2, 4.0, "Ribbon width"),
                "bow": choice("on", ["on", "off"], "Bow on top"),
                "seed": {"type": "integer", "default": 2, "minimum": 0, "maximum": 9999, "unit": "unitless",
                         "description": "Variation seed (bow loop / tail angles)"}}
    rules = [{"relation": "on_top", "description": "On a dining / coffee / side table, sideboard or bed beside the cake or at a place setting; 1-3 boxes of different sizes stacked or grouped count as ONE decor group",
              "room_functions": ["dining", "living", "bedroom", "multi_use"]},
             {"relation": "floor", "description": "Large boxes may also stand on the floor beside a sofa / tree, not in a walkway"}]

    def meta(w, d, h, desc):
        return {"bbox_cm": {"min": [-w / 2, -d / 2, 0], "max": [w / 2, d / 2, h], "size": [w, d, h]}, "mount": "surface",
                "clearance_cm": {"top": 2}, "support_surfaces": [], "role": "decor", "description": desc,
                "decor": {"category": "gift", "footprint_cm": [w, d], "footprint_area_cm2": w * d, "footprint_shape": "rect",
                          "groups": 1, "host_surface": "surface", "canopy_cm": [w, d]}}
    register("gift_box", "cube", cube, params(18, 18, 16, (8, 40), (6, 40), "gift_sage", "ribbon_ivory", 2.4),
             meta(18, 18, 22, "Cube gift box: wrapped body, overlapping lid, satin ribbon crossing over the lid edge, bow with two loops and tails."),
             rules, catalog_label_params=["width", "height", "paper"])
    register("gift_box", "flat", flat, params(30, 22, 7, (12, 50), (3, 14), "gift_kraft", "ribbon_rust", 2.0),
             meta(30, 22, 12, "Flat gift box (clothes / book size): wrapped body, lid, ribbon and low bow."),
             rules, catalog_label_params=["width", "depth", "height", "paper"])
