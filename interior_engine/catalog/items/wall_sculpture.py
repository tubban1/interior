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
from interior_engine.catalog.modeling import root, cube, cylinder
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.tableware import material_variant, use_material
from interior_engine.catalog.items._decor import mesh_object

# 2026-11-19 r13 (review: the brass chevron floated inside the inner ring; the rings were round
# wire joined only by three spokes, reading as a trivet / grill): four hand-formed flat metal
# ribbon hoops nested eccentrically, the innermost brass, three standoffs on the outer hoop.
#
# 2026-11-19 r15 (review: brass hoop and inner hoops touched nothing but by crossing; only three
# standoffs, all on the outer hoop; ribbons read as thin flat machined rings in dark chrome):
# - every neighbouring pair of hoops is joined at its tangency by a welded clamp collar that
#   physically wraps both ribbons (sized from the real ribbon sections at that point);
# - every hoop now has its own wall standoff + rosette (6 in all), so the piece hangs rigidly;
# - the ribbons are hand-formed: the section twists between near face-on and near edge-on round
#   each hoop (a band that reads 1.5-4 cm wide from the front), the width swells, and the hoop
#   line wobbles slightly out of round;
# - the metal is a softer satin graphite (rougher, lighter ramp) instead of dark chrome.
RINGS = (.97, .72, .50, .30)
TOUCH = (250, 30, 150)
STANDOFFS = ((0, 90), (0, 210), (0, 330), (1, 115), (2, 295), (3, 335))
WOB = .012
T = .5


def _centres(ov):
    c = [(0.0, 0.0)]
    for k, deg in enumerate(TOUCH):
        a = math.radians(deg); dd = RINGS[k] - RINGS[k + 1] - ov
        c.append((c[-1][0] + dd * math.cos(a), c[-1][1] + dd * math.sin(a)))
    return c


def _frame(cx, cz, r, sx, sz, k, f):
    """Centreline point, in-plane normal, ribbon width and twist at hoop angle f."""
    rr = r * (1 + WOB * math.sin(3 * f + 2.1 * k))
    px, pz = (cx + rr * math.cos(f)) * sx, (cz + rr * math.sin(f)) * sz
    nx, nz = math.cos(f) / sx, math.sin(f) / sz
    ln = math.hypot(nx, nz)
    W = 3.0 + .8 * math.sin(2 * f + 1.3 * k) + .25 * math.sin(5 * f + k)
    th = math.radians(55 + 30 * math.sin(2 * f + 1.7 * k + .6))
    return px, pz, nx / ln, nz / ln, W, th


def _extent(W, th):
    """Half extents of the twisted section: (in-plane radial, along Y)."""
    return (W * math.sin(th) + T * math.cos(th)) / 2, (W * math.cos(th) + T * math.sin(th)) / 2


def _ribbon(o, part, cx, cz, r, sx, sz, y0, k, mat, n=192, ch=.1):
    """Closed hand-formed ribbon hoop: rounded-rectangle section twisting about the centreline."""
    V, F = [], []
    sec = None
    for i in range(n):
        f = 2 * math.pi * i / n
        px, pz, nx, nz, W, th = _frame(cx, cz, r, sx, sz, k, f)
        sec = [(T / 2, -W / 2 + ch), (T / 2, W / 2 - ch), (T / 2 - ch, W / 2), (-T / 2 + ch, W / 2),
               (-T / 2, W / 2 - ch), (-T / 2, -W / 2 + ch), (-T / 2 + ch, -W / 2), (T / 2 - ch, -W / 2)]
        c, s = math.cos(th), math.sin(th)
        for q, yy in sec:
            qq, yv = q * c - yy * s, q * s + yy * c
            V.append((px + nx * qq, y0 + yv, pz + nz * qq))
    m = len(sec)
    for i in range(n):
        j = (i + 1) % n
        for s in range(m):
            t = (s + 1) % m
            F.append((i * m + s, i * m + t, j * m + t, j * m + s))
    ob = mesh_object(o, part, V, F, [mat], smooth=True)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data); bm.free(); ob.data.update()
    return ob


