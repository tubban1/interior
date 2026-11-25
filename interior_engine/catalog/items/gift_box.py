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


# ------------------------------------------------------------------ gift_box/flat (round 3)
LID_R = .35   # edge radius rounded_box gives the lid (min(.35, size / 2.05))


def _smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _strip_split(V, F, FM, mat, pts, sides, w, t):
    """Like _festive.strip, but every one of the four long faces (and each end cap) has its own
    vertices. strip() shares the 4 corner vertices, so smooth shading averaged the wide face with
    the 1.2 mm edge (45 deg corner normals) and the satin showed pale, translucent-looking smudges
    wherever the band bent; now only the along-length direction is smoothed."""
    pts = [Vector(p) for p in pts]; n = len(pts); corners = []
    for i in range(n):
        tg = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        tg = tg.normalized() if tg.length > 1e-9 else Vector((0, 0, 1))
        s = Vector(sides[i]); s = (s - tg * s.dot(tg)).normalized()
        nr = tg.cross(s).normalized()
        corners.append([pts[i] + s * (a * w / 2) + nr * (b * t / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])

    def add(p):
        V.append((p.x, p.y, p.z)); return len(V) - 1
    for k in range(4):
        prev = None
        for i in range(n):
            cur = (add(corners[i][k]), add(corners[i][(k + 1) % 4]))
            if prev:
                F.append((prev[0], prev[1], cur[1], cur[0])); FM.append(mat)
            prev = cur
    F.append(tuple(reversed([add(c) for c in corners[0]]))); FM.append(mat)
    F.append(tuple(add(c) for c in corners[-1])); FM.append(mat)


def _band_flat(V, F, FM, W, D, H, lid_h, inset, rw, axis, gap, cross_lift=0.0):
    """Band for gift_box/flat: hugs the body and lid at `gap`, turns over the lid edge on an arc
    concentric with the lid's 3.5 mm edge radius (the r2 45-deg chamfer cut through that radius,
    so the kraft lid poked through the satin at both band ends), and - for the second band of a
    cross - rises by cross_lift only where it passes over the first band, draping back onto the
    lid within ~1 cm instead of floating 1.6 mm over the whole lid."""
    hw = (W if axis == 0 else D) / 2
    o0 = RT / 2 + gap
    hb, hl = hw - inset + o0, hw + o0
    zl = H - lid_h
    zt0 = H + o0
    arc_c = hw - LID_R
    path = [(-hb, .25), (-hb, zl - .3), (-hl, zl), (-hl, H - LID_R)]
    for k in range(1, 8):
        a = math.pi - math.pi / 2 * k / 8
        path.append((-arc_c + (LID_R + o0) * math.cos(a), H - LID_R + (LID_R + o0) * math.sin(a)))
    m = max(8, int(2 * arc_c / .5))
    for k in range(m + 1):
        u = -arc_c + 2 * arc_c * k / m
        bump = 1 - _smooth((abs(u) - (rw / 2 + .25)) / .9) if cross_lift else 0.0
        path.append((u, zt0 + cross_lift * bump))
    for k in range(1, 8):
        a = math.pi / 2 - math.pi / 2 * k / 8
        path.append((arc_c + (LID_R + o0) * math.cos(a), H - LID_R + (LID_R + o0) * math.sin(a)))
    path += [(hl, H - LID_R), (hl, zl), (hb, zl - .3), (hb, .25)]
    pts = [Vector((u, 0, z)) if axis == 0 else Vector((0, u, z)) for u, z in path]
    side = (0, 1, 0) if axis == 0 else (1, 0, 0)
    dense = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, int((b - a).length / 1.5))
        dense += [a.lerp(b, k / n) for k in range(n)]
    dense.append(pts[-1])
    _strip_split(V, F, FM, 0, dense, [side] * len(dense), rw, RT)


