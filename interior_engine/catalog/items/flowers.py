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
from interior_engine.catalog.items.tableware import material_variant, clear_glass, clear_water, use_material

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


def _basis(axis):
    a = Vector(axis).normalized()
    ref = Vector((1, 0, 0)) if abs(a.x) < .9 else Vector((0, 1, 0))
    e1 = a.cross(ref).normalized()
    e2 = a.cross(e1).normalized()
    return e1, e2, a


def _emit(V, F, FM, LV, LF, LM, base, axis):
    """Append a flower head built in its own frame (z = flower axis) at `base`, turned z -> axis
    (right-handed basis, so the face winding is kept)."""
    e1, e2, a = _basis(axis)
    b = Vector(base); n0 = len(V)
    for x, y, z in LV:
        p = b + e1 * x + e2 * y + a * z
        V.append((p.x, p.y, p.z))
    for f, m in zip(LF, LM):
        F.append(tuple(n0 + i for i in f)); FM.append(m)


def _face(LV, LF, LM, mat, idx, want):
    """Append a face wound so that its normal agrees with the direction `want`."""
    a, b, c = (Vector(LV[i]) for i in idx[:3])
    n = (b - a).cross(c - a)
    if len(idx) == 4:
        n = n + (c - a).cross(Vector(LV[idx[3]]) - a)
    LF.append(tuple(idx) if n.dot(want) >= 0 else tuple(reversed(idx))); LM.append(mat)


def _petal_w(u):
    """Rose petal outline: narrow claw, broad shoulders at ~55 %, wide rounded top."""
    w = .3 + .7 * math.sin(math.pi / 2 * min(1.0, u / .55))
    return w if u <= .55 else w * math.sqrt(max(0.0, 1 - .65 * ((u - .55) / .45) ** 2))


def _cup_petal(LV, LF, LM, mat, a, span, Rb, phi1, zc, curl, t, nu, nv, tuck, ruffle, ph):
    """One rose petal as a solid patch of a bowl of radius Rb (cm) around the flower axis: it is
    curved both along its length (polar angle 14 deg -> phi1; > 90 deg closes over the centre)
    and across its width (it wraps `span` radians around the axis), so it is round wherever it
    is cut and never shows flat facets. Over the top 40 % the section turns outward by `curl`
    radians (rolled-back lip); `tuck` slides one edge under the neighbouring petal (pinwheel
    overlap, no coincident surfaces). The section is integrated along its arc length, so the
    thickness is always applied along the true section normal.
    Inner and outer surface are separate smooth sheets t apart at the midrib, thinning to the
    margin (like _decor.add_leaf: each side has its own outward normals; no 90 degree rim that
    smooth shading would have to average)."""
    phi0 = math.radians(14)
    front, back, nrm = [], [], []
    SUB = 6
    dl = Rb * (phi1 - phi0) / (nu * SUB)
    rr, zz = Rb * math.sin(phi0), zc + Rb * (1 - math.cos(phi0))
    for q in range(nu + 1):
        u = q / nu
        if q:
            for i in range(SUB):
                um = (q - 1 + (i + .5) / SUB) / nu
                e = phi0 + (phi1 - phi0) * um - curl * max(0.0, (um - .6) / .4) ** 2
                rr += math.cos(e) * dl; zz += math.sin(e) * dl
        pn = phi0 + (phi1 - phi0) * u - curl * max(0.0, (u - .6) / .4) ** 2
        w = span / 2 * _petal_w(u)
        fr, bk, nr = [], [], []
        for j in range(-nv, nv + 1):
            v = j / nv
            th = a + v * w
            r2 = rr * (1 + tuck * v) + Rb * u * (.05 * v * v + ruffle * abs(v) * math.sin(2.6 * v + ph))
            n = Vector((math.sin(pn) * math.cos(th), math.sin(pn) * math.sin(th), -math.cos(pn)))
            p = Vector((r2 * math.cos(th), r2 * math.sin(th), zz))
            h = t * (1 - .7 * v * v) * (1 - .5 * u) / 2
            f_, b_ = p - n * h, p + n * h
            fr.append(len(LV)); LV.append((f_.x, f_.y, f_.z))
            bk.append(len(LV)); LV.append((b_.x, b_.y, b_.z))
            nr.append(n)
        front.append(fr); back.append(bk); nrm.append(nr)
    K = 2 * nv
    for q in range(nu):
        a_, b_, A_, B_ = front[q], front[q + 1], back[q], back[q + 1]
        for k in range(K):
            n = nrm[q][k] + nrm[q + 1][k + 1]
            _face(LV, LF, LM, mat, (a_[k], b_[k], b_[k + 1], a_[k + 1]), -n)
            _face(LV, LF, LM, mat, (A_[k], B_[k], B_[k + 1], A_[k + 1]), n)


