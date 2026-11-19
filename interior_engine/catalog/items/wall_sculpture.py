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
import bmesh
from interior_engine.catalog.modeling import root, cylinder
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.tableware import material_variant, use_material
from interior_engine.catalog.items._decor import mesh_object

# 2026-11-19 r13 (review: the brass chevron floated inside the inner ring; the rings were round
# wire joined only by three spokes, reading as a trivet / grill): four hand-formed flat metal
# RIBBON hoops (4 mm thick, 1.6-3.2 cm wide, the width swelling and narrowing round each hoop),
# nested eccentrically so each hoop touches and is welded to the next (internal tangency with a
# 3 mm overlap, at 250 / 30 / 150 degrees, a swirling composition); the innermost hoop is brass.
# No spokes, no loose parts. Three standoffs carry the outer hoop off the wall (wall on +Y).
RINGS = (.97, .72, .50, .30)
TOUCH = (250, 30, 150)
STANDOFFS = (90, 210, 330)


def _centres(ov):
    c = [(0.0, 0.0)]
    for k, deg in enumerate(TOUCH):
        a = math.radians(deg); dd = RINGS[k] - RINGS[k + 1] - ov
        c.append((c[-1][0] + dd * math.cos(a), c[-1][1] + dd * math.sin(a)))
    return c


def _ribbon(o, part, cx, cz, r, sx, sz, y0, k, mat, n=144, T=.4, ch=.1):
    """Closed flat ribbon hoop: rounded-rectangle section (T in the wall plane, width along Y)."""
    V, F = [], []
    sec = None
    for i in range(n):
        f = 2 * math.pi * i / n
        px, pz = (cx + r * math.cos(f)) * sx, (cz + r * math.sin(f)) * sz
        nx, nz = math.cos(f) / sx, math.sin(f) / sz           # in-plane normal of the scaled ellipse
        ln = math.hypot(nx, nz); nx, nz = nx / ln, nz / ln
        W = 2.4 + .8 * math.sin(2 * f + 1.3 * k) + .25 * math.sin(5 * f + k)
        sec = [(T / 2, -W / 2 + ch), (T / 2, W / 2 - ch), (T / 2 - ch, W / 2), (-T / 2 + ch, W / 2),
               (-T / 2, W / 2 - ch), (-T / 2, -W / 2 + ch), (-T / 2 + ch, -W / 2), (T / 2 - ch, -W / 2)]
        for q, yy in sec:
            V.append((px + nx * q, y0 + yy, pz + nz * q))
    m = len(sec)
    for i in range(n):
        j = (i + 1) % n
        for s in range(m):
            t = (s + 1) % m
            F.append((i * m + s, i * m + t, j * m + t, j * m + s))
    ob = mesh_object(o, part, V, F, [mat], smooth=False)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data); bm.free(); ob.data.update()
    return ob


def metal(p):
    o = root("wall_sculpture_metal"); w, d, h = p["width"], p["depth"], p["height"]; t = p["trim"]
    sheen = material_variant(t, "sculpture_satin_" + t, rough=.22)
    y0 = -d * .2                                     # ribbon mid-plane; the wall is at y = +d/2
    zc = h * .5
    sx, sz = w / 2 - .3, h / 2 - .3
    cs = _centres(.3 / min(sx, sz))
    for k, (r, (cx, cz)) in enumerate(zip(RINGS, cs)):
        if k == 3:
            _ribbon(o, "brass_ribbon_hoop", cx, cz + zc / sz, r, sx, sz, y0, k, "brass")
        else:
            use_material(_ribbon(o, "hand_formed_metal_ribbon_%d" % k, cx, cz + zc / sz, r, sx, sz, y0, k, t), sheen)
    # wall standoffs behind the outer hoop, with wall rosettes
    yw = d / 2
    for j, deg in enumerate(STANDOFFS):
        a = math.radians(deg)
        x, z = RINGS[0] * math.cos(a) * sx, zc + RINGS[0] * math.sin(a) * sz
        yb = y0 + .4                                 # starts inside the ribbon (narrowest half-width .8)
        L = yw - .3 - yb
        s = cylinder(o, "mounting_standoff_%d" % j, .55, L, (x, yb + L / 2, z), t, 24, .5)
        s.rotation_euler[0] = math.pi / 2; use_material(s, sheen)
        rr = cylinder(o, "wall_rosette_%d" % j, 1.8, .4, (x, yw - .2, z), t, 32, .8)
        rr.rotation_euler[0] = math.pi / 2; use_material(rr, sheen)
    return o


def install(register): install_form(register, "wall_sculpture", "metal", metal, (80, 10, 75), "Open-work sculptural metal ribbons with asymmetrical nested arcs and physical wall standoffs", mount="wall", role="decor")