def layout(w, d, h):
    """Pure geometry (no bpy): hoops, clamp boxes and standoff points for the given size."""
    m = 1.4
    sx, sz = (w / 2 - m) / (RINGS[0] * (1 + WOB)), (h / 2 - m) / (RINGS[0] * (1 + WOB))
    zc = h * .5
    cs = _centres(.35 / min(sx, sz))
    hoops = [(r, cx, cz + zc / sz) for r, (cx, cz) in zip(RINGS, cs)]
    clamps = []
    for k, deg in enumerate(TOUCH):
        f = math.radians(deg)
        a = _frame(hoops[k][1], hoops[k][2], hoops[k][0], sx, sz, k, f)
        b = _frame(hoops[k + 1][1], hoops[k + 1][2], hoops[k + 1][0], sx, sz, k + 1, f)
        ea, eb = _extent(a[4], a[5]), _extent(b[4], b[5])
        nx, nz = a[2], a[3]
        # radial interval covered by both sections, measured along the outer hoop's normal
        ra, rb = 0.0, (b[0] - a[0]) * nx + (b[1] - a[1]) * nz
        lo, hi = min(ra - ea[0], rb - eb[0]), max(ra + ea[0], rb + eb[0])
        mid = (lo + hi) / 2
        clamps.append((k, a[0] + nx * mid, a[1] + nz * mid, nx, nz, hi - lo + .5, 2.0 * max(ea[1], eb[1]) + .5))
    stands = []
    for k, deg in STANDOFFS:
        r, cx, cz = hoops[k]
        fr = _frame(cx, cz, r, sx, sz, k, math.radians(deg))
        stands.append((k, fr[0], fr[1]))
    return sx, sz, hoops, clamps, stands


def metal(p):
    o = root("wall_sculpture_metal"); w, d, h = p["width"], p["depth"], p["height"]; t = p["trim"]
    if t == "metal_dark":
        sheen = material_variant(t, "sculpture_satin_graphite_r15b", rough=.48, ramp=("#67645B", "#8B877C"))
    else:
        sheen = material_variant(t, "sculpture_satin_r15_" + t, rough=.45)
    y0 = -d * .2                                     # ribbon mid-plane; the wall is at y = +d/2
    sx, sz, hoops, clamps, stands = layout(w, d, h)
    for k, (r, cx, cz) in enumerate(hoops):
        if k == 3:
            _ribbon(o, "brass_ribbon_hoop", cx, cz, r, sx, sz, y0, k, "brass")
        else:
            use_material(_ribbon(o, "hand_formed_metal_ribbon_%d" % k, cx, cz, r, sx, sz, y0, k, t), sheen)
    # welded clamp collars wrapping each touching pair of hoops
    for k, x, z, nx, nz, rad, dy in clamps:
        c = cube(o, "welded_clamp_%d" % k, (rad, dy, 2.2), (x, y0, z), "brass" if k == 2 else t, 1.2, 2)
        c.rotation_euler[1] = math.atan2(-nz, nx)
        if k != 2:
            use_material(c, sheen)
    # wall standoffs (one or more per hoop) with wall rosettes
    yw = d / 2
    for j, (k, x, z) in enumerate(stands):
        yb = y0
        L = yw - .3 - yb
        s = cylinder(o, "mounting_standoff_%d" % j, .55, L, (x, yb + L / 2, z), t, 24, .5)
        s.rotation_euler[0] = math.pi / 2; use_material(s, sheen)
        rr = cylinder(o, "wall_rosette_%d" % j, 1.8, .4, (x, yw - .2, z), t, 32, .8)
        rr.rotation_euler[0] = math.pi / 2; use_material(rr, sheen)
    return o


def install(register): install_form(register, "wall_sculpture", "metal", metal, (80, 10, 75), "Open-work sculptural metal ribbons with asymmetrical nested arcs and physical wall standoffs", mount="wall", role="decor")
