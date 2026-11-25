"""Helium latex balloons: single and cluster (3-5). Each balloon is a turned teardrop body
(R/H ~ 0.85, slightly pointed toward the neck) with a rolled knot; the string (curling ribbon)
runs from the knot down to the anchor and curls in a few loose spirals just above it.
Origin = the anchor point where the string meets the floor / table top (z=0); the balloons float
above (mount: surface; floor is allowed too - see layout_rules). Anchor: small turned balloon
weight (brass / ceramic) or none (string end lies on the surface).
All variation from integer `seed` (lean, string sway, cluster arrangement). Deterministic.
"""
import math
from mathutils import Vector, Matrix
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import rng, mesh_object, add_sweep, decor_meta
from interior_engine.catalog.items._festive import lathe_into
from interior_engine.catalog.items._tabletop import catmull

COLORS = ["balloon_blush", "balloon_sage", "balloon_cream", "balloon_clay", "balloon_gold"]
PALETTES = {"blush_mix": ["balloon_blush", "balloon_cream", "balloon_gold", "balloon_blush", "balloon_sage"],
            "sage_mix": ["balloon_sage", "balloon_cream", "balloon_sage", "balloon_gold", "balloon_clay"],
            "neutral": ["balloon_cream", "balloon_gold", "balloon_cream", "balloon_blush", "balloon_cream"],
            "earth": ["balloon_clay", "balloon_cream", "balloon_sage", "balloon_clay", "balloon_gold"]}
RIBBON = {"balloon_gold": "ribbon_gold", "balloon_cream": "ribbon_ivory"}


def body_profile(Dm):
    """Teardrop balloon section, z=0 at the knot top / neck bottom, height ~1.17 D."""
    H = 1.17 * Dm
    ctrl = [(.035, 0), (.07, .03), (.17, .09), (.29, .19), (.39, .31), (.46, .44), (.497, .58), (.49, .7),
            (.45, .8), (.37, .885), (.26, .945), (.13, .985)]
    pts = [(r * Dm, z * H) for r, z in catmull(ctrl, 4)]
    return [(0, -.15)] + pts + [(0, H)], H


# Rolled knot; the last ring (r .36 at the neck) sits inside the closed body neck (r ~.035 D,
# body pole 1.5 mm lower). The (0, .05) pole caps it so every shell is closed (2026-11-11 QA:
# the former open rim was a hidden overlap join, not a visible hole).
# 2026-11-14 form QA: radii x1.45 so the rolled lip reads at room scale (~1.6 cm wide); the neck
# ring (r .52) still sits inside the body neck (r >= .035 D = .7 cm at the smallest diameter).
KNOT = [(0, -1.3), (.46, -1.25), (.75, -1.0), (.8, -.65), (.61, -.3), (.44, -.1), (.52, 0), (0, .05)]


def _balloon(V, F, FM, mi, base, Dm, lean_axis, lean):
    """Balloon whose knot bottom sits at `base`, leaning by `lean` rad about lean_axis. Returns
    (knot bottom, top centre, body centre)."""
    prof, H = body_profile(Dm)
    rot = Matrix.Rotation(lean, 3, lean_axis)
    knot = [(r, z + 1.3) for r, z in KNOT]
    lathe_into(V, F, FM, mi, knot, base, 16, rot)
    lathe_into(V, F, FM, mi, [(r, z + 1.3) for r, z in prof], base, 40, rot)
    top = Vector(base) + rot @ Vector((0, 0, H + 1.3))
    ctr = Vector(base) + rot @ Vector((0, 0, .55 * H + 1.3))
    return Vector(base), top, ctr


