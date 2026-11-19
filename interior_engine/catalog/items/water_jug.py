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
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.lamp import lathe, _spline
from interior_engine.catalog.items._decor import mesh_object, add_sweep, vessel_profile
from interior_engine.catalog.items.tableware import clear_glass, use_material, _film_segments
from interior_engine.catalog.items.carafe import _catmull


def _pull_lip(ob, z0, z1, reach=1.6, lift=.5):
    """Pull the upper rim outward / upward towards +X into a pouring lip."""
    for v in ob.data.vertices:
        x, y, z = (c * 100 for c in v.co)
        rr = math.hypot(x, y)
        if rr < 1e-6:
            continue
        wa = max(0.0, math.cos(math.atan2(y, x))) ** 8
        wz = min(1.0, max(0.0, (z - z0) / (z1 - z0))) ** 2
        k = wa * wz
        if k <= 0:
            continue
        s = (rr + reach * k) / rr
        v.co = (x * s / 100, y * s / 100, (z + lift * k) / 100)
    ob.data.update()


def glass(p):
    o = root("water_jug_glass")
    w, d, h = p["width"], p["depth"], p["height"]
    s = min(w / 22.0, d / 18.0)
    wall, floor_t = .35, 1.4
    H = h - wall / 2 - .6
    outer = _spline([(5.0 * s, 0), (5.9 * s, H * .08), (6.6 * s, H * .34), (6.2 * s, H * .6), (5.3 * s, H * .8),
                     (5.6 * s, H * .93), (6.0 * s, H)], 36)

    def r_at(z):
        for (r0, z0), (r1, z1) in zip(outer, outer[1:]):
            if z0 <= z <= z1 and z1 > z0:
                return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return outer[-1][0]

    prof = vessel_profile(outer, wall, floor_t, .15, .5)
    seg = 96
    ves = lathe(o, "glass_vessel", prof, "glass", seg)
    use_material(ves, clear_glass("jug_glass_wall", "#86A8A2", .30, .03))
    lip0 = 4 + len(outer) - 1
    _film_segments(ves, prof, seg, clear_glass("jug_glass_rim", "#45605C", .62, .03),
                   lambda k, a, b: lip0 <= k <= lip0 + 5)
    _film_segments(ves, prof, seg, clear_glass("jug_glass_base", "#5F807C", .55, .03),
                   lambda k, a, b: (k < lip0 and max(a[1], b[1]) <= floor_t + .12) or k >= len(prof) - 3)
    _pull_lip(ves, H * .84, H + wall)
    # applied glass handle on -X, both ends fused inside the 3.5 mm wall.
    # 2026-11-19 r13 (machine gate: 10 faces with opposed normals at the top of the handle): the
    # old Catmull-Rom loop turned ~90 degrees at its first control point with a bend radius below
    # the 0.72 cm tube radius, so the inner side of the tube folded over itself. The handle is
    # now one half-ellipse (4.2 cm reach, both ends leaving the wall horizontally) whose
    # tightest bend radius (~2.4 cm) is > 3x the tube radius; the ends taper slightly and sit
    # 1 mm inside the wall surface.
    zt, zb = H * .78, H * .3
    xt, xb = -(r_at(zt) - .1), -(r_at(zb) - .1)
    a_r, b_r, zc = 4.2 * s, (zt - zb) / 2, (zt + zb) / 2
    hp = []
    for i in range(49):
        th = -math.pi / 2 + math.pi * i / 48                      # bottom -> top
        xc = xb + (xt - xb) * (th + math.pi / 2) / math.pi
        hp.append((xc - a_r * math.cos(th), 0, zc + b_r * math.sin(th)))
    hp.reverse()                                                  # top -> bottom, as before
    radii = [.72 * s * (.85 + .15 * math.sin(math.pi * i / 48)) for i in range(49)]
    V, F, M = [], [], []
    add_sweep(V, F, M, 0, [Vector(q) for q in hp], radii, 18)
    use_material(mesh_object(o, "large_glass_handle", V, F, ["glass"]), clear_glass("jug_glass_handle", "#6F918B", .42, .03))
    # still water to 60 % of the inner height, following the inner wall at 0.4 mm clearance
    top = floor_t + (H - floor_t) * .6
    wp = [(0, floor_t + .03), (r_at(floor_t + .3) - wall - .33, floor_t + .03)]
    wp += [(r_at(z) - wall - .04, z) for r, z in outer if floor_t + .35 < z < top - .1]
    wp += [(r_at(top) - wall - .04, top), (0, top)]
    wat = lathe(o, "glass_water", wp, "water_clear", seg)
    use_material(wat, clear_glass("jug_water_body", "#7DB4CB", .36, .02))
    _film_segments(wat, wp, seg, clear_glass("jug_water_surface", "#4F93AE", .60, .02),
                   lambda k, a, b: k >= len(wp) - 2)
    return o


def install(register):
    install_form(register, "water_jug", "glass", glass, [22, 18, 30], 'Transparent tall water jug with pour lip and handle', role='equipment')
