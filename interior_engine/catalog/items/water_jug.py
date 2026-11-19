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
from interior_engine.catalog.items.tableware import use_material, _film_segments


def _r17_glass_mat(key, color, alpha, rough=.05, spec=.85, ior=1.5):
    """2026-11-19 r17, water_jug only: the r14 alpha-blended glass recipe (transmission 0.5, high
    specular) under jug-only names, with a deeper blue-grey tint and higher alpha so the wall,
    handle and water stay visible against a pale floor in the three.js viewer."""
    from interior_engine.catalog.items.tableware import _r14_glass_mat
    return _r14_glass_mat(key, color, alpha, rough=rough, spec=spec, ior=ior)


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
    from interior_engine.catalog.items.tableware import _r16_glass_mat, _r16_water_mat
    o = root("water_jug_glass")
    w, d, h = p["width"], p["depth"], p["height"]
    s = min(w / 22.0, d / 18.0)
    wall, floor_t, punt, rh = .5, 1.2, .25, .4
    b = wall * .6                                    # rolled rim bead radius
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
    fr = .35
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
    # r19 (review: slate-blue tinted body, milky frosted plastic in three.js): near-colourless
    # glass with only a faint cool cast, a pure alpha-blended film at transmission 0 (the approved
    # vase / tableware r16 glass recipe), denser rolled rim and heavy base for definition.
    use_material(ves, _r16_glass_mat("jug_r19_glass_wall", "#BCCDD1", .24))
    _film_segments(ves, prof, seg, _r16_glass_mat("jug_r19_glass_rim", "#A9BEC4", .50),
                   lambda k, a, c: n_bead0 - 1 <= k < n_bead1)
    _film_segments(ves, prof, seg, _r16_glass_mat("jug_r19_glass_base", "#C4D5D9", .44),
                   lambda k, a, c: k < n_heel - 1 or (k >= n_bead1 and max(a[1], c[1]) <= floor_t + 1e-6))
    # pouring lip: pull the top ~16 % of the body (bead included) out and up on +X
    z0l, z1l = H * .84, z_c + b
    for v in ves.data.vertices:
        x, y, z = (c * 100 for c in v.co)
        rr = math.hypot(x, y)
        if rr < 1e-6 or x <= 0:
            continue
        wa = (x / rr) ** 10                          # narrow, symmetric about +X
        t = min(1.0, max(0.0, (z - z0l) / (z1l - z0l)))
        k = wa * t * t * (3 - 2 * t)
        if k <= 0:
            continue
        sc = (rr + 1.3 * s * k) / rr
        v.co = (x * sc / 100, y * sc / 100, (z + .5 * k) / 100)
    ves.data.update()
    # r19 handle (review: darker, opaque blue-grey handle; lower terminal a round knob poking
    # through the wall). A pulled-glass handle in the SAME glass as the body: the top end is fused
    # into the outer part of the wall (a rounded end 2-4 mm deep, never reaching the inside), the
    # grip arcs out, and the lower end bends down onto the belly and runs ~3 cm along it as a
    # flattened, tapering tail pressed into the outside of the wall (oval section, no knob).
    zt, zb = H * .78, H * .3
    zm = (zt + zb) / 2
    ctrl = [(r_out(zt) - .2, zt), (r_out(zt) + .7 * s, zt + .03), (r_out(zt) + 1.7 * s, zt + .02),
            (r_out(zt) + 3.4 * s, zt - .9),
            (r_out(zm) + 4.0 * s, zm), (r_out(zb + 2.4) + 3.0 * s, zb + 2.4),
            (r_out(zb + .6) + 1.0 * s, zb + .6), (r_out(zb - 1.2) + .3, zb - 1.2),
            (r_out(zb - 3.0 * s) + .06, zb - 3.0 * s)]
    path = _spline(ctrl, 112)                       # (distance from axis, z); handle on -X
    n = len(path)
    i_tail = next(i for i in range(n // 2, n) if path[i][1] < zb + 1.2)
    rg, sides = .75 * s, 20
    secs = []                                        # (centre, tangent, lateral r, normal r)
    for i, (u, z) in enumerate(path):
        pa, pb = path[max(i - 1, 0)], path[min(i + 1, n - 1)]
        t = Vector((-(pb[0] - pa[0]), 0, pb[1] - pa[1])).normalized()
        if i >= i_tail:                              # flattened tapering tail on the wall
            q = (i - i_tail) / max(1, n - 1 - i_tail)
            rw = rg + .2 * s * math.sin(math.pi * q) - .4 * s * q
            rh = rg - .5 * s * q ** .7
        else:
            rw = rh = rg
        secs.append((Vector((-u, 0, z)), t, rw, rh))
    # top end: a shallow rounded dome sunk 2-4 mm into the 5 mm wall (no flat pipe-end disc)
    c0, t0 = secs[0][0], secs[0][1]
    secs = [(c0 - t0 * (.18 * (1 - f)), t0, rg * math.sqrt(1 - (1 - f) ** 2), rg * math.sqrt(1 - (1 - f) ** 2))
            for f in (.25, .45, .65, .85)] + secs
    V, F, rings = [], [], []
    for c, t, rw, rh in secs:
        e1 = Vector((0, 1, 0))                       # planar path in XZ: twist-free frame
        e2 = t.cross(e1)
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            pnt = c + e1 * (math.cos(ang) * rw) + e2 * (math.sin(ang) * rh)
            ring.append(len(V)); V.append((pnt.x, pnt.y, pnt.z))
        rings.append(ring)
    for ra, rb in zip(rings, rings[1:]):
        for k in range(sides):
            F.append((ra[k], ra[(k + 1) % sides], rb[(k + 1) % sides], rb[k]))
    for ring, cc, flip in ((rings[0], secs[0][0], True), (rings[-1], secs[-1][0], False)):
        c = len(V); V.append((cc.x, cc.y, cc.z))
        for k in range(sides):
            f = (ring[k], ring[(k + 1) % sides], c)
            F.append(tuple(reversed(f)) if flip else f)
    use_material(mesh_object(o, "large_glass_handle", V, F, ["glass"]),
                 _r16_glass_mat("jug_r19_glass_handle", "#B4C8CD", .36))
    # still water to 60 % of the inner height, 0.4 mm inside wall / fillet, with a meniscus
    g, men = .04, .12
    top = floor_t + (H - floor_t) * .6
    wp = [(0, floor_t + g), ((rf - fr) * .5, floor_t + g)]
    wp += [(rf - fr + (fr - g) * math.cos(-math.pi / 2 + math.pi / 2 * k / 6),
            floor_t + fr + (fr - g) * math.sin(-math.pi / 2 + math.pi / 2 * k / 6)) for k in range(7)]
    wp += [(ri(z) - g, z) for z in (z_in_bot + (top - men - z_in_bot) * k / 30 for k in range(1, 31))]
    n_surf = len(wp)
    wp += [(ri(top + men * .5) - g, top + men * .5), (ri(top + men) - g - .03, top + men),
           (ri(top) - .14, top + .035), (ri(top) - .4, top + .008), (ri(top) - 1.0, top), (0, top)]
    # r19 water (review: fill nearly invisible in three.js): a clear pale-aqua alpha-blended body
    # (transmission 0, like the approved vase / tumbler water) plus a denser surface film on the
    # meniscus and top, so the waterline reads in three.js as well as EEVEE.
    wat = lathe(o, "glass_water", wp, "water_clear", seg)
    use_material(wat, _r16_water_mat("jug_r19_water", "#86C2D6", .34))
    _film_segments(wat, wp, seg, _r16_water_mat("jug_r19_water_surface", "#9FD0E0", .58),
                   lambda k, a, c: k >= n_surf - 1)
    return o


def install(register):
    install_form(register, "water_jug", "glass", glass, [22, 18, 30], 'Transparent tall water jug with pour lip and handle', role='equipment')