def _string(V, F, FM, a, b, r, curls=True, idx=0, axis=None):
    """Curling-ribbon string from knot a down to anchor b (cm), gentle sway, spiral curls above b.
    With a weight (b.z > 0) a curled ribbon tail also spills from the weight top onto the surface."""
    pts = []
    n = 24
    sway = Vector((r.uniform(-1, 1), r.uniform(-1, 1), 0)) * 2.0
    for k in range(n + 1):
        t = k / n
        q = a.lerp(b, t) + sway * math.sin(math.pi * t)
        pts.append(q)
    if curls:
        # 2026-11-14 form QA: curls were 1.1 cm spirals of a 0.7 mm string (invisible). Now the
        # last ~22 cm above the anchor is 4 loose turns of ~4.5 cm diameter curling ribbon.
        cut = max(2, int(n * (1 - min(.5, 22 / max(1, (a - b).length)))))
        c0 = pts[cut]; pts = pts[:cut + 1]
        turns = 4.0; m = 64; rad = 2.3
        for k in range(1, m + 1):
            t = k / m
            ang = 2 * math.pi * turns * t
            q = c0.lerp(b + Vector((0, 0, 1.5)), t) + Vector((math.cos(ang) - 1, math.sin(ang), 0)) * rad * math.sin(math.pi * min(1, t * 1.15))
            pts.append(q)
        pts.append(b + Vector((0, 0, .3 if b.z > .01 else .08)))
    add_sweep(V, F, FM, 0, pts, [.1] * len(pts), 6)
    # Ribbon tie round the knot neck (r .44 at 1.2 cm above the knot bottom), following the lean.
    ax = (axis or Vector((0, 0, 1))).normalized()
    e1 = ax.cross(Vector((1, 0, 0)) if abs(ax.x) < .9 else Vector((0, 1, 0))).normalized(); e2 = ax.cross(e1)
    c = a - Vector((0, 0, .1)) + ax * 1.2
    tie = [c + (e1 * math.cos(2 * math.pi * k / 16) + e2 * math.sin(2 * math.pi * k / 16)) * .5 for k in range(17)]
    add_sweep(V, F, FM, 0, tie, [.1] * len(tie), 6)
    if curls and b.z > .01:
        # Curled tail: leaves the weight top horizontally above its shoulder, then drops in a
        # helix to rest on the surface 8-9 cm out. Direction from the string index (no rng use).
        ang0 = math.radians(40 + 137.5 * idx)
        u = Vector((math.cos(ang0), math.sin(ang0), 0))
        tail = []
        m = 70
        for k in range(m + 1):
            t = k / m
            if t < .4:
                s_ = t / .4; rr = .5 + 5.0 * s_; z = b.z + .3 - 1.3 * s_
            else:
                s_ = (t - .4) / .6; rr = 5.5 + 3.5 * s_; z = (b.z - 1.0) * (1 - s_) ** 1.3 + .25 * s_
            pc = b.xy.to_3d() + u * rr; pc.z = z
            amp = 1.1 * min(1.0, t / .25) * min(1.0, (1 - t) * 6)
            side = Vector((-u.y, u.x, 0))
            ph = 2 * math.pi * 5 * t
            q = pc + side * amp * math.cos(ph) + Vector((0, 0, amp * math.sin(ph)))
            q.z = max(.12, q.z)
            tail.append(q)
        add_sweep(V, F, FM, 0, tail, [.1] * len(tail), 6)


def _weight(o, mat, at):
    """Realistic turned balloon weight, ~6.8 cm across x 7.9 cm tall (was 4.5 x 5.25 cm)."""
    V, F, FM = [], [], []
    prof = [(0, 0), (1.9, 0), (2.2, .25), (2.25, .9), (1.9, 2.2), (1.2, 3.3), (.6, 3.9), (.35, 4.6), (.5, 4.9), (.45, 5.2), (0, 5.25)]
    prof = [(rr * 1.5, z * 1.5) for rr, z in prof]
    lathe_into(V, F, FM, 0, prof, at, 32)
    mesh_object(o, "weight", V, F, [mat], FM)
    return 5.25 * 1.5


def _build(o, specs, anchor_mat, r):
    """specs: list of (material, diameter, base Vector, lean_axis, lean)."""
    mats = sorted(set(s[0] for s in specs))
    V, F, FM = [], [], []
    tops = []
    for mat, Dm, base, ax, ln in specs:
        k, top, ctr = _balloon(V, F, FM, mats.index(mat), base, Dm, ax, ln)
        tops.append((k, ctr - k))
    mesh_object(o, "balloons", V, F, mats, FM)
    hz = _weight(o, anchor_mat, (0, 0, 0)) if anchor_mat != "none" else 0.0
    V, F, FM = [], [], []
    for i, (k, axis) in enumerate(tops):
        _string(V, F, FM, k + Vector((0, 0, .1)), Vector((0, 0, hz)), r, curls=True, idx=i, axis=axis)
    rib = RIBBON.get(specs[0][0], "ribbon_ivory")
    mesh_object(o, "strings", V, F, [rib], FM)


def single(p):
    o = root("balloon_single")
    r = rng(p["seed"], 307)
    Dm = p["diameter"]; Ls = p["string_length"]
    base = Vector((r.uniform(-3, 3), r.uniform(-3, 3), Ls))
    ax = Vector((r.uniform(-1, 1), r.uniform(-1, 1), 0)).normalized()
    _build(o, [(p["color"], Dm, base, ax, math.radians(r.uniform(4, 10)))], p["anchor"], r)
    set_dynamic(o, decor=decor_meta(o, "balloons", "round", "surface", 1, base_part="weight" if p["anchor"] != "none" else None))
    return o


