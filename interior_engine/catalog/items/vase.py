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
from interior_engine.catalog.items._decor import rng, mesh_object, add_leaf, add_sweep, curve_pts, vessel_profile, decor_meta, bisque_foot, GLAZED, GOLDEN
from interior_engine.catalog.items._festive import lathe_into
from interior_engine.catalog.items.tableware import material_variant, clear_glass, clear_water, use_material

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


def _ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _round_w(u):
    return math.sin(math.pi * u) ** .6


def _point_at(pts, s):
    """Point and unit tangent at fraction s (0..1) of a polyline."""
    x = max(0.0, min(1.0, s)) * (len(pts) - 1)
    i = min(len(pts) - 2, int(x)); t = x - i
    return pts[i].lerp(pts[i + 1], t), (pts[i + 1] - pts[i]).normalized()


def _eucalyptus(o, r, mouth_r, mouth_z, inner_floor, height_above, n):
    """vase/cylinder eucalyptus (2026-11-17 repair r3: leaves were flat paper discs in rigid pairs,
    some near-black (fabric_ink), and the stems splayed stiffly to one side). Silver-dollar stems:
    tapering 5 -> 2.4 mm stems evenly fanned round the mouth (golden-angle yaw, lean 9-22 deg from
    a low-discrepancy sequence, so the spray is balanced), gently arching; decussate leaf pairs
    (each pair turned 90 deg) shrinking towards the tip, each leaf a solid cupped coin blade on a
    short petiole with its own size / angle, an occasional missing leaf. Blue-grey-green
    textured leaf variants."""
    from interior_engine.catalog.items.plant import thick_blade
    V, F, FM, SV, SF, SM = [], [], [], [], [], []
    for i in range(n):
        yaw = i * GOLDEN + r.uniform(-.2, .2)
        lean = math.radians(9 + 13 * ((i * .618034) % 1) + r.uniform(-2, 2))
        foot = Vector((math.cos(yaw) * mouth_r * .2, math.sin(yaw) * mouth_r * .2, inner_floor + .5))
        mouth = Vector((math.cos(yaw) * mouth_r * .5, math.sin(yaw) * mouth_r * .5, mouth_z))
        d = Vector((math.sin(lean) * math.cos(yaw), math.sin(lean) * math.sin(yaw), math.cos(lean)))
        L = height_above * (.8 + .2 * ((i * .381966) % 1)) * r.uniform(.95, 1.05)
        pts = [foot] + curve_pts(mouth, d, L, math.radians(r.uniform(14, 26)), 10)
        nP = len(pts)
        add_sweep(SV, SF, SM, 0, pts, [.25, .25] + [.25 - .13 * k / (nP - 3) for k in range(nP - 2)], 8)
        above = pts[1:]
        npair = 7
        for j in range(npair):
            s = .13 + .84 * j / (npair - 1)
            p, t = _point_at(above, s)
            p1 = t.cross(Vector((0, 0, 1)))
            p1 = p1.normalized() if p1.length > 1e-6 else Vector((1, 0, 0))
            p2 = t.cross(p1).normalized()
            phi = (j % 2) * math.pi / 2 + yaw + r.uniform(-.3, .3)
            size = (3.9 - 2.0 * s) * r.uniform(.88, 1.1)
            for sgn in (1, -1):
                if r.random() < .08:
                    continue
                dv = (p1 * math.cos(phi) + p2 * math.sin(phi)) * sgn
                dv = (dv + t * .35).normalized()
                base = p + dv * .32
                add_sweep(SV, SF, SM, 0, [p + dv * .1, base + dv * .05], [.06, .05], 6)
                m = r.randrange(2)
                thick_blade(V, F, FM, base, math.atan2(dv.y, dv.x), math.asin(max(-1, min(1, dv.z))) + math.radians(r.uniform(5, 25)),
                            size, size * r.uniform(.85, 1.0), _round_w, r.uniform(.2, .5), .22, 9, 3, (.06, .03),
                            0.0, r.uniform(-.3, .3), mat=m, edge_mat=m, min_half=.03, wave=.05, waves=1.5,
                            wave_phase=r.uniform(0, 6.28))
    fo = mesh_object(o, "foliage", V, F, ["leaf_sage", "leaf_sage"], FM)
    fo.data.materials[0] = material_variant("leaf_sage", "leaf_eucalyptus", ramp=("#7A8F8B", "#A0B4AF"))
    fo.data.materials[1] = material_variant("leaf_sage", "leaf_eucalyptus_dark", ramp=("#687D79", "#8CA09B"))
    mesh_object(o, "stems", SV, SF, ["stem_green"], SM)