# whorls, outside in: petals, bowl radius / size, closing angle (deg), lift / size,
# lip curl (rad), grid rows, half columns
ROSE_WHORLS = ((5, .46, 78, 0.0, .8, 9, 3),
               (5, .40, 88, .012, .5, 9, 3),
               (4, .31, 100, .05, .25, 8, 3),
               (4, .22, 112, .12, 0.0, 7, 3),
               (3, .14, 126, .19, 0.0, 6, 3))


def _rose(V, F, FM, r, head, size, col, axis):
    """Garden rose (2026-11-17 repair r5: the r3 head was four whorls of flat leaf blades, which
    read as a faceted low-poly cone). Five whorls of bowl-curved solid petals (_cup_petal): two
    open outer whorls with rolled-back lips, three inner whorls closing over a spiral bud; a
    green receptacle with five reflexed sepals. Built on its own axis and turned to follow the
    stem, so outer roses face outward."""
    LV, LF, LM = [], [], []
    k_ = size / 6.5
    lathe_into(LV, LF, LM, 0, [(0, -.8 * k_), (.35 * k_, -.62 * k_), (.72 * k_, -.15 * k_), (.8 * k_, .1 * k_),
                               (.5 * k_, .24 * k_), (0, .27 * k_)], (0, 0, 0), 16)
    for k in range(5):
        add_leaf(LV, LF, LM, 0, (0, 0, -.2 * k_), k * 2 * math.pi / 5 + .3, math.radians(-18), size * .3, size * .11,
                 "lanceolate", .7, .25, 5, 1)
    for wi, (cnt, rb, ph1, zc, curl, nu, nv) in enumerate(ROSE_WHORLS):
        a0 = wi * .71 + r.uniform(0, .4)
        for k in range(cnt):
            _cup_petal(LV, LF, LM, col, a0 + k * 2 * math.pi / cnt + r.uniform(-.1, .1), 2 * math.pi / cnt * 1.32,
                       rb * size * r.uniform(.96, 1.04), math.radians(ph1 + r.uniform(-3, 3)), zc * size,
                       curl, .07, nu, nv, .06, r.uniform(.015, .04), r.uniform(0, 6.28))
    lathe_into(LV, LF, LM, col, [(0, .2 * size), (.07 * size, .24 * size), (.085 * size, .34 * size),
                                 (.05 * size, .42 * size), (0, .44 * size)], (0, 0, 0), 12)
    _emit(V, F, FM, LV, LF, LM, head, axis)


def _daisy(V, F, FM, r, head, size, col, axis):
    """Daisy / marguerite (r5: 13 flat pointed rays read as a paper star). Two overlapping layers
    of round-tipped strap petals (13 + 11), each cupped along its midrib, rolled like a pinwheel
    so neighbours shingle instead of lying in one plane, and curving down towards the tip; a
    domed ochre disc and a green calyx. Turned to follow the stem."""
    LV, LF, LM = [], [], []
    lathe_into(LV, LF, LM, 0, [(0, -.6), (.3, -.5), (.6, -.14), (.55, .0), (0, .03)], (0, 0, 0), 14)
    rd = size * .1
    for layer, (cnt, lf, pitch0, zoff) in enumerate(((13, .47, 5, .02), (11, .43, 17, .09))):
        for k in range(cnt):
            a = k * 2 * math.pi / cnt + layer * .24 + r.uniform(-.07, .07)
            L = size * lf * r.uniform(.92, 1.05) - rd
            add_leaf(LV, LF, LM, col, (math.cos(a) * rd, math.sin(a) * rd, zoff), a, math.radians(pitch0 + r.uniform(-4, 6)),
                     L, size * .15, "oblong", r.uniform(.3, .6), .3, 7, 2, roll=.24, twist=r.uniform(-.15, .15))
    lathe_into(LV, LF, LM, 5, [(0, -.05), (size * .13, -.02), (size * .165, .04), (size * .15, size * .06),
                               (size * .1, size * .1), (size * .05, size * .118), (0, size * .122)], (0, 0, 0), 20)
    _emit(V, F, FM, LV, LF, LM, head, axis)