def _bow_flat(V, F, FM, H, top, rw, size, r, axis_yaw):
    """Bow for gift_box/flat: the cube's two rolled loops (same construction) with split-normal
    ribbon, and two tails that run diagonally between the bands, drape from the knot onto the
    band crossing and then onto the lid (lower edge 0.3 mm above it), twisting up to ~28 deg and
    curling slightly at the cut end - a ribbon, not a flat 1.2 mm sliver seen edge-on.
    `top` = height of the band crossing's upper face."""
    zk = top + .75 + .25 * size / 6     # low, flat bow: loops centred ~1.4 cm above the crossing
    for s in (0, 1):
        yaw = axis_yaw + math.pi * s + r.uniform(-.12, .12)
        u = Vector((math.cos(yaw), math.sin(yaw), 0)); side = Vector((-math.sin(yaw), math.cos(yaw), 0))
        L = size * r.uniform(.46, .52); hl = size * .22; tilt = math.radians(r.uniform(18, 28))
        roll = math.radians(32)
        up_r = Vector((0, 0, 1)) * math.cos(roll) + side * math.sin(roll)
        side_r = side * math.cos(roll) - Vector((0, 0, 1)) * math.sin(roll)
        pts = []
        for i in range(33):
            ph = 2 * math.pi * i / 32
            x = L * (1 - math.cos(ph)) / 2
            z = hl * math.sin(ph) * ((1 - math.cos(ph)) / 2) ** .6
            x, z = x * math.cos(tilt) - z * math.sin(tilt), x * math.sin(tilt) + z * math.cos(tilt)
            z = max(z, top + .2 - zk)
            pts.append(Vector((0, 0, zk)) + u * x + up_r * z)
        sides = [side_r.lerp(up_r, .15 * math.sin(math.pi * i / 32)) for i in range(33)]
        _strip_split(V, F, FM, 0, pts, sides, rw * 1.05, RT)
        # tail
        jit = math.radians(r.uniform(28, 40) - 34) * .5
        ty = math.radians(-50 if s == 0 else 130) + jit
        tu = Vector((math.cos(ty), math.sin(ty), 0)); ts = Vector((-math.sin(ty), math.cos(ty), 0))
        Lt = size * r.uniform(.55, .7) * .7
        sign = 1 if s else -1
        tp, sd = [], []
        n = 18
        for i in range(n + 1):
            t = i / n
            rho = Lt * t
            rest = top + (H - top) * _smooth((rho - 2.5) / .8)
            rl = math.radians(28) * _smooth((t - .45) / .55) * sign
            zc = rest + RT / 2 + .03 + (rw / 2) * abs(math.sin(rl))
            z = zc + (zk - .3 - zc) * (1 - _smooth(t / .3)) + .3 * max(0.0, (t - .88) / .12) ** 2
            tp.append(tu * rho + Vector((0, 0, z)))
            sd.append(ts * math.cos(rl) + Vector((0, 0, 1)) * math.sin(rl))
        _strip_split(V, F, FM, 0, tp, sd, rw, RT)
    return zk


def _paper(name):
    """Visible paper grain for gift_box/flat (r3: kraft read flat / untextured): the same festive
    paper graph with a ~2.5 mm fibre mottle (noise 420 / m instead of 1400, more detail) and a
    stronger bump; kraft also gets a wider brown range. A named variant, so the bake keeps it."""
    from interior_engine.catalog.items.tableware import material_variant
    ramp = ("#9A7148", "#CFA676") if name == "gift_kraft" else None
    return material_variant(name, name + "_grain", ramp=ramp, noise_scale=420, noise_detail=8,
                            bump_strength=.4, bump_distance=.00028)


def flat(p):
    # 2026-11-17 repair r3 (reviewer: whitish translucent smudges where the ribbon wraps down the
    # sides, kraft without paper grain, a loose tail sliver on the lid edge). gift_box/flat now has
    # its own band / bow builders (split-normal ribbon, arc over the lid edge radius, draped
    # cross band, diagonal draped tails) and a grained paper variant. gift_box/cube is unchanged.
    o = root("gift_box_flat")
    r = rng(p["seed"], 157)
    W, D, H = p["width"], p["depth"], p["height"]
    lid_h = min(4.0, max(1.6, H * .22)); inset = .25; gap = .04
    box = rounded_box(o, "box", (W - 2 * inset, D - 2 * inset, H - .2), (0, 0, (H - .2) / 2), p["paper"], .25, 3)
    lid = rounded_box(o, "lid", (W, D, lid_h), (0, 0, H - lid_h / 2), p["paper"], LID_R, 3)
    paper = _paper(p["paper"])
    box.data.materials[0] = paper; lid.data.materials[0] = paper
    rw = p["ribbon_width"]
    V, F, FM = [], [], []
    _band_flat(V, F, FM, W, D, H, lid_h, inset, rw, 0, gap)
    top = H + RT + gap                                  # upper face of band 1
    if p["ribbon"] == "cross":
        _band_flat(V, F, FM, W, D, H, lid_h, inset, rw, 1, gap, RT + gap)
        top = H + 2 * RT + 2 * gap
    mesh_object(o, "ribbon", V, F, [p["ribbon_color"]], FM)
    if p["bow"] == "on":
        V, F, FM = [], [], []
        size = min(W, D) * .55 + 3
        zk = _bow_flat(V, F, FM, H, top, rw, size, r, math.radians(35))
        mesh_object(o, "bow", V, F, [p["ribbon_color"]], FM)
        kz0, kz1 = top + .02, zk + .7                   # wrapped knot sits ON the band crossing
        rounded_box(o, "bow_knot", (rw * .95, rw * 1.25, kz1 - kz0), (0, 0, (kz0 + kz1) / 2), p["ribbon_color"], .45, 3)
    set_dynamic(o, decor=decor_meta(o, "gift", "rect", "surface", 1, base_part="lid"))
    return o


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
    fmd = meta(30, 22, 12, "Flat gift box (clothes / book size): grained kraft-wrapped body and lid, satin ribbon turning over the lid edge, low bow with two loops and draped tails.")
    # 2026-11-17 repair r3: measured bounds of the default (ribbon 1.6 mm proud of the lid)
    fmd["bbox_cm"] = {"min": [-15.16, -11.16, 0.0], "max": [15.16, 11.16, 13.144], "size": [30.32, 22.32, 13.144]}
    register("gift_box", "flat", flat, params(30, 22, 7, (12, 50), (3, 14), "gift_kraft", "ribbon_rust", 2.0),
             fmd,
             rules, catalog_label_params=["width", "depth", "height", "paper"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_cylinder(params):
    return _group05_create(496, params)