def cylinder(p):
    o = root("vase_cylinder")
    d, h, mat = p["diameter"], p["height"], p["finish"]
    R = d / 2
    # 2026-11-17 repair r3 (the r1b waist read as an accidental pinch/wobble; glaze looked flat):
    # a true straight cylinder from a rounded heel, opening only over the top 40 % into the flare
    # and the rolled lip, with faint throwing rings (+/-0.3 mm, ~1.7 cm pitch) that catch light.
    Rt = R * (1 + p["flare"] / 100)
    bead = max(.8, _wall(mat, d) * 1.8)
    z0, zf0, zf1 = h * .05, h * .6, h - bead - .6
    body = [(R * .965, 0), (R, z0)]
    nz = max(8, int((zf1 - z0) / .8))
    for k in range(1, nz):
        z = z0 + (zf1 - z0) * k / nz
        rr = R + (Rt - R) * _ease((z - zf0) / (zf1 - zf0)) if z > zf0 else R
        env = math.sin(math.pi * (z - z0) / (zf1 - z0))
        body.append((rr + .03 * env * math.sin(2 * math.pi * z / 1.7), z))
    body += [(Rt, zf1), (Rt + .36, h - bead * .55), (Rt + .40, h - bead * .2), (Rt + .22, h)]
    _body(o, _round(body, 1.0), mat, d)
    if p["contents"] == "eucalyptus":
        _eucalyptus(o, rng(p["seed"], 71), R - _wall(mat, d), h, .9, h * .9, int(p["stems"]))
    elif p["contents"] != "none":
        _contents(o, p["contents"], rng(p["seed"], 71), R - _wall(mat, d), h, .9, h * .9, int(p["stems"]))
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


def _tulip_petal_w(u):
    return math.sqrt(max(0.0, math.sin(math.pi * min(.999, u) ** .8)))


def _tulip_leaf_w(u):
    return math.sin(math.pi * (.15 + .85 * u) ** .9) ** .8


def _tulip(o, r, inner_floor, mouth_z, height_above):
    """vase/bud single tulip (2026-11-17 repair r3: the head was a crumpled low-poly blob of 14
    random petals; the leaves were flat 0.4 mm flaps). A closed tulip cup of 3 outer + 3 inner
    solid petals (rounded tips curving in at the top, cupped across, 0.7 mm thick) on a green
    receptacle; a tapering 4.8 mm stem; two broad, channelled, 0.9 mm thick leaves that clasp the
    stem just above the neck and arch outward."""
    from interior_engine.catalog.items.plant import thick_blade
    V, F, FM, SV, SF, SM = [], [], [], [], [], []
    foot = Vector((0, 0, inner_floor + .35))
    pts = [foot] + curve_pts(Vector((0, 0, mouth_z)), Vector((.12, .05, 1)), height_above, math.radians(8), 9)
    nP = len(pts)
    add_sweep(SV, SF, SM, 0, pts, [.24, .24] + [.24 - .06 * k / (nP - 3) for k in range(nP - 2)], 10)
    head = pts[-1]
    lathe_into(SV, SF, SM, 0, [(0, -.35), (.24, -.25), (.36, 0), (.32, .2), (0, .3)], head, 16)
    ph = r.uniform(0, 2 * math.pi)
    for k in range(3):
        a = ph + k * 2 * math.pi / 3
        b = head + Vector((math.cos(a) * .15, math.sin(a) * .15, .05))
        thick_blade(V, F, FM, b, a, math.radians(64 + r.uniform(-3, 3)), 4.4 * r.uniform(.96, 1.04), 3.2, _tulip_petal_w,
                    -.85, .42, 14, 4, (.07, .035), 0.0, r.uniform(-.08, .08), mat=2, edge_mat=2, min_half=.03)
        a2 = a + math.pi / 3
        b2 = head + Vector((math.cos(a2) * .08, math.sin(a2) * .08, .15))
        thick_blade(V, F, FM, b2, a2, math.radians(72 + r.uniform(-3, 3)), 4.1, 2.9, _tulip_petal_w,
                    -.7, .4, 14, 4, (.07, .035), 0.0, 0.0, mat=3, edge_mat=3, min_half=.03)
    y0 = r.uniform(0, 2 * math.pi)
    for k, (s, L, W) in enumerate(((.03, 9.5, 2.3), (.2, 8.0, 2.0))):
        p, _t = _point_at(pts[1:], s)
        yaw = y0 + k * math.pi + r.uniform(-.3, .3)
        m = k % 2
        thick_blade(V, F, FM, p, yaw, math.radians(72), L, W, _tulip_leaf_w, 1.25, .5, 18, 3, (.09, .03),
                    0.0, .3 * (1 if k else -1), mat=m, edge_mat=m, min_half=.03, fold_fn=lambda u: .55 - .3 * u,
                    wave=.03, waves=2.0, wave_phase=y0)
    mesh_object(o, "foliage", V, F, ["leaf_green", "leaf_dark", "petal_peony", "petal_blush"], FM)
    mesh_object(o, "stems", SV, SF, ["stem_green"], SM)