def cluster(p):
    o = root("balloon_cluster")
    r = rng(p["seed"], 311)
    n = int(p["count"]); Dm = p["diameter"]; Ls = p["string_length"]; spread = p["spread"]
    pal = PALETTES[p["palette"]]
    # heads: two tiers on a golden-angle spiral, pushed apart until they do not intersect
    heads = []
    for i in range(n):
        a = i * math.radians(137.5) + r.uniform(-.2, .2)
        rad = spread * (.35 + .65 * math.sqrt((i + .5) / n))
        d = Dm * r.uniform(.9, 1.06)
        z = Ls + (i % 2) * Dm * .55 + r.uniform(-4, 4) - (Dm * .3 if i == 0 else 0)
        heads.append([Vector((rad * math.cos(a), rad * math.sin(a), z)), d])
    for _ in range(60):
        moved = False
        for i in range(n):
            for j in range(i + 1, n):
                ci = heads[i][0] + Vector((0, 0, .6 * heads[i][1])); cj = heads[j][0] + Vector((0, 0, .6 * heads[j][1]))
                need = (heads[i][1] + heads[j][1]) / 2 * 1.02
                dv = cj - ci
                if dv.length < need:
                    push = dv.normalized() if dv.length > 1e-6 else Vector((1, 0, 0))
                    push.z *= .5
                    s = (need - dv.length) / 2 + .05
                    heads[i][0] -= push * s; heads[j][0] += push * s; moved = True
        if not moved:
            break
    specs = []
    for i, (b, d) in enumerate(heads):
        out = Vector((b.x, b.y, 0))
        ax = Vector((-out.y, out.x, 0)).normalized() if out.length > 1e-6 else Vector((1, 0, 0))
        lean = math.atan2(out.length, b.z) * 1.6 + math.radians(r.uniform(0, 4))
        specs.append((pal[i % len(pal)], d, b, ax, lean))
    _build(o, specs, p["anchor"], r)
    set_dynamic(o, decor=decor_meta(o, "balloons", "round", "surface", 1, base_part="weight" if p["anchor"] != "none" else None))
    return o


def install(register):
    seed = {"type": "integer", "default": 3, "minimum": 0, "maximum": 9999, "unit": "unitless", "description": "Variation seed (lean, string sway, arrangement)"}
    anchor = choice("brass", ["brass", "ceramic", "none"], "Balloon weight at the string end (none: string end lies on the surface)")
    rules = [{"relation": "beside", "description": "Floor anchor beside the dining table / sofa end / gift table, not in walkways or chair pull-back zones; balloon tops >= 30 cm below the ceiling and >= 40 cm from pendant lamps, candles and string lights",
              "room_functions": ["dining", "living", "multi_use"]},
             {"relation": "on_top", "description": "Table anchor (string_length 40-80): at a table / sideboard corner, never above place settings or the cake; counts as one festive decor group"}]

    def meta(w, h, desc):
        return {"bbox_cm": {"min": [-w / 2, -w / 2, 0], "max": [w / 2, w / 2, h], "size": [w, w, h]}, "mount": "surface",
                "clearance_cm": {"above": 30, "to_flame": 60, "to_lamp": 40}, "support_surfaces": [], "role": "decor", "description": desc,
                "decor": {"category": "balloons", "footprint_cm": [4.5, 4.5], "footprint_area_cm2": 15.9, "footprint_shape": "round",
                          "groups": 1, "host_surface": "surface", "canopy_cm": [w, w]}}
    register("balloon", "single", single, {
        "diameter": number("diameter", 28, 20, 40, "Balloon diameter (height ~1.17 x diameter)"),
        "string_length": number("string_length", 120, 30, 220, "Anchor (z=0) to knot: ~130-160 from the floor, 40-80 from a table top"),
        "color": choice("balloon_blush", COLORS, "Latex colour (gold = metallic satin latex)"),
        "anchor": anchor, "seed": seed},
        meta(34, 155, "Single helium latex balloon: teardrop body with rolled knot, curling-ribbon string to a small weight."),
        rules, catalog_label_params=["diameter", "string_length", "color"])
    register("balloon", "cluster", cluster, {
        "count": {"type": "integer", "default": 5, "minimum": 3, "maximum": 5, "unit": "unitless", "description": "Number of balloons (3-5)"},
        "diameter": number("diameter", 28, 20, 36, "Mean balloon diameter (each varies +-8%)"),
        "string_length": number("string_length", 140, 40, 220, "Anchor (z=0) to the lowest knots"),
        "spread": number("spread", 20, 8, 40, "Plan radius of the bunch of heads"),
        "palette": choice("blush_mix", list(PALETTES), "Colour mix"),
        "anchor": anchor, "seed": seed},
        meta(70, 205, "Bunch of 3-5 helium latex balloons on one weight: two tiers of heads leaning out, strings converging to the weight with ribbon curls."),
        rules, catalog_label_params=["count", "diameter", "palette"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_arch(params):
    return _group05_create(491, params)