def bouquet_in_vase(p):
    """2026-11-17 repair r3 (reviewer: washed-out petals, near-invisible vase in three.js but a dark
    olive bottle in EEVEE, faceted blob heads, sparse 45 cm bouquet with long bare stems).
    Heads placed on a dome (golden-angle spiral on a spherical cap from the mouth, inner heads
    highest); a collar of solid leaves arching over the rim and solid leaves on the stems hide
    bare stems; deeper petal colour variants. Defaults: 36 cm overall, 15 stems.
    2026-11-17 repair r5 (faceted low-poly roses, flat star daisies, sparse stiff bouquet, vase an
    opaque green body): bowl-curved solid rose petals and layered round-tipped daisies (see _rose
    / _daisy); heads follow their arching stems instead of all pointing straight up; eight sprigs
    of silver-green foliage fill the gaps between the heads; alpha-blended clear glass and water
    (tableware.clear_glass), so the water line and the crossing stems are seen through the vase."""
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
        use_material(vob, clear_glass("glass_vase_clear"))
        wz = Hv * .55
        pts = [(rr - wall - .05, zz) for rr, zz in outer if floor_t + .45 < zz < wz]
        wp = [(0, floor_t + .03), (max(.2, pts[0][0] - .4), floor_t + .03)] + pts + [(pts[-1][0], wz), (0, wz)]
        use_material(lathe(o, "vase_water", wp, "water_clear", 64), clear_water())
    pal = PALETTES[p["palette"]]
    n = int(p["stems"]); above = p["height"] - Hv
    th_max = math.radians(p["spread"] + 12)
    V, F, FM = [], [], []          # mats 0 leaf_green, 1 leaf_dark, 2..4 petals, 5 centre, 6 sprig foliage
    SV, SF, SM = [], [], []
    lance = SHAPES["lanceolate"]; ovate = SHAPES["ovate"]
    up = Vector((0, 0, 1))
    for i in range(n):
        f = (i + .5) / n
        th = th_max * math.sqrt(f)
        az = i * GOLDEN + r.uniform(-.15, .15)
        dv = Vector((math.sin(th) * math.cos(az), math.sin(th) * math.sin(az), math.cos(th)))
        size = p["head_size"] * r.uniform(.85, 1.1)
        Lh = max(4.0, (above - size * .45) * (1 - .16 * f) * r.uniform(.93, 1.0))
        mouth = Vector((math.cos(az) * mouth_r * .55 * math.sqrt(f), math.sin(az) * mouth_r * .55 * math.sqrt(f), Hv))
        foot = Vector((math.cos(az + 2.6) * mouth_r * .35, math.sin(az + 2.6) * mouth_r * .35, floor_t + .4))
        pts = [foot] + curve_pts(mouth, dv, Lh, math.radians(4 + 20 * f), 8)
        add_sweep(SV, SF, SM, 0, pts, [.21] * len(pts), 8)
        head = pts[-1]
        axis = ((pts[-1] - pts[-2]).normalized() * .8 + up * .2).normalized()
        if r.random() < .7:          # a solid leaf on the upper stem
            k = r.choice((3, 4, 5))
            yaw = az + r.uniform(-1.4, 1.4)
            m = r.randrange(2)
            thick_blade(V, F, FM, pts[k], yaw, math.radians(r.uniform(20, 40)), r.uniform(6, 8), r.uniform(1.7, 2.2), lance,
                        .7, .4, 12, 3, (.06, .025), 0.0, r.uniform(-.3, .3), mat=m, edge_mat=m, min_half=.02)
        col = 2 + (i % 3 if p["palette"] != "white" else (0 if i % 4 else 2))
        if i % 3 != 2:
            _rose(V, F, FM, r, head, size, col, axis)
        else:
            _daisy(V, F, FM, r, head, size, col, axis)
    for k in range(8):               # foliage sprigs between the heads (fill, and a looser outline)
        az = (k + .5) * GOLDEN * 1.31 + r.uniform(-.2, .2)
        th = math.radians(r.uniform(14, p["spread"] + 18))
        dv = Vector((math.sin(th) * math.cos(az), math.sin(th) * math.sin(az), math.cos(th)))
        mouth = Vector((math.cos(az) * mouth_r * .6, math.sin(az) * mouth_r * .6, Hv))
        foot = Vector((math.cos(az + 2.2) * mouth_r * .3, math.sin(az + 2.2) * mouth_r * .3, floor_t + .4))
        pts = [foot] + curve_pts(mouth, dv, above * r.uniform(.6, .82), math.radians(r.uniform(12, 30)), 8)
        nP = len(pts)
        add_sweep(SV, SF, SM, 0, pts, [.16, .16] + [.16 - .08 * j / (nP - 3) for j in range(nP - 2)], 6)
        side = 1
        for j in range(3, nP):
            t = (pts[j] - pts[j - 1]).normalized()
            yaw = math.atan2(t.y, t.x) + (side * r.uniform(.7, 1.2) if j < nP - 1 else 0.0); side = -side
            L = r.uniform(4.2, 5.6) * (1.1 - .35 * j / nP)
            thick_blade(V, F, FM, pts[j], yaw, math.asin(max(-1, min(1, t.z))) * .6 + math.radians(r.uniform(-5, 20)), L,
                        L * r.uniform(.42, .5), ovate, r.uniform(.3, .7), .35, 8, 2, (.05, .02), 0.0, r.uniform(-.3, .3),
                        mat=6, edge_mat=6, min_half=.03)
    for k in range(9):               # collar of leaves arching out over the rim
        az = k * 2 * math.pi / 9 + r.uniform(-.2, .2)
        b = Vector((math.cos(az) * mouth_r * .55, math.sin(az) * mouth_r * .55, Hv - .3))
        m = k % 2
        thick_blade(V, F, FM, b, az, math.radians(r.uniform(32, 46)), r.uniform(7, 9.5), r.uniform(2.0, 2.6), lance,
                    r.uniform(.9, 1.2), .45, 14, 3, (.07, .025), 0.0, r.uniform(-.3, .3), mat=m, edge_mat=m, min_half=.02,
                    wave=.03, waves=2.0, wave_phase=az)
    fo = mesh_object(o, "flowers", V, F, ["leaf_green", "leaf_dark"] + [PETALS[x][0] for x in pal] + ["fabric_ochre", "leaf_sage"], FM)
    for slot, key in enumerate(pal):
        fo.data.materials[2 + slot] = material_variant(PETALS[key][0], key, ramp=PETALS[key][1])
    fo.data.materials[6] = material_variant("leaf_sage", "leaf_eucalyptus", ramp=("#7A8F8B", "#A0B4AF"))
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
        {"bbox_cm": {"min": [-13.894, -14.751, 0.0], "max": [14.918, 16.219, 35.316], "size": [28.813, 30.969, 35.316]}, "mount": "surface", "clearance_cm": {"top": 10},
         "support_surfaces": [], "role": "decor",
         "description": "PLACEHOLDER domed bouquet in a vase (cupped garden roses and daisies, a collar of leaves, thick tinted glass vase with water). To be replaced later by the Bloomroom catalogue.",
         "decor": {"category": "flowers", "footprint_cm": [12, 12], "footprint_area_cm2": 113.1, "footprint_shape": "round", "groups": 1,
                   "host_surface": "surface", "canopy_cm": [28.81, 30.97]}},
        [{"relation": "on_top", "description": "Centrepiece of a dining table (low enough to see across: overall height <= 45 cm or >= 75 cm), or on a sideboard / coffee / side table support_surface, vase >= 6 cm from the edge; one bouquet = one decor group. PLACEHOLDER: later replaced by a Bloomroom catalogue arrangement (以后接 Bloomroom 目录)",
          "room_functions": ["dining", "living", "bedroom", "multi_use"]}],
        catalog_label_params=["vase", "height", "palette"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_cut_bundle(params):
    return _group05_create(468, params)
