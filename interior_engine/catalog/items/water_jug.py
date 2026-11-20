"""Blown glass water jug: one hollow turned vessel (belly, waist, flared rim), a pouring lip pulled
out of the rim itself, a heavy solid base, a smooth applied glass handle and still water.

2026-11-18 repair r11 (review: the lip was a bent strip lying across a full round rim, the
handle a faceted three-segment polyline clipped through the wall, the glass flat grey plastic,
the base hidden, the body a straight 15 x 24 cm tube):
- the vessel is a real 3.5 mm glass shell (vessel_profile) on a 1.4 cm solid base, shaped as a
  carafe: tapered foot, round belly, waist and flared mouth;
- the spout is formed by pulling the rim outward and up on +X (vessel shell and rolled lip move
  together, as a glassblower pinches a lip), so the rim has a real pouring notch;
- the handle is swept along a smooth Catmull-Rom loop whose ends fuse inside the wall;
- glass uses the alpha-blended clear_glass path (wall film, denser rim and base films like the
  approved tumbler) and the water is a tinted clear_water body, so both read in EEVEE and three.js.
Spout +X, handle -X, standing on z=0.
2026-11-19 r15: rebuilt on the r14 tumbler glass recipe (see glass() docstring); the
vessel_profile shell, clear_glass films and the separate water surface film are no longer used.
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.lamp import lathe, _spline
from interior_engine.catalog.items._decor import mesh_object, add_sweep
def _r23_material_variant(base, key, color, rough, transmission, preview_alpha):
    """r23, water_jug only: local copy of the named-variant helper (no tableware import any more:
    that file is being changed by another agent). Copies the stock pbr material `base` under
    "Interior/<key>" with a constant base colour, roughness and transmission."""
    import bpy
    from interior_engine.materials.pbr import create, rgba
    name = "Interior/" + key
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = create(base).copy()
    m.name = name
    pr = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    pr.inputs["Base Color"].default_value = rgba(color)
    pr.inputs["Roughness"].default_value = rough
    pr.inputs["Transmission Weight"].default_value = transmission
    m.roughness = rough
    m.diffuse_color = tuple(rgba(color)[:3]) + (preview_alpha,)
    return m


def _r23_glass_mat(key, color, alpha, rough=.03, spec=1.0, transmission=.5, ior=1.5, base="glass"):
    """2026-11-20 r23, water_jug only. The recipe of the PUBLISHED, reviewer-approved shower /
    enclosed glass (zz_chatgpt_night_bath10._r15_glass_pane -> tableware._r14_glass_mat):
    stock 'glass' graph, alpha-blended single-sided film, transmission 0.5 (three.js samples the
    real backdrop through it; the QA rig only raytraces ABOVE 0.5), IOR 1.5, specular level 1.0,
    roughness 0.03, near-neutral #B9CCCB face tint at a low alpha, and a dense green #2F6A58
    'cut edge' film that is the cue for real glass thickness."""
    import bpy
    name = "Interior/" + key
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = _r23_material_variant(base, key, color, rough, transmission, alpha)
    pr = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    pr.inputs["Alpha"].default_value = alpha
    pr.inputs["IOR"].default_value = ior
    pr.inputs["Specular IOR Level"].default_value = spec
    m.surface_render_method = "BLENDED"
    m.use_raytrace_refraction = False
    m.use_backface_culling = True
    return m


def use_material(ob, mat):
    """Replace every material slot of ob with mat (local copy)."""
    for i in range(len(ob.data.materials)):
        ob.data.materials[i] = mat
    return ob


def _film_segments(ob, prof, seg, mat, pred):
    """Local copy: give the lathe faces of profile segments k with pred(k, a, b) true their own
    material slot (lathe() emits `seg` faces per profile segment, in order)."""
    polys = ob.data.polygons
    pairs = list(zip(prof, prof[1:]))
    if len(polys) != seg * len(pairs):
        return ob
    slot = len(ob.data.materials)
    ob.data.materials.append(mat)
    for k, (a, b) in enumerate(pairs):
        if pred(k, a, b):
            for f in range(k * seg, (k + 1) * seg):
                polys[f].material_index = slot
    return ob


def _r21_handle(r_out, zt, zb, s, wall, sides=20):
    """r21 pulled-glass handle (handle on -X), returns (verts cm, faces).

    One continuous C-shaped glass rod. BOTH ends are pressed onto the body the way a glassmaker
    attaches a pulled handle: the path runs tangentially into the wall (the top end smears ~2 cm
    up the shoulder, the bottom end ~2 cm down the belly), so there is no cut stub and no end cap
    pointing into the vessel. Near the body every section flares (a molten fillet), its radial
    half-thickness is clamped so the glass never reaches the inner wall surface (>= 1 mm left),
    and the clamped section spreads sideways into a broad pad that tapers to a rounded tip.
    Every ring point is wrapped around the jug axis (lateral offset -> angle at its own radius),
    so the pads hug the round body instead of lifting off it as flat plates."""
    R = r_out
    zm = (zt + zb) / 2
    ctrl = [(R(zt + 2.0) - .18, zt + 2.0), (R(zt + 1.1) - .04, zt + 1.1), (R(zt + .4) + .5 * s, zt + .5),
            (R(zt) + 1.6 * s, zt + .05), (R(zt) + 2.8 * s, zt - .6), (R(zt) + 3.65 * s, zt - 1.7),
            (R(zm + 2.5) + 4.0 * s, zm + 2.5), (R(zm) + 4.05 * s, zm),
            (R(zb + 3.2) + 3.4 * s, zb + 3.2), (R(zb + 1.6) + 2.1 * s, zb + 1.6),
            (R(zb + .5) + .85 * s, zb + .45), (R(zb - .3) + .15, zb - .35),
            (R(zb - 1.2) - .08, zb - 1.2), (R(zb - 2.0) - .18, zb - 2.0)]
    path = _spline(ctrl, 182)                        # (distance from axis, z)
    n = len(path)
    rg = .72 * s
    m_end = 9
    secs = []
    for i, (u, z) in enumerate(path):
        pa, pb = path[max(i - 1, 0)], path[min(i + 1, n - 1)]
        t = Vector((-(pb[0] - pa[0]), 0, pb[1] - pa[1])).normalized()
        e2x = abs(t.cross(Vector((0, 1, 0))).x)
        gap = max(0.0, u - R(z))
        fl = 1 + .5 * max(0.0, 1 - gap / 1.5) ** 2   # fillet flare where the rod meets the body
        rgi = rg * fl
        rh_n = rgi
        if e2x > 1e-3:
            lim = (u - (R(z) - wall + .17)) / e2x    # keep >= 1 mm of glass inside the joint
            rh_n = max(.12, min(rgi, lim))
        rw = rgi + (rgi - rh_n) * .35
        e = min(i, n - 1 - i)
        if e < m_end:                                # rounded, tapering pad tip
            f = (e + .35) / (m_end - .65)
            q = math.sqrt(max(0.0, 1 - (1 - min(1.0, f)) ** 2))
            rw *= .3 + .7 * q
            rh_n *= .3 + .7 * q
        secs.append((Vector((-u, 0, z)), t, rw, rh_n))
    V, F, rings = [], [], []
    e1 = Vector((0, 1, 0))                           # planar path in XZ: twist-free frame
    for c, t, rw, rh in secs:
        e2 = t.cross(e1)
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            pnt = c + e2 * (math.sin(ang) * rh)
            lat = math.cos(ang) * rw
            up = -pnt.x                              # radius of this point (x < 0 side)
            phi = lat / max(up, 1.0)
            ring.append(len(V)); V.append((-up * math.cos(phi), up * math.sin(phi), pnt.z))
        rings.append(ring)
    for ra, rb in zip(rings, rings[1:]):
        for k in range(sides):
            F.append((ra[k], ra[(k + 1) % sides], rb[(k + 1) % sides], rb[k]))
    for ring, (cc, *_), flip in ((rings[0], secs[0], True), (rings[-1], secs[-1], False)):
        c = len(V); V.append((cc.x, cc.y, cc.z))
        for k in range(sides):
            f = (ring[k], ring[(k + 1) % sides], c)
            F.append(tuple(reversed(f)) if flip else f)
    return V, F


def _r22_handle(r_out, zt, zb, s, wall, sides=24, depth=.22, flare=.42, flen=2.2, rgf=.6, low_diag=False):
    """r22 pulled-glass handle (handle on -X), returns (verts cm, faces).

    Review r21: the upper joint was a lumpy blob with a notch and the lower terminal a flattened
    paddle pressed onto the belly. Now one round-section glass rod on a smooth Catmull-Rom C path
    in the XZ plane that meets the body square-on at BOTH ends: the last ~1 cm of path runs along
    the local surface normal of the vessel, the rod flares there into a concave, trumpet-shaped
    fillet like hot glass fused to the wall, and it ends as a flat
    cap at mid-wall depth (0.22 cm into a 0.5 cm wall; v2: the flare runs over 2.2 cm, x1.42, so it never reaches the inside). No
    clamping, wrapping or lateral spreading, so both joints are clean round blended pads."""
    def nrm(z):
        dr = (r_out(z + .05) - r_out(z - .05)) / .1
        L = math.hypot(1.0, dr)
        return 1.0 / L, -dr / L                      # outward normal (du, dz)

    def along(z, k):
        nu, nz = nrm(z)
        return (r_out(z) + nu * k, z + nz * k)

    Rt, Rb = r_out(zt), r_out(zb)
    zm = (zt + zb) / 2
    xo = max(Rt, Rb, r_out(zm)) + 3.9 * s           # outer grip line
    ctrl = [along(zt, -depth), along(zt, .35), along(zt, 1.1),
            (Rt + 2.2 * s, zt - .15), (xo - .55 * s, zt - 1.6), (xo, zt - 4.0),
            (xo + .05 * s, zm)]
    if low_diag:
        # r23: the lower end runs down-and-in on a ~40 deg diagonal onto the belly (no horizontal
        # stub that reads as a knob), then turns onto the surface normal for the last 3 mm.
        # v2: evenly spaced control points (the v1 tight turn onto the normal folded the rings,
        # 52 opposed faces); the rod meets the belly ~27 deg below horizontal and ends 1.8 mm
        # into the 5 mm wall, so its tilted end cap stays inside the glass.
        ctrl += [(xo - .4 * s, zb + 4.8), (Rb + 2.8 * s, zb + 2.9), (Rb + 1.6 * s, zb + 1.5),
                 (Rb + .7, zb + .45), along(zb, -.18)]
    else:
        ctrl += [(xo - .15 * s, zb + 3.6),
                 (Rb + 2.4 * s, zb + .9), along(zb, 1.1), along(zb, .35), along(zb, -depth)]
    path = _spline(ctrl, 220)
    n = len(path)
    rg = rgf * s
    secs = []
    for i, (u, z) in enumerate(path):
        pa, pb = path[max(i - 1, 0)], path[min(i + 1, n - 1)]
        t = Vector((-(pb[0] - pa[0]), 0, pb[1] - pa[1])).normalized()
        nu, nz = nrm(z)
        gap = (u - r_out(z)) * nu
        q = max(0.0, min(1.0, 1 - gap / flen))         # v2: long, gentle fillet, no nail-head
        fl = 1 + flare * q ** 2.6
        secs.append((Vector((-u, 0, z)), t, rg * 1.08 * fl, rg * .94 * fl))
    V, F, rings = [], [], []
    e1 = Vector((0, 1, 0))
    for c, t, rw, rh in secs:
        e2 = t.cross(e1)
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            pnt = c + e2 * (math.sin(ang) * rh) + e1 * (math.cos(ang) * rw)
            ring.append(len(V)); V.append((pnt.x, pnt.y, pnt.z))
        rings.append(ring)
    for ra, rb in zip(rings, rings[1:]):
        for k in range(sides):
            F.append((ra[k], ra[(k + 1) % sides], rb[(k + 1) % sides], rb[k]))
    for ring, (cc, *_), flip in ((rings[0], secs[0], True), (rings[-1], secs[-1], False)):
        c = len(V); V.append((cc.x, cc.y, cc.z))
        for k in range(sides):
            f = (ring[k], ring[(k + 1) % sides], c)
            F.append(tuple(reversed(f)) if flip else f)
    return V, F


def glass(p):
    """2026-11-19 r15 (review: handle an opaque teal solid; wall grey-green frosted plastic; ragged
    white specks at the waterline; water a flat opaque slab with no meniscus; rim / spout uneven).
    Rebuilt on the approved r14 tableware tumbler recipe:
      - one watertight turned body: 2.5 mm punt, rounded 4 mm heel, a carafe outline (tapered foot,
        round belly, waist, flared mouth) with a 4 mm wall, a fire-polished rolled rim bead and a
        3.5 mm fillet onto a 1.4 cm solid floor; every inside point is the outside radius minus the
        wall at the same height, so the inside never folds;
      - light blue-grey alpha-blended glass at transmission 0.5 with high specular (r14 glass
        material, jug-specific names): wall see-through, bead and heavy base denser;
      - the handle is the same clear glass (no teal tint), its ends seated in mid-wall;
      - water is a pale-blue blended still-water body (IOR 1.333), 0.4 mm inside the wall / fillet everywhere, with
        a ~1.2 mm meniscus climbing the wall, and no separate surface film (the old blended
        surface film + body sorted badly against the wall and left ragged specks);
      - the pouring lip is pulled from the bead with a smooth cos^6 / smoothstep falloff, so the
        rest of the rim stays a clean level circle.
    Spout +X, handle -X, standing on z=0."""
    o = root("water_jug_glass")
    w, d, h = p["width"], p["depth"], p["height"]
    s = min(w / 22.0, d / 18.0)
    wall, floor_t, punt, rh = .5, 1.2, .25, .4
    b = wall * .56                                   # r23: slim fire-polished rim (was a heavy .75 x wall bead)
    z_c = h - .55 - b                                # bead centre (bead top h-.55; the lip lifts .5)
    H = z_c
    curve = _spline([(5.0 * s, 0), (5.9 * s, H * .08), (6.6 * s, H * .34), (6.2 * s, H * .6), (5.3 * s, H * .8),
                     (5.6 * s, H * .93), (6.0 * s, H)], 120)

    def r_out(z):
        for (r0, z0), (r1, z1) in zip(curve, curve[1:]):
            if z0 <= z <= z1 and z1 > z0:
                return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return curve[-1][0] if z > curve[-1][1] else curve[0][0]

    r_c = r_out(H) - wall / 2                        # bead centred on the wall
    a0, a1 = math.radians(-40), math.radians(220)
    z_bead0 = z_c + b * math.sin(a0)
    rb = r_out(rh)
    # underside: shallow punt, then a rounded heel onto the outside wall
    prof = [(0, punt), (rb * .3, punt * .92), (rb * .55, punt * .6), (rb * .75, punt * .22), (rb - rh - .08, .015)]
    prof += [(rb - rh + rh * math.sin(math.pi / 2 * k / 6), rh - rh * math.cos(math.pi / 2 * k / 6)) for k in range(7)]
    n_heel = len(prof)
    n_out = 44
    z_last = z_bead0 - .15
    zo = [rh + (z_last - rh) * k / n_out for k in range(1, n_out + 1)]
    if min(abs(z - floor_t) for z in zo) > .1:
        zo = sorted(zo + [floor_t])
    prof += [(r_out(z), z) for z in zo]
    n_bead0 = len(prof)
    nb = 20
    prof += [(r_c + b * math.cos(a0 + (a1 - a0) * k / nb), z_c + b * math.sin(a0 + (a1 - a0) * k / nb)) for k in range(nb + 1)]
    n_bead1 = len(prof)
    fr = .2                                          # r22: tumbler's 2 mm inner fillet
    z_in_top = z_c + b * math.sin(a1) - .15
    z_in_bot = floor_t + fr
    ri = lambda z: r_out(z) - wall
    n_in = 44
    prof += [(ri(z_in_top - (z_in_top - z_in_bot) * k / n_in), z_in_top - (z_in_top - z_in_bot) * k / n_in)
             for k in range(n_in + 1)]
    rf = ri(z_in_bot)
    prof += [(rf - fr + fr * math.cos(-math.pi / 2 * k / 6), floor_t + fr + fr * math.sin(-math.pi / 2 * k / 6))
             for k in range(1, 7)]
    prof += [((rf - fr) * .5, floor_t), (0, floor_t)]

    seg = 96
    ves = lathe(o, "glass_vessel", prof, "glass", seg)
    # r20 (review: milky, nearly invisible ghost in three.js): the published tableware/glass
    # tumbler recipe and tints (wall #9DB6BF .30, base #CFDFE4 .48) with a deeper rim bead so the
    # mouth and pouring lip draw a clear edge.
    # r21: transmission-0.5 glass, light near-neutral tint (no more blue-grey plastic).
    # r22 (review: transmission-0.5 glass vanished in the three.js viewer -- three.js renders a
    # transmissive blended film as the backdrop itself -- and the water column disappeared between
    # two discs): exactly the PUBLISHED tableware/glass tumbler films (tableware._r16_glass_mat:
    # alpha-blended, transmission 0, IOR 1.5, roughness .05, specular 1.0; wall #9DB6BF .30, rim
    # #A9C0C8 .50, base #CFDFE4 .48) under jug-specific names.
    # r23 (review f24: milky / frosted in three.js, opaque grey-blue in EEVEE, white base disc,
    # heavy enamel-like bead): the published shower/enclosed glass recipe (_r23_glass_mat):
    # near-neutral #B9CCCB film at alpha .17, transmission .5, specular 1, roughness .03 on the
    # wall; the slim rim and the outer band of the solid base carry the green cut-edge film
    # (#2F6A58) that reads as real glass thickness; the punt and inner floor a light green-grey
    # film instead of the pale disc.
    use_material(ves, _r23_glass_mat("jug_r23_glass_wall", "#B9CCCB", .17))
    _film_segments(ves, prof, seg, _r23_glass_mat("jug_r23_glass_edge", "#2F6A58", .40),
                   lambda k, a, c: n_bead0 - 1 <= k < n_bead1
                   or (4 <= k < n_bead0 and max(a[1], c[1]) <= floor_t + 1e-6))
    _film_segments(ves, prof, seg, _r23_glass_mat("jug_r23_glass_base", "#8FB5AA", .24),
                   lambda k, a, c: k < 4 or (k >= n_bead1 and max(a[1], c[1]) <= floor_t + 1e-6))
    # pouring lip (r20, review: rim only pinched ~0.7 cm, reads as a vase): the top ~22 % of the
    # body (bead included) is pulled 2.6 cm out and 0.5 cm up on +X (top stays at h - .05) with a narrow cos^8 falloff, and
    # the flanks either side of the lip are drawn in slightly, so the rim forms a real beak-shaped
    # pouring lip. Radial offsets keep the wall thickness.
    z0l, z1l = H * .78, z_c + b
    for v in ves.data.vertices:
        x, y, z = (c * 100 for c in v.co)
        rr = math.hypot(x, y)
        if rr < 1e-6 or x <= 0:
            continue
        t = min(1.0, max(0.0, (z - z0l) / (z1l - z0l)))
        if t <= 0:
            continue
        ca = x / rr
        sm = t * t * (3 - 2 * t)
        wa = ca ** 8
        sa = math.sqrt(max(0.0, 1 - ca * ca))
        flank = (ca * sa * 2.2) ** 4 * (1 - wa)        # peaks ~45 deg either side of the lip
        d = 2.6 * s * wa * sm - .35 * s * flank * sm
        sc = (rr + d) / rr
        v.co = (x * sc / 100, y * sc / 100, (z + .5 * wa * sm) / 100)
    ves.data.update()
    # r19 handle (review: darker, opaque blue-grey handle; lower terminal a round knob poking
    # through the wall). A pulled-glass handle in the SAME glass as the body: the top end is fused
    # into the outer part of the wall (a rounded end 2-4 mm deep, never reaching the inside), the
    # grip arcs out, and the lower end bends down onto the belly and runs ~3 cm along it as a
    # flattened, tapering tail pressed into the outside of the wall (oval section, no knob).
    # r20 (review: lower terminal a free-hanging tail with a gap from the wall): the lower end now
    # curves into the belly and ends as a short pressed pad whose centre runs INSIDE the 5 mm wall;
    # every section's radial half-thickness is clamped so it never reaches the inner surface, and
    # the clamped sections spread sideways like glass pressed onto the body.
    # r21 (review: top end a flat-cut stub whose round cap shows through the glass; bottom end a
    # thin hooked tail that only grazes the belly): see _r21_handle().
    # r22: see _r22_handle() (clean, round fused joints), in the same tumbler wall film as the body
    # (v1 used the denser base film and the rod read as opaque white plastic).
    # r23 (review f24: lower end a visible knob through the wall): ends seated only 1 mm into
    # the 5 mm wall with a short, slight fillet (x1.18 over 1.2 cm) instead of a trumpet flare.
    V, F = _r22_handle(r_out, H * .78, H * .32, s, wall, depth=.1, flare=.18, flen=1.2, rgf=.62, low_diag=True)
    use_material(mesh_object(o, "large_glass_handle", V, F, ["glass"]),
                 _r23_glass_mat("jug_r23_glass_handle", "#B9CCCB", .22))
    # still water to 60 % of the inner height, 0.4 mm inside wall / fillet, with a meniscus
    g, men = .04, .1
    top = floor_t + (H - floor_t) * .6
    wp = [(0, floor_t + g), ((rf - fr) * .5, floor_t + g)]
    wp += [(rf - fr + (fr - g) * math.cos(-math.pi / 2 + math.pi / 2 * k / 6),
            floor_t + fr + (fr - g) * math.sin(-math.pi / 2 + math.pi / 2 * k / 6)) for k in range(7)]
    wp += [(ri(z) - g, z) for z in (z_in_bot + (top - men - z_in_bot) * k / 30 for k in range(1, 31))]
    # r22: the tumbler's meniscus (climbs ~1 mm up the wall, then a flat top)
    n_top = len(wp)
    wp += [(ri(top) - g - .02, top + men * .4), (ri(top) - .12, top + .02), (ri(top) - .35, top), (0, top)]
    # r19 water (review: fill nearly invisible in three.js): a clear pale-aqua alpha-blended body
    # (transmission 0, like the approved vase / tumbler water) plus a denser surface film on the
    # meniscus and top, so the waterline reads in three.js as well as EEVEE.
    # r20 water (review: hard diagonal split on the top disc, opaque solid column): the published
    # tumbler water tint at alpha .28 for the body, and a softer (roughness .2, lower specular)
    # surface film so the flat top no longer mirrors the backdrop horizon.
    wat = lathe(o, "glass_water", wp, "water_clear", seg)
    # r22: ONE water body in exactly the published tumbler water (tableware._r16_water_mat:
    # #B9DCE8, alpha .30, transmission 0, IOR 1.333) -- no denser top film, so the side walls of
    # the column read with the same tint as the surface and it is a volume, not two discs.
    # r23 (review f24: water nearly invisible in the browser): a clearly tinted aqua body
    # (alpha .40, transmission 0 so it is blended over the real backdrop, IOR 1.333) and a denser,
    # brighter film on the meniscus and top, so the waterline reads in three.js and EEVEE.
    use_material(wat, _r23_glass_mat("jug_r23_water", "#62AFC6", .40, rough=.02, spec=.8,
                                     transmission=0.0, ior=1.333, base="water_clear"))
    _film_segments(wat, wp, seg, _r23_glass_mat("jug_r23_water_top", "#86C8DC", .55, rough=.04, spec=.8,
                                               transmission=0.0, ior=1.333, base="water_clear"),
                   lambda k, a, c: k >= n_top - 1)
    return o


def install(register):
    install_form(register, "water_jug", "glass", glass, [22, 18, 30], 'Transparent tall water jug with pour lip and handle', role='equipment')