def bud(p):
    o = root("vase_bud")
    d, h, mat = p["diameter"], p["height"], p["finish"]
    R = d / 2; nr = max(.9, R * .3)
    ctrl = [(R * .62, 0), (R * .95, h * .2), (R, h * .38), (R * .78, h * .6), (nr, h * .82), (nr * 1.25, h)]
    outer = _spline(ctrl, 24)
    floor_t = .95
    if mat == "glass":
        # 2026-11-17 repair r3 (water read as an opaque olive mass, glass nearly invisible, neck
        # thin-walled): 4.5 mm tinted glass wall and a solid 9.5 mm base, tinted water to ~45 %.
        wall = .45
        ob = lathe(o, "vase", vessel_profile(outer, wall, floor_t), mat, 64)
        # r5 (still an opaque grey-green body, water and stem hidden): alpha-blended clear glass
        # and water (see tableware.clear_glass) - the stem and the waterline show through.
        use_material(ob, clear_glass("glass_vase_clear"))
        lvl = h * .45
        pts = [(r - wall - .05, z) for r, z in outer if floor_t + .4 < z < lvl]
        if pts:
            wprof = [(0.0, floor_t + .03), (max(.1, pts[0][0] - .4), floor_t + .03)] + pts + [(pts[-1][0], lvl), (0.0, lvl)]
            use_material(lathe(o, "water", wprof, "water_clear", 48), clear_water())
    else:
        _body(o, outer, mat, d)
    if p["contents"] == "flower":
        _tulip(o, rng(p["seed"], 97), floor_t if mat == "glass" else .9, h, h * 1.1)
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
    cmd = meta(13, 50, "Straight thrown cylinder vase with a slight flare and rolled lip, optional silver-dollar eucalyptus (decussate coin leaves) or branches.")
    # 2026-11-17 repair r3: measured bounds of the default (vase + 5 eucalyptus stems)
    cmd["bbox_cm"] = {"min": [-12.399, -12.222, 0.0], "max": [10.29, 11.103, 48.343], "size": [22.689, 23.324, 48.343]}
    cmd["decor"]["canopy_cm"] = [22.69, 23.32]
    register("vase", "cylinder", cylinder, cp, cmd,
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
    umd = meta(7, 26, "Small bud vase (thick tinted glass with water, or ceramic) with an optional single tulip.")
    # 2026-11-17 repair r3: measured bounds of the default (glass vase + tulip and its two leaves)
    umd["bbox_cm"] = {"min": [-5.146, -3.548, 0.0], "max": [6.616, 3.548, 27.124], "size": [11.762, 7.096, 27.124]}
    umd["decor"]["canopy_cm"] = [11.76, 7.1]
    register("vase", "bud", bud, up, umd,
             rules, catalog_label_params=["diameter", "height", "finish"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_tabletop(params):
    return _group05_create(475, params)
