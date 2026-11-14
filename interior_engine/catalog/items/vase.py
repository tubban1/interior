"""Vases: cylinder, bottle, bud (small vase). Turned sections with a real wall thickness (glass 3 mm,
ceramic 5-6 mm), a recessed foot ring and a rounded lip, so the opening shows a true rim.

Optional contents (deterministic, seeded): eucalyptus stems (paired round leaves), dried branches
(forking twigs) or, for the bud vase, a single flower. Stems reach down inside the vase (visible
through glass). Centred on x=y=0, standing on z=0 (mount: surface).
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.lamp import lathe, _round, _spline
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import rng, mesh_object, add_leaf, add_sweep, curve_pts, vessel_profile, decor_meta, bisque_foot, GLAZED

FINISHES = ["ceramic", "ceramic_sage", "ceramic_charcoal", "terracotta", "glass"]


def _wall(mat, d):
    return .3 if mat == "glass" else max(.45, min(.65, d * .04))


def _body(o, outer, mat, d):
    prof = vessel_profile(outer, _wall(mat, d), .9 if mat != "glass" else .6)
    ob = lathe(o, "vase", prof, mat, 64)
    if mat in GLAZED:
        bisque_foot(ob, prof)


def _contents(o, kind, r, mouth_r, mouth_z, inner_floor, height_above, n):
    V, F, FM, SV, SF, SM = [], [], [], [], [], []
    if kind == "eucalyptus":
        for i in range(n):
            yaw = i * 2.4 + r.uniform(-.3, .3)
            lean = math.radians(r.uniform(8, 28))
            foot = Vector((math.cos(yaw) * mouth_r * .25, math.sin(yaw) * mouth_r * .25, inner_floor + .5))
            mouth = Vector((math.cos(yaw) * mouth_r * .55, math.sin(yaw) * mouth_r * .55, mouth_z))
            d = Vector((math.sin(lean) * math.cos(yaw), math.sin(lean) * math.sin(yaw), math.cos(lean)))
            L = height_above * r.uniform(.7, 1.0)
            pts = [foot] + curve_pts(mouth, d, L, math.radians(r.uniform(20, 45)), 8)
            add_sweep(SV, SF, SM, 0, pts, [.18] * len(pts), 5)
            for j in range(3, len(pts)):
                t = (pts[j] - pts[j - 1]).normalized(); ty = math.atan2(t.y, t.x)
                sz = r.uniform(2.6, 3.8) * (1.15 - .35 * (j / len(pts)))
                for s in (1, -1):
                    add_leaf(V, F, FM, r.randrange(2), pts[j], ty + s * math.radians(r.uniform(70, 100)),
                             math.radians(r.uniform(-30, 10)), sz, sz * .95, "round", .2, .1, 6, 2)
        mats = ["leaf_sage", "leaf_olive"]
    elif kind == "branches":
        for i in range(n):
            yaw = i * 2.3 + r.uniform(-.4, .4)
            lean = math.radians(r.uniform(5, 22))
            foot = Vector((math.cos(yaw) * mouth_r * .2, math.sin(yaw) * mouth_r * .2, inner_floor + .5))
            mouth = Vector((math.cos(yaw) * mouth_r * .5, math.sin(yaw) * mouth_r * .5, mouth_z))
            d = Vector((math.sin(lean) * math.cos(yaw), math.sin(lean) * math.sin(yaw), math.cos(lean)))
            pts = [foot] + curve_pts(mouth, d, height_above * r.uniform(.8, 1.05), math.radians(r.uniform(-8, 12)), 7)
            add_sweep(SV, SF, SM, 1, pts, [.32 - .2 * k / len(pts) for k in range(len(pts))], 5)
            for j in (3, 5, 6):           # forking twigs
                if j >= len(pts):
                    continue
                fy = yaw + r.choice((-1, 1)) * r.uniform(.6, 1.2)
                fd = Vector((math.cos(fy) * .7, math.sin(fy) * .7, .75))
                tw = curve_pts(pts[j], fd, height_above * r.uniform(.15, .3), math.radians(10), 4)
                add_sweep(SV, SF, SM, 1, tw, [.14, .12, .1, .08, .06], 4)
        mats = ["leaf_sage", "leaf_olive"]
    elif kind == "flower":
        foot = Vector((0, 0, inner_floor + .4))
        pts = [foot] + curve_pts(Vector((0, 0, mouth_z)), Vector((.12, .05, 1)), height_above, math.radians(18), 6)
        add_sweep(SV, SF, SM, 0, pts, [.17] * len(pts), 5)
        head = pts[-1]
        for k in range(2):              # two leaves on the stem
            add_leaf(V, F, FM, 0, pts[2 + k * 2], k * 3.0 + .6, math.radians(25), 6.5, 1.6, "lanceolate", .6, .3, 7, 2)
        for k in range(9):              # cupped petals
            a = k * 2 * math.pi / 9 + r.uniform(-.1, .1)
            add_leaf(V, F, FM, 2, head, a, math.radians(r.uniform(45, 62)), 2.7, 2.1, "petal", -.25, .35, 6, 2)
        for k in range(5):
            a = k * 2 * math.pi / 5 + .3
            add_leaf(V, F, FM, 2, head + Vector((0, 0, .2)), a, math.radians(72), 2.0, 1.6, "petal", -.1, .4, 5, 2)
        mats = ["leaf_green", "leaf_dark", "petal_blush"]
    if V:
        mesh_object(o, "foliage", V, F, mats, FM)
    if SV:
        mesh_object(o, "stems", SV, SF, ["stem_green", "walnut"], SM)


def cylinder(p):
    o = root("vase_cylinder")
    d, h, mat = p["diameter"], p["height"], p["finish"]
    R = d / 2
    # 2026-11-14 form QA r1b: legible silhouette - a slight waist, the flare opening over the top
    # third, and a visible rolled (beaded) lip instead of a straight tube.
    Rt = R * (1 + p["flare"] / 100)
    bead = max(.8, _wall(mat, d) * 1.8)
    outer = _round([(R * .97, 0), (R, h * .06), (R * .975, h * .42), (R * .985, h * .62), (Rt, h - bead - .6),
                    (Rt + .36, h - bead * .55), (Rt + .40, h - bead * .2), (Rt + .22, h)], 1.0)
    _body(o, outer, mat, d)
    if p["contents"] != "none":
        _contents(o, p["contents"], rng(p["seed"], 71), R - _wall(mat, d), h, .9, h * .9, int(p["stems"]))
        if p["contents"] == "eucalyptus":
            # silver-dollar eucalyptus reads blue-grey: swap the olive leaf slot for a blue-grey one
            from interior_engine.materials.pbr import create
            for ch in o.children:
                if "__foliage" in ch.name and len(ch.data.materials) > 1:
                    ch.data.materials[1] = create("fabric_ink")
    set_dynamic(o, decor=decor_meta(o, "vase", "round", "surface", base_part="vase"))
    return o


def bottle(p):
    o = root("vase_bottle")
    d, h, mat = p["diameter"], p["height"], p["finish"]
    R = d / 2; nr = p["neck_diameter"] / 2
    ctrl = [(R * .72, 0), (R * .97, h * .16), (R, h * .36), (R * .82, h * .55), (nr * 1.25, h * .70), (nr, h * .80), (nr, h * .93), (nr * 1.18, h)]
    outer = _spline(ctrl, 30)
    _body(o, outer, mat, d)
    if p["contents"] != "none":
        _contents(o, p["contents"], rng(p["seed"], 83), max(.4, nr - _wall(mat, d)), h, .9, h * .85, int(p["stems"]))
    set_dynamic(o, decor=decor_meta(o, "vase", "round", "surface", base_part="vase"))
    return o


def bud(p):
    o = root("vase_bud")
    d, h, mat = p["diameter"], p["height"], p["finish"]
    R = d / 2; nr = max(.9, R * .3)
    ctrl = [(R * .62, 0), (R * .95, h * .2), (R, h * .38), (R * .78, h * .6), (nr, h * .82), (nr * 1.25, h)]
    outer = _spline(ctrl, 24)
    _body(o, outer, mat, d)
    if mat == "glass":
        # 2026-11-14 form QA r1b: water to ~45 % inside the clear glass (stem visible through it)
        lvl = h * .45; wall = _wall(mat, d); z_floor = .6 + .35
        pts = [(r - wall - .06, z) for r, z in outer if z_floor < z < lvl]
        if pts:
            # flat water bottom just above the inner floor, kept inside the floor fillet
            wprof = [(0.0, .62), (max(.1, pts[0][0] - .32), .62)] + pts + [(pts[-1][0], lvl), (0.0, lvl)]
            lathe(o, "water", wprof, "water", 48)
    if p["contents"] == "flower":
        _contents(o, "flower", rng(p["seed"], 97), max(.35, nr - _wall(mat, d)), h, .9, h * 1.4, 1)
    set_dynamic(o, decor=decor_meta(o, "vase", "round", "surface", base_part="vase"))
    return o


def install(register):
    seed = {"type": "integer", "default": 4, "minimum": 0, "maximum": 9999, "unit": "unitless",
            "description": "Variation seed for stems / leaves (deterministic)"}
    stems = {"type": "integer", "default": 5, "minimum": 1, "maximum": 9, "unit": "unitless", "description": "Number of stems or branches"}
    fin = lambda dflt: choice(dflt, FINISHES, "Glazed ceramic (cream / sage / charcoal), raw terracotta, or clear glass (3 mm wall)")
    rules = [{"relation": "on_top", "description": "Core vessel of a tabletop group: on a dining / coffee / side table, sideboard or shelf support_surface, >= 4 cm from the edge; one vase (with its stems) = one decor group; avoid identical vases side by side", "room_functions": ["living", "dining", "bedroom", "multi_use", "study"]}]

    def meta(d, h, desc):
        return {"bbox_cm": {"min": [-d / 2, -d / 2, 0], "max": [d / 2, d / 2, h], "size": [d, d, h]},
                "mount": "surface", "clearance_cm": {"top": 5}, "support_surfaces": [], "role": "decor", "description": desc,
                "decor": {"category": "vase", "footprint_cm": [d, d], "footprint_area_cm2": round(math.pi * d * d / 4, 1),
                          "footprint_shape": "round", "groups": 1, "host_surface": "surface", "canopy_cm": [d, d]}}

    cp = {"diameter": number("diameter", 13, 8, 22, "Base diameter"),
          "height": number("height", 26, 14, 45, "Vessel height"),
          "flare": number("flare", 4, 0, 20, "Mouth flare: top radius +% over the base"),
          "finish": fin("ceramic"),
          "contents": choice("eucalyptus", ["none", "eucalyptus", "branches"], "Stems in the vase"),
          "stems": dict(stems), "seed": dict(seed)}
    cp["flare"]["unit"] = "unitless"
    register("vase", "cylinder", cylinder, cp, meta(13, 50, "Straight cylinder vase with a slight flare, rolled lip, optional eucalyptus or branches."),
             rules, catalog_label_params=["diameter", "height", "finish"])

    bp = {"diameter": number("diameter", 16, 10, 26, "Body diameter"),
          "height": number("height", 30, 18, 48, "Vessel height"),
          "neck_diameter": number("neck_diameter", 3.6, 2.4, 7, "Neck outer diameter"),
          "finish": fin("ceramic_sage"),
          "contents": choice("branches", ["none", "eucalyptus", "branches"], "Stems in the vase"),
          "stems": dict(stems, default=3), "seed": dict(seed)}
    register("vase", "bottle", bottle, bp, meta(16, 55, "Bottle vase: round shoulder, narrow neck, optional dried branches or eucalyptus."),
             rules, catalog_label_params=["diameter", "height", "finish"])

    up = {"diameter": number("diameter", 7, 5, 11, "Body diameter"),
          "height": number("height", 11, 7, 18, "Vessel height"),
          "finish": fin("glass"),
          "contents": choice("flower", ["none", "flower"], "A single flower stem"),
          "seed": dict(seed)}
    register("vase", "bud", bud, up, meta(7, 26, "Small bud vase (glass or ceramic) with an optional single flower."),
             rules, catalog_label_params=["diameter", "height", "finish"])
