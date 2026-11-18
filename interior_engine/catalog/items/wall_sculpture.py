"""Open metal wall sculpture: four nested hand-formed rings welded into one rigid piece by three
radial tie bars, a brass chevron welded inside the innermost ring, and three wall standoffs with
rosettes on the outer ring (wall on +Y).

2026-11-18 repair r11 (review: the three outer rings floated unconnected, rings were staggered
1 cm in depth with no joins, the brass V touched nothing, two small spacers sat far inside a
94 cm piece, the lowest ring dipped below z=0 and the wire read as a flat line drawing):
- all rings lie in one plane and are sized to the declared 80 x 75 cm (lowest point above 0);
- three tie bars at 90 / 210 / 330 degrees run radially from the inner to the outer ring, so
  every ring is welded to its neighbours (ring points at the same angle are collinear);
- the brass chevron's ends sit exactly on the innermost ring;
- standoffs carry the outer ring at the three tie bars (a stable three-point fixing);
- the metal is a Form-local satin variant of the trim finish so the rings catch highlights.
"""
import math
from interior_engine.catalog.modeling import root, line, cylinder
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.tableware import material_variant, use_material

TIES = (90, 210, 330)


def _r(k, a):
    return .19 + .093 * k + .02 * math.sin(3 * a + k)


def metal(p):
    o = root("wall_sculpture_metal"); w, d, h = p["width"], p["depth"], p["height"]; t = p["trim"]
    sheen = material_variant(t, "sculpture_satin_" + t, rough=.22)
    y0 = -d * .2                                     # ring plane; the wall is at y = +d/2
    zc = h * .5
    P = lambda k, a: (w * _r(k, a) * math.cos(a), y0, zc + h * _r(k, a) * math.sin(a))
    for k in range(4):
        pts = [P(k, 2 * math.pi * i / 96) for i in range(97)]
        use_material(line(o, "hand_formed_metal_ribbon_%d" % k, pts, 6.0 if k < 3 else 7.0, t), sheen)
    # radial tie bars welding all four rings together
    for j, deg in enumerate(TIES):
        a = math.radians(deg)
        use_material(line(o, "welded_tie_bar_%d" % j, [P(0, a), P(3, a)], 5.0, t), sheen)
    # wall standoffs at the outer ring on each tie bar, with wall rosettes
    yw = d / 2
    for j, deg in enumerate(TIES):
        x, _, z = P(3, math.radians(deg))
        L = yw - .4 - y0
        s = cylinder(o, "mounting_standoff_%d" % j, 1.1, L, (x, y0 + L / 2, z), t, 24, .5)
        s.rotation_euler[0] = math.pi / 2; use_material(s, sheen)
        r = cylinder(o, "wall_rosette_%d" % j, 2.4, .4, (x, yw - .2, z), t, 32, .8)
        r.rotation_euler[0] = math.pi / 2; use_material(r, sheen)
    # brass chevron welded to the innermost ring at both ends, apex inside the ring
    a0, a1 = math.radians(235), math.radians(305)
    apex = (0, y0, zc + .62 * h * _r(0, math.pi / 2))
    line(o, "central_accent_arc", [P(0, a0), apex, P(0, a1)], 7, "brass")
    return o


def install(register): install_form(register, "wall_sculpture", "metal", metal, (80, 10, 75), "Open-work sculptural metal ribbons with asymmetrical nested arcs and physical wall standoffs", mount="wall", role="decor")
