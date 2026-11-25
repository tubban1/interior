"""Plants: floor_pot (large floor plant), tabletop (small potted plant), hanging (trailing plant in a
cord-hung pot).

Foliage is procedural: every leaf is a blade with its own outline (fiddle-leaf obovate, strelitzia
paddle, sansevieria sword, peperomia ovate, pothos heart), a folded midrib and a progressive droop;
length, width, pitch, droop and plan angle vary per leaf (random.Random(seed), golden-angle
phyllotaxis + jitter), and leaves alternate between two greens. All leaves of a plant are ONE mesh
child ("leaves", two materials); stems / trunks / vines are one swept mesh ("stems").
Pots are turned sections with a real wall thickness (terracotta with a rolled rim, straight
glazed ceramic cylinder, or a low ceramic bowl) filled with a slightly domed soil disc.

Conventions: centred on x=y=0. floor_pot / tabletop stand on z=0 (mount floor / surface).
hanging: origin = ceiling hook point, everything hangs to -Z (mount ceiling).
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.lamp import lathe, _round
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import (rng, mesh_object, add_leaf, add_sweep, curve_pts,
                                                   vessel_profile, decor_meta, GOLDEN, SHAPES)

POTS = ["terracotta_rim", "ceramic_cylinder", "ceramic_bowl"]
GLAZES = ["ceramic", "ceramic_sage", "ceramic_charcoal", "terracotta"]


def pot(o, style, d, h, glaze, z0=0.0):
    """Pot standing at z0; returns (soil_z, inner radius at the soil, rim radius, rim z)."""
    R = d / 2
    if style == "terracotta_rim":
        rim_h = min(h * .2, 5.0)
        outer = [(R * .74, 0), (R * .80, h * .3), (R * .88, h - rim_h - .6), (R * .90, h - rim_h), (R, h - rim_h + .5), (R, h - .4), (R - .15, h)]
        wall, mat = max(.7, d * .025), "terracotta"
    elif style == "ceramic_bowl":
        outer = [(R * .55, 0), (R * .80, h * .25), (R * .96, h * .6), (R, h)]
        wall, mat = max(.6, d * .03), glaze
    else:
        outer = [(R * .94, 0), (R * .97, h * .1), (R, h * .5), (R, h)]
        wall, mat = max(.6, d * .025), glaze
    prof = vessel_profile(_round(outer, .6), wall, max(1.0, h * .07), .3, min(1.2, R * .15))
    ob = lathe(o, "pot", [(r, z + z0) for r, z in prof], mat, 64)
    soil_z = z0 + h - max(1.5, h * .09)
    # inner radius at the soil line
    r_in = None
    for (r1, z1), (r2, z2) in zip(outer, outer[1:]):
        if z1 <= soil_z - z0 <= z2:
            r_in = r1 + (r2 - r1) * ((soil_z - z0 - z1) / max(1e-6, z2 - z1)) - wall - .05
    r_in = r_in or outer[-1][0] - wall - .05
    soil = [(0, soil_z - 1.2), (r_in, soil_z - 1.2), (r_in, soil_z), (r_in * .7, soil_z + .35), (r_in * .3, soil_z + .55), (0, soil_z + .6)]
    lathe(o, "soil", soil, "soil", 48)
    return soil_z, r_in, outer[-1][0], z0 + h


def _foliage(o, V, F, FM, SV, SF, SM):
    if V:
        mesh_object(o, "leaves", V, F, ["leaf_green", "leaf_dark"], FM)
    if SV:
        mesh_object(o, "stems", SV, SF, ["stem_green", "walnut", "linen"], SM)


def _fiddle(r, base, top, spread, V, F, FM, SV, SF, SM, leaf_scale):
    """Two slightly S-curved trunks with large obovate leaves on the upper 60 %."""
    trunks = [(0.0, 1.0), (2.6, .80), (-2.2, .64)]
    for ti, (lean, frac) in enumerate(trunks):
        yaw0 = r.uniform(0, 2 * math.pi)
        hgt = (top - base.z) * frac
        pts = []
        for k in range(9):
            u = k / 8
            sway = math.sin(u * math.pi * 1.2) * 2.0 + lean * u * 2.5
            pts.append(base + Vector((math.cos(yaw0) * sway + (ti % 2) * 2.0 - (ti // 2) * 1.6, math.sin(yaw0) * sway + (ti // 2) * 1.4, u * hgt)))
        add_sweep(SV, SF, SM, 1, pts, [1.5 - .9 * k / 8 for k in range(9)], 7)
        n = int(round(17 * frac + 5))
        for i in range(n):
            u = .30 + .68 * (i + r.uniform(0, .6)) / n
            seg = min(7, int(u * 8)); t = u * 8 - seg
            p = pts[seg].lerp(pts[seg + 1], t)
            yaw = i * GOLDEN + yaw0 + r.uniform(-.35, .35)
            L = r.uniform(22, 32) * leaf_scale * (1.15 - .35 * u)
            pitch = math.radians(r.uniform(5, 40) + 20 * u)
            pet = p + Vector((math.cos(yaw), math.sin(yaw), .5)) * (3.0 + 4.0 * spread * (1 - u))
            add_sweep(SV, SF, SM, 0, [p, pet], [.32, .26], 5)
            # 2026-11-11 P1: leaves were flat repeated plates. Real fiddle-leaf blades are leathery
            # with a sunken midrib, rippled margins and uneven droop/twist.
            add_leaf(V, F, FM, r.randrange(2), pet, yaw, pitch, L, L * r.uniform(.55, .68) * spread, "obovate",
                     r.uniform(.2, .85), r.uniform(.22, .42), 12, 4, r.uniform(-.25, .25),
                     twist=r.uniform(-.35, .35), wave=r.uniform(.05, .11), waves=r.uniform(1.6, 2.6),
                     wave_phase=r.uniform(0, 6.28))


def _strelitzia(r, base, top, spread, V, F, FM, SV, SF, SM, leaf_scale, n):
    for i in range(n):
        yaw = i * GOLDEN + r.uniform(-.3, .3)
        lean = math.radians(r.uniform(6, 26) * spread)
        hgt = (top - base.z) * r.uniform(.42, .64)
        d = Vector((math.sin(lean) * math.cos(yaw), math.sin(lean) * math.sin(yaw), math.cos(lean)))
        start = base + Vector((math.cos(yaw), math.sin(yaw), 0)) * r.uniform(.5, 3.0)
        pts = curve_pts(start, d, hgt / math.cos(lean), -math.radians(4), 6)
        add_sweep(SV, SF, SM, 0, pts, [.9 - .45 * k / 6 for k in range(7)], 7)
        tip = pts[-1]; dd = (pts[-1] - pts[-2]).normalized()
        L = min(r.uniform(34, 52) * leaf_scale, (top - tip.z) * 1.15 + 10)
        pitch = math.asin(max(-1, min(1, dd.z))) - math.radians(r.uniform(4, 18))
        add_leaf(V, F, FM, r.randrange(2), tip, yaw, pitch, L, L * r.uniform(.30, .38), "oblong",
                 r.uniform(.5, 1.0), r.uniform(.25, .45), 14, 4, r.uniform(-.3, .3),
                 twist=r.uniform(-.3, .3), wave=r.uniform(.04, .09), waves=r.uniform(3, 5), wave_phase=r.uniform(0, 6.28))


def _snake(r, base, top, spread, V, F, FM, n, rad):
    for i in range(n):
        yaw = i * GOLDEN + r.uniform(-.4, .4)
        off = r.uniform(.2, .75) * rad
        b = base + Vector((math.cos(yaw), math.sin(yaw), -.3)) * 1.0 + Vector((math.cos(yaw) * off, math.sin(yaw) * off, 0))
        L = (top - base.z) * r.uniform(.6, 1.0)
        pitch = math.radians(90 - r.uniform(3, 14) * spread)
        # 2026-11-11 P1: blades read as hard strips; Sansevieria leaves twist along their length,
        # are channelled (V section) and show slight marginal undulation.
        add_leaf(V, F, FM, r.randrange(2), b, yaw, pitch, L, L * r.uniform(.14, .19), "sword",
                 r.uniform(.05, .3), r.uniform(.45, .65), 14, 3, r.uniform(-.6, .6),
                 twist=r.uniform(.35, .9) * (1 if r.random() < .5 else -1), wave=r.uniform(.03, .07),
                 waves=r.uniform(2, 3.5), wave_phase=r.uniform(0, 6.28))


# ------------------------------------------------------------------ thick blades (round 3)
def thick_blade(V, F, FM, base, yaw, pitch, length, width, width_fn, droop=0.0, fold=.3, nu=20, nv=4,
                thick=(.2, .06), roll=0.0, twist=0.0, face_mat=None, edge_mat=0, mat=0, shift=None,
                margin_cm=0.0, min_half=.02, fold_fn=None, wave=0.0, waves=2.0, wave_phase=0.0):
    """Closed, solid leaf / petal blade (cm) with real thickness, appended to V/F/FM.

    2026-11-17 repair round 3 (opt-in; _decor.add_leaf and the published plants are unchanged):
    reviewers saw add_leaf's 0.4 mm double sheet as paper. Same centreline model as add_leaf
    (pitch at the base, progressive droop, V fold, roll + twist, marginal wave), but the two
    surfaces are thick[0] apart on the midrib and thick[1] at the margin (tapering to the tip),
    and a rim strip closes the outline, so the blade is a watertight solid whose margin catches
    light. Front and back never share a vertex (no averaged / opposed corner normals).
    width_fn(u) -> 0..1 outline; fold_fn(u) overrides fold along the blade.
    shift(v) -> cm: per-column offset of every row along the blade (zig-zag rows, used for
    snake-plant cross-bands whose borders then follow smooth row lines instead of face steps).
    margin_cm: a dedicated narrow outer column each side (even margin colour band).
    face_mat(q, k, ncol) -> material index of front / back face (row q, column k); edge_mat for
    the rim strip. Returns the front-surface midline points (Vector list)."""
    cy, sy = math.cos(yaw), math.sin(yaw)
    side = Vector((-sy, cy, 0))
    NS = max(4 * nu, 120)
    cl = [Vector((0.0, 0.0))]
    for i in range(1, NS + 1):
        ang = pitch - droop * (i / NS) ** 1.4
        cl.append(cl[-1] + Vector((math.cos(ang), math.sin(ang))) * (length / NS))

    def centre(u):
        x = max(0.0, min(1.0, u)) * NS
        i = min(NS - 1, int(x)); t = x - i
        return cl[i].lerp(cl[i + 1], t)

    def cols(half):
        if margin_cm > 0:
            m = min(.35, margin_cm / max(half, 1e-6))
            inner = [-(1 - m) + 2 * (1 - m) * k / (2 * nv) for k in range(2 * nv + 1)]
            return [-1.0] + inner + [1.0]
        return [-1 + k / nv for k in range(2 * nv + 1)]

    front, back, mids = [], [], []
    for q in range(nu + 1):
        u0 = q / nu
        half0 = max(min_half, width_fn(u0) * width / 2)
        vs = cols(half0)
        env = min(1.0, 2.2 * math.sin(math.pi * u0))
        fr, bk = [], []
        for v in vs:
            u = u0 + (shift(v) / length * env if shift else 0.0)
            ang = pitch - droop * max(0.0, u) ** 1.4
            n2 = Vector((-math.sin(ang), math.cos(ang)))
            nr = Vector((cy * n2.x, sy * n2.x, n2.y))
            half = max(min_half, width_fn(max(0.0, min(1.0, u))) * width / 2)
            rl = roll + twist * u
            fd = fold_fn(u) if fold_fn else fold
            c = centre(u)
            off_side = v * half * math.cos(rl)
            lift = fd * abs(v) * half + v * half * math.sin(rl)
            if wave:
                ph = wave_phase + (1.7 if v > 0 else 0.0)
                lift += wave * half * abs(v) ** 1.5 * math.sin(2 * math.pi * waves * u + ph) * math.sin(math.pi * u)
            along, up = c.x + n2.x * lift, c.y + n2.y * lift
            p = Vector(base) + Vector((cy * along, sy * along, up)) + side * off_side
            th = max(.012, (thick[0] + (thick[1] - thick[0]) * v * v) * (1 - .6 * u))
            a_, b_ = p + nr * (th / 2), p - nr * (th / 2)
            fr.append(len(V)); V.append((a_.x, a_.y, a_.z))
            bk.append(len(V)); V.append((b_.x, b_.y, b_.z))
            if abs(v) < 1e-9:
                mids.append(a_)
        front.append(fr); back.append(bk)
    ncol = len(front[0])

    def fm(q, k):
        return face_mat(q, k, ncol) if face_mat else mat
    for q in range(nu):
        a, b = front[q], front[q + 1]
        A, B = back[q], back[q + 1]
        for k in range(ncol - 1):
            F.append((a[k], b[k], b[k + 1], a[k + 1])); FM.append(fm(q, k))
            F.append((A[k + 1], B[k + 1], B[k], A[k])); FM.append(fm(q, k))
        F.append((A[0], B[0], b[0], a[0])); FM.append(edge_mat)                     # rim, -side
        K = ncol - 1
        F.append((a[K], b[K], B[K], A[K])); FM.append(edge_mat)                     # rim, +side
    for k in range(ncol - 1):
        F.append((front[0][k], front[0][k + 1], back[0][k + 1], back[0][k])); FM.append(edge_mat)   # base cap
        F.append((back[nu][k], back[nu][k + 1], front[nu][k + 1], front[nu][k])); FM.append(edge_mat)  # tip cap
    return mids


def _snake_w(u):
    """Sansevieria outline: narrow channelled base, widest ~35 % up, long acuminate tip."""
    return (.3 + .7 * math.sin(math.pi / 2 * min(1.0, u / .4))) * max(0.0, 1 - u) ** .5 / .78


def _snake_band_material():
    """tabletop snake plant only (2026-11-17 repair r7; review: the geometric chevron rows were a
    uniform cartoon wave). The cross-banding is now a texture: the leaf_dark graph with its noise
    stretched ~6x across the blade, so it bakes to irregular, slightly wavy, soft-edged pale
    sage bands on a dark green ground (about one band per 1-2 cm, never repeating row for row).
    The blades author 'authored_m' UVs (u across, v along the blade, metres) so the bands always
    run across each leaf. Cached by name; pbr leaf_dark itself is untouched."""
    import bpy
    from interior_engine.materials.pbr import create, rgba
    name = "Interior/leaf_snake_banded"
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = create("leaf_dark").copy()
    m.name = name
    nt = m.node_tree
    nodes = list(nt.nodes)
    tex = next((n for n in nodes if n.type == "TEX_NOISE"), None)
    if tex is not None and tex.inputs["Vector"].links:
        src = tex.inputs["Vector"].links[0].from_socket
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (.16, 1.0, 1.0)      # bake plane: x across, y along
        nt.links.new(src, mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        tex.inputs["Scale"].default_value = 95.0
        tex.inputs["Detail"].default_value = 4.0
        tex.inputs["Roughness"].default_value = .6
        tex.inputs["Distortion"].default_value = .7
    ramp = next((n for n in nodes if n.type == "VALTORGB"), None)
    if ramp is not None:
        e = ramp.color_ramp.elements
        e[0].position = .45; e[0].color = rgba("#2B3B26")
        e[-1].position = .60; e[-1].color = rgba("#8E9F84")
    bump = next((n for n in nodes if n.type == "BUMP"), None)
    if bump is not None:
        bump.inputs["Strength"].default_value = .1
    p = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value = .42
    m.roughness = .42
    m.diffuse_color = rgba("#4F6247")
    return m


def _snake_margin_material():
    """Soft creamy yellow-green 'Laurentii' margin (was a hard ochre book-cloth outline)."""
    from interior_engine.catalog.items.tableware import material_variant
    return material_variant("leaf_olive", "leaf_snake_margin", ramp=("#A7A560", "#C6C283"), rough=.45)


def _snake_tone(key, ramp):
    """Plain leaf tone for the snake-plant cross-bands (variant of leaf_dark, cached by name)."""
    from interior_engine.catalog.items.tableware import material_variant
    return material_variant("leaf_dark", key, ramp=ramp, rough=.42)


def _snake_bands(r, nu):
    """Cross-band tone per blade row, base -> tip (r9): 0 = dark green ground, 2 = mid, 3 = pale
    grey-green. Irregular: dark runs of 1-3 rows between pale bars 1-2 rows wide with mid-tone
    shoulders, so the banding runs straight across the blade but never repeats evenly."""
    out = [0, 0]
    while len(out) < nu + 4:
        out += [2] + [3] * (1 if r.random() < .65 else 2) + [2] + [0] * r.choice((1, 2, 2, 3))
    return out


def _snake_leaf(V, F, FM, UV, base, yaw, lean, L, W, droop, twist, uv0, nu=44, nv=5, margin_cm=.28, bands=None, wob=0.0):
    """One solid Sansevieria blade (cm, pure maths; appended to V / F / FM, UV in metres).

    Centreline: leaves `base` leaning `lean` (rad) from vertical toward plan direction `yaw`,
    bending a further `droop` to the tip. Section: a crescent - a lens 0.1 W thick on the midline
    with blunt 15 % margins, bent into a channel that opens toward the rosette centre (nearly
    rolled at the base, shallow above mid-height) and rotated by `twist` (rad) base -> tip.
    Front / back never share a vertex; rim strips and base / tip caps close the solid.
    FM: 0 = banded face, 1 = margin band and rim.
    r9 (review: paper-thin cards, marble-streak texture): with `bands` (see _snake_bands) the
    section is a fleshier crescent (0.16 W thick, deeper channel) and the faces carry the
    cross-banding themselves - FM 0 / 2 / 3 per row, the bar edges wandering one row across the
    width (phase `wob`) - so the bands always run across the blade, whatever the UVs do."""
    cy, sy = math.cos(yaw), math.sin(yaw)
    side = (-sy, cy, 0.0)
    NS = 160
    cl = [(0.0, 0.0)]
    for i in range(1, NS + 1):
        ang = math.pi / 2 - lean - droop * ((i - .5) / NS) ** 1.6
        cl.append((cl[-1][0] + math.cos(ang) * L / NS, cl[-1][1] + math.sin(ang) * L / NS))
    t0 = (.16 if bands else .1) * W
    front, back = [], []
    for q in range(nu + 1):
        u = 1 - (1 - q / nu) ** 1.5                          # rows gather toward the tip
        x = u * NS
        i = min(NS - 1, int(x)); f = x - i
        ca = cl[i][0] + (cl[i + 1][0] - cl[i][0]) * f
        cz = cl[i][1] + (cl[i + 1][1] - cl[i][1]) * f
        ang = math.pi / 2 - lean - droop * u ** 1.6
        n2 = (-math.sin(ang), math.cos(ang))                 # channel side: toward the rosette centre
        nr = (cy * n2[0], sy * n2[0], n2[1])
        rl = twist * u
        cr, sr = math.cos(rl), math.sin(rl)
        sd = tuple(side[k] * cr + nr[k] * sr for k in range(3))
        nn = tuple(-side[k] * sr + nr[k] * cr for k in range(3))
        half = max(.14, _snake_w(u) * W / 2)
        if bands:
            th = t0 * (1 - .5 * u) * min(1.0, half / (.3 * W) + .25)
            cup = .34 + .62 * max(0.0, 1 - u / .45) ** 1.5
        else:
            th = t0 * (1 - .62 * u) * min(1.0, half / (.3 * W) + .25)
            cup = .25 + .7 * max(0.0, 1 - u / .45) ** 1.5
        m = min(.3, margin_cm / half)
        cols = [-1.0] + [-(1 - m) + 2 * (1 - m) * k / (2 * nv) for k in range(2 * nv + 1)] + [1.0]
        C = (base[0] + cy * ca, base[1] + sy * ca, base[2] + cz)
        fr, bk = [], []
        for v in cols:
            lift = cup * half * v * v
            tau = th / 2 * (.15 + .85 * math.sqrt(max(0.0, 1 - v * v)))
            slope = 2 * cup * v                               # thickness is laid off square to the
            sl = math.sqrt(1 + slope * slope)                 # curved section, so the rim stays square
            for sgn, row in ((1, fr), (-1, bk)):
                ds = v * half - sgn * tau * slope / sl
                d = lift + sgn * tau / sl
                row.append(len(V))
                V.append(tuple(C[k] + sd[k] * ds + nn[k] * d for k in range(3)))
                UV.append((uv0[0] + v * half / 100, uv0[1] + u * L / 100))
        front.append(fr); back.append(bk)
    ncol = len(front[0]); K = ncol - 1
    f0 = len(F)
    for q in range(nu):
        a, b = front[q], front[q + 1]
        A, B = back[q], back[q + 1]
        for k in range(K):
            mt = 1 if k in (0, K - 1) else 0
            if bands and not mt:
                mt = bands[q + 1 + int(round(1.2 * math.sin(k * 1.3 + wob)))]
            F.append((a[k], b[k], b[k + 1], a[k + 1])); FM.append(mt)
            F.append((A[k + 1], B[k + 1], B[k], A[k])); FM.append(mt)
        F.append((A[0], B[0], b[0], a[0])); FM.append(1)
        F.append((a[K], b[K], B[K], A[K])); FM.append(1)
    for k in range(K):
        F.append((front[0][k], front[0][k + 1], back[0][k + 1], back[0][k])); FM.append(1)
        F.append((back[nu][k], back[nu][k + 1], front[nu][k + 1], front[nu][k])); FM.append(1)
    # outward winding whatever the handedness of yaw / twist (closed solid: signed volume > 0)
    vol = 0.0
    for fc in F[f0:]:
        p0 = V[fc[0]]
        for j in range(1, len(fc) - 1):
            p1, p2 = V[fc[j]], V[fc[j + 1]]
            vol += (p0[0] * (p1[1] * p2[2] - p1[2] * p2[1]) - p0[1] * (p1[0] * p2[2] - p1[2] * p2[0])
                    + p0[2] * (p1[0] * p2[1] - p1[1] * p2[0]))
    if vol < 0:
        F[f0:] = [tuple(reversed(fc)) for fc in F[f0:]]


def _snake_clumps(r, base, top, spread, rad):
    """tabletop-only Sansevieria trifasciata 'Laurentii'.
    2026-11-17 repair r9 (review: the cluster sat in one corner of the pot with half the soil
    bare, only ten blades with gaps and two stubby ones, card-thin blades, marble-streak
    pattern). Now ONE full rosette centred in the pot: thirteen fleshy crescent blades (see
    _snake_leaf) on a golden-angle spiral that fills the soil evenly out to ~55 % of the pot
    radius. The centre blade is the tallest and near vertical; outer ones get progressively
    shorter (never below ~58 % of the tallest, so nothing is a stub), lean out up to ~16 deg and
    bend / twist by different amounts. Bases stand 1 cm into the soil. Faces carry straight,
    irregular cross-bands (dark ground, mid shoulders, pale bars) and a creamy margin.
    Returns V, F, FM (0 dark / 1 margin / 2 mid / 3 pale), UV (unused, metres). Deterministic."""
    V, F, FM, UV = [], [], [], []
    bx, by, bz = base
    n = 13
    yaw0 = r.uniform(0, 2 * math.pi)
    reach = min(.55 * rad, 3.4)
    for i in range(n):
        t = i / (n - 1)
        yaw = yaw0 + i * GOLDEN + r.uniform(-.2, .2)
        off = reach * (.14 + .86 * math.sqrt(t))
        b = (bx + math.cos(yaw) * off, by + math.sin(yaw) * off, bz - 1.0)
        L = (top - b[2]) * (1.0 - .42 * t ** 1.1) * (1.0 if i == 0 else r.uniform(.94, 1.0))
        lean = math.radians((2.0 + 14.0 * t * r.uniform(.75, 1.0)) * spread)
        droop = r.uniform(.02, .06) + .12 * t * r.uniform(.5, 1.0)
        W = max(3.0, min(5.2, L * r.uniform(.16, .19)))
        tw = r.uniform(.2, .7) * (1 if r.random() < .5 else -1)
        nu = 56
        _snake_leaf(V, F, FM, UV, b, yaw, lean, L, W, droop, tw, (0.0, 0.0), nu=nu, margin_cm=.3,
                    bands=_snake_bands(r, nu), wob=r.uniform(0, 6.28))
    return V, F, FM, UV


def _rosette(r, base, top, spread, V, F, FM, SV, SF, SM, n, leaf_scale):
    for i in range(n):
        yaw = i * GOLDEN + r.uniform(-.3, .3)
        inner = i < n * .4
        el = math.radians(r.uniform(55, 75) if inner else r.uniform(28, 50))
        plen = (top - base.z) * (r.uniform(.40, .55) if inner else r.uniform(.25, .4))
        d = Vector((math.cos(el) * math.cos(yaw), math.cos(el) * math.sin(yaw), math.sin(el)))
        pts = curve_pts(base, d, plen, math.radians(25), 5)
        add_sweep(SV, SF, SM, 0, pts, [.22] * 6, 5)
        dd = (pts[-1] - pts[-2]).normalized()
        L = r.uniform(7, 10.5) * leaf_scale * (0.85 if inner else 1.0)
        add_leaf(V, F, FM, r.randrange(2), pts[-1], yaw, math.asin(dd.z) - math.radians(r.uniform(15, 35)), L,
                 L * r.uniform(.6, .72) * spread, "ovate", r.uniform(.2, .5), r.uniform(.2, .4), 8, 3,
                 twist=r.uniform(-.2, .2), wave=r.uniform(.03, .07), waves=2.0, wave_phase=r.uniform(0, 6.28))


def _vines(r, centre, rim_r, rim_z, trail, n, V, F, FM, SV, SF, SM, leaf_scale):
    """Pothos-like strands: rise from the soil, roll over the rim and hang down with a sway."""
    for i in range(n):
        yaw = i * 2 * math.pi / n + r.uniform(-.3, .3)
        c, s = math.cos(yaw), math.sin(yaw)
        length = trail * r.uniform(.55, 1.0)
        pts = [centre + Vector((c * rim_r * .4, s * rim_r * .4, -1.0)),
               centre + Vector((c * rim_r * .85, s * rim_r * .85, rim_z - centre.z + 2.0)),
               centre + Vector((c * (rim_r + 1.8), s * (rim_r + 1.8), rim_z - centre.z + .6))]
        k = 0; zt = pts[-1].z
        while zt > pts[2].z - length:
            k += 1; zt -= 4.0
            sw = math.sin(k * .7 + i) * 1.4
            pts.append(Vector((pts[2].x + c * (1.2 + .25 * k) - s * sw, pts[2].y + s * (1.2 + .25 * k) + c * sw, zt)))
        add_sweep(SV, SF, SM, 0, pts, [.2] * len(pts), 5)
        side = 1
        for j in range(2, len(pts) - 1):
            p = pts[j]; tdir = (pts[j + 1] - pts[j]).normalized()
            out = Vector((c, s, 0))
            lyaw = math.atan2(out.y, out.x) + side * r.uniform(.5, 1.1); side = -side
            L = r.uniform(4.5, 7.0) * leaf_scale * (1 - .3 * j / len(pts))
            add_leaf(V, F, FM, r.randrange(2), p, lyaw, math.radians(r.uniform(-25, 25)), L, L * r.uniform(.62, .75),
                     "heart", r.uniform(.4, .9), .2, 7, 2)
    for i in range(int(n * 1.3)):   # crown over the soil
        yaw = i * GOLDEN
        b = centre + Vector((math.cos(yaw), math.sin(yaw), 0)) * r.uniform(0, rim_r * .5)
        L = r.uniform(5, 7.5) * leaf_scale
        add_leaf(V, F, FM, r.randrange(2), b, yaw, math.radians(r.uniform(35, 65)), L, L * .7, "heart", .7, .2, 7, 2)


def floor_pot(p):
    o = root("plant_floor_pot")
    r = rng(p["seed"], 31)
    soil_z, r_in, rim_r, rim_z = pot(o, p["pot_style"], p["pot_diameter"], p["pot_height"], p["pot_glaze"])
    V, F, FM, SV, SF, SM = [], [], [], [], [], []
    base = Vector((0, 0, soil_z))
    if p["species"] == "fiddle_leaf":
        _fiddle(r, base, p["height"] - 8, p["spread"], V, F, FM, SV, SF, SM, p["leaf_scale"])
    else:
        _strelitzia(r, base, p["height"], p["spread"], V, F, FM, SV, SF, SM, p["leaf_scale"], 9)
    _foliage(o, V, F, FM, SV, SF, SM)
    set_dynamic(o, decor=decor_meta(o, "plant", "round", "floor", base_part="pot"))
    return o


def tabletop(p):
    o = root("plant_tabletop")
    r = rng(p["seed"], 47)
    soil_z, r_in, rim_r, rim_z = pot(o, p["pot_style"], p["pot_diameter"], p["pot_height"], p["pot_glaze"])
    V, F, FM, SV, SF, SM = [], [], [], [], [], []
    base = Vector((0, 0, soil_z))
    sp = p["species"]
    if sp == "snake":
        V, F, FM, UV = _snake_clumps(r, (0.0, 0.0, soil_z), p["height"], p["spread"], r_in)
        # 2026-11-18 repair r12 (review: the per-face cross-banding read as a coarse pixelated
        # chevron / checker, repeating identically leaf to leaf): no banding at all. Each blade
        # is one smooth deep-green leaf (fine stock leaf grain only) with the creamy
        # 'Laurentii' margin - a plain, clean catalogue snake plant. Geometry is unchanged.
        FM = [1 if m == 1 else 0 for m in FM]
        ob = mesh_object(o, "leaves", V, F, ["leaf_dark", "leaf_olive"], FM)
        ob.data.materials[0] = _snake_tone("leaf_snake_plain", ("#2C4426", "#3E5834"))
        ob.data.materials[1] = _snake_margin_material()
        set_dynamic(o, decor=decor_meta(o, "plant", "round", "surface", base_part="pot"))
        return o
    elif sp == "rosette":
        _rosette(r, base, p["height"], p["spread"], V, F, FM, SV, SF, SM, 15, p["leaf_scale"])
    else:  # trailing pothos on a shelf edge
        _vines(r, base, rim_r, rim_z, max(8.0, p["height"] - p["pot_height"]), 5, V, F, FM, SV, SF, SM, p["leaf_scale"])
    _foliage(o, V, F, FM, SV, SF, SM)
    set_dynamic(o, decor=decor_meta(o, "plant", "round", "surface", base_part="pot"))
    return o


def hanging(p):
    o = root("plant_hanging")
    r = rng(p["seed"], 59)
    d, h = p["pot_diameter"], p["pot_height"]
    z0 = -p["drop"] - h
    soil_z, r_in, rim_r, rim_z = pot(o, p["pot_style"], d, h, p["pot_glaze"], z0)
    V, F, FM, SV, SF, SM = [], [], [], [], [], []
    # ceiling hook ring + three cords from a top knot down to the rim, then cradling the pot to a bottom knot
    lathe(o, "ceiling_hook", _round([(0, -.6), (1.6, -.6), (1.6, 0), (0, 0)], .2), "brass", 32)
    knot_top = Vector((0, 0, -4.0))
    add_sweep(SV, SF, SM, 2, [Vector((0, 0, -.6)), knot_top], [.35, .35], 6)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        c, s = math.cos(a), math.sin(a)
        rr = rim_r + .45
        pts = [knot_top]
        for z, rad in ((rim_z + .4, rr), (z0 + h * .6, rim_r * .95 + .45), (z0 + h * .25, rim_r * .80 + .45), (z0 - .3, rim_r * .45)):
            pts.append(Vector((c * rad, s * rad, z)))
        pts.append(Vector((0, 0, z0 - 2.0)))
        add_sweep(SV, SF, SM, 2, pts, [.3] * len(pts), 6)
    add_sweep(SV, SF, SM, 2, [Vector((0, 0, z0 - 2.0)), Vector((0, 0, z0 - 2.8))], [.9, .7], 8)   # bottom knot
    add_sweep(SV, SF, SM, 2, [Vector((0, 0, -3.2)), knot_top + Vector((0, 0, -.8))], [.8, .7], 8)  # top knot
    _vines(r, Vector((0, 0, soil_z)), rim_r, rim_z, p["trail"], p["strands"], V, F, FM, SV, SF, SM, p["leaf_scale"])
    _foliage(o, V, F, FM, SV, SF, SM)
    set_dynamic(o, decor=decor_meta(o, "plant", "round", "ceiling", base_part="pot"))
    return o


def install(register):
    seed = lambda d: {"type": "integer", "default": d, "minimum": 0, "maximum": 9999, "unit": "unitless",
                      "description": "Variation seed: leaf sizes, angles, droop, colour mix and stem sway (deterministic)"}
    unitless = lambda d: (d.__setitem__("unit", "unitless") or d)

    def meta(w, h, mount, host, desc, clear):
        z0, z1 = (0, h) if mount != "ceiling" else (-h, 0)
        return {"bbox_cm": {"min": [-w / 2, -w / 2, z0], "max": [w / 2, w / 2, z1], "size": [w, w, h]},
                "mount": mount, "clearance_cm": clear, "support_surfaces": [], "role": "decor", "description": desc,
                "decor": {"category": "plant", "footprint_cm": [w, w], "footprint_area_cm2": round(math.pi * w * w / 4, 1),
                          "footprint_shape": "round", "groups": 1, "host_surface": host, "canopy_cm": [w, w]}}

    fp = {"species": choice("fiddle_leaf", ["fiddle_leaf", "strelitzia"], "Fiddle-leaf fig (two trunks, big obovate leaves) or bird of paradise (paddle leaves on long petioles)"),
          "height": number("height", 150, 90, 200, "Overall plant height incl. pot"),
          "pot_diameter": number("pot_diameter", 34, 24, 50, "Pot outer diameter at the rim"),
          "pot_height": number("pot_height", 32, 22, 50, "Pot height"),
          "pot_style": choice("terracotta_rim", POTS, "Terracotta with rolled rim, straight glazed cylinder, or low bowl"),
          "pot_glaze": choice("ceramic", GLAZES, "Glaze of ceramic pots (terracotta_rim is always terracotta)"),
          "spread": unitless(number("spread", 1.0, .7, 1.3, "Canopy spread multiplier (leaf width / lean)")),
          "leaf_scale": unitless(number("leaf_scale", 1.0, .75, 1.25, "Leaf length multiplier")),
          "seed": seed(3)}
    register("plant", "floor_pot", floor_pot, fp,
             meta(80, 150, "floor", "floor", "Large floor plant in a pot: fiddle-leaf fig or strelitzia, procedural varied leaves.", {"perimeter": 10}),
             [{"relation": "corner", "description": "In a free room corner or beside a sofa / window, 10-25 cm from walls; canopy must not block a window or walkway; 1-3 visible plants per medium room", "room_functions": ["living", "bedroom", "dining", "multi_use", "study"]},
              {"relation": "beside", "description": "Beside a sofa arm or sideboard end as a vertical accent; keep 10 cm from the furniture"}],
             catalog_label_params=["height", "pot_diameter", "species"])

    tp = {"species": choice("snake", ["snake", "rosette", "trailing"], "Sansevieria (upright swords), rosette (peperomia-like) or trailing pothos"),
          "height": number("height", 38, 18, 60, "Overall height incl. pot (trailing: pot height + trail length)"),
          "pot_diameter": number("pot_diameter", 13, 9, 22, "Pot outer diameter"),
          "pot_height": number("pot_height", 12, 8, 20, "Pot height"),
          "pot_style": choice("ceramic_cylinder", POTS, "Pot shape"),
          "pot_glaze": choice("ceramic", GLAZES, "Glaze"),
          "spread": unitless(number("spread", 1.0, .7, 1.3, "Spread / leaf width multiplier")),
          "leaf_scale": unitless(number("leaf_scale", 1.0, .75, 1.25, "Leaf length multiplier (rosette / trailing)")),
          "seed": seed(5)}
    tmd = meta(22, 38, "surface", "surface", "Small potted plant for a table, sideboard or shelf: default a Sansevieria 'Laurentii' rosette of solid deep-green, yellow-edged blades in a glazed cylinder pot.", {"top": 3})
    # r9: one centred rosette of thirteen thick banded blades; computed from the default geometry
    # (pot rim +/-6.5 cm; foliage x -6.978..7.937, y -8.043..7.054, tallest tip 37.978)
    tmd["bbox_cm"] = {"min": [-6.978, -8.043, 0.0], "max": [7.937, 7.054, 37.978], "size": [14.915, 15.097, 37.978]}
    tmd["decor"]["canopy_cm"] = [14.92, 15.1]
    register("plant", "tabletop", tabletop, tp,
             tmd,
             [{"relation": "on_top", "description": "On a side table, sideboard, desk or shelf support_surface; trailing species belongs on a shelf edge or high surface (vines hang over the front)", "room_functions": ["living", "bedroom", "dining", "study", "multi_use"]}],
             catalog_label_params=["height", "pot_diameter", "species"])

    hp = {"drop": number("drop", 45, 15, 120, "Cord length from the ceiling hook to the pot rim"),
          "trail": number("trail", 45, 15, 90, "Longest vine length below the rim"),
          "strands": {"type": "integer", "default": 7, "minimum": 4, "maximum": 10, "unit": "unitless", "description": "Number of trailing vines"},
          "pot_diameter": number("pot_diameter", 18, 12, 28, "Pot diameter"),
          "pot_height": number("pot_height", 15, 10, 24, "Pot height"),
          "pot_style": choice("ceramic_bowl", POTS, "Pot shape"),
          "pot_glaze": choice("ceramic", GLAZES, "Glaze"),
          "leaf_scale": unitless(number("leaf_scale", 1.0, .75, 1.25, "Leaf size multiplier")),
          "seed": seed(9)}
    register("plant", "hanging", hanging, hp,
             meta(40, 110, "ceiling", "ceiling", "Trailing pothos in a pot hung on three cords from a ceiling hook (origin = hook, hangs to -Z).", {"below": 30}),
             [{"relation": "ceiling", "description": "Hung from the ceiling near a window or in a corner, lowest leaf >= 190 cm above the floor where people walk (or over a sideboard / shelf); never over a walkway below head height", "room_functions": ["living", "bedroom", "dining", "multi_use"]}],
             catalog_label_params=["drop", "trail", "pot_style"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_tall_tree(params):
    return _group05_create(469, params)
