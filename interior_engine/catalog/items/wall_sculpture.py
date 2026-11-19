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
#
# 2026-11-19 r17 (review: bands crossed each other at the lower left and read as tangled; the
# twist made the hoops look tilted at random angles; standoff pegs ended in bare discs in the air;
# the brass hoop hung on one small block):
# - the hoops are now one coplanar family of forged flat bars with a constant rounded-rectangle
#   section (no twist, no wobble), each internally tangent to the next, so no band ever crosses
#   another -- a clean eccentric "orbit" composition;
# - every tangency is wrapped by a long welded saddle collar enclosing both bars (brass for the
#   brass hoop), so each joint is visibly a forged weld;
# - each standoff is a tube hidden behind its bar, welded to it with a flange, ending on a square
#   wall plate fixed with two screws (a readable wall bracket instead of a floating disc).
RINGS = (.97, .72, .50, .30)
TOUCH = (250, 30, 150)
STANDOFFS = ((0, 90), (0, 210), (0, 330), (1, 115), (2, 295), (3, 335))
BW = 2.4      # in-plane bar width (cm)
BD = 1.6      # bar depth (cm)
GAP = .05     # clearance between tangent bars inside the collar


def _centres(sx, sz):
    c = [(0.0, 0.0)]
    for k, deg in enumerate(TOUCH):
        a = math.radians(deg); u = (math.cos(a), math.sin(a))
        # offset so the two bars' facing edges are BW + GAP apart (centreline to centreline)
        delta = (BW + GAP) * math.hypot(u[0] / sx, u[1] / sz)
        dd = RINGS[k] - RINGS[k + 1] - delta
        c.append((c[-1][0] + dd * u[0], c[-1][1] + dd * u[1]))
    return c


def _frame(cx, cz, r, sx, sz, f):
    """Centreline point and in-plane unit normal at hoop angle f."""
    px, pz = (cx + r * math.cos(f)) * sx, (cz + r * math.sin(f)) * sz
    nx, nz = math.cos(f) / sx, math.sin(f) / sz
    ln = math.hypot(nx, nz)
    return px, pz, nx / ln, nz / ln


def _ribbon(o, part, cx, cz, r, sx, sz, y0, mat, n=200, ch=.18):
    """Closed forged flat-bar hoop with a constant rounded-rectangle section."""
    V, F = [], []
    a, b = BW / 2, BD / 2
    sec = [(a, -b + ch), (a, b - ch), (a - ch, b), (-a + ch, b),
           (-a, b - ch), (-a, -b + ch), (-a + ch, -b), (a - ch, -b)]
    for i in range(n):
        f = 2 * math.pi * i / n
        px, pz, nx, nz = _frame(cx, cz, r, sx, sz, f)
        for q, yy in sec:
            V.append((px + nx * q, y0 + yy, pz + nz * q))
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
    """Pure geometry (no bpy): hoops, collar boxes and standoff points for the given size."""
    sx, sz = (w / 2 - BW / 2) / RINGS[0], (h / 2 - BW / 2) / RINGS[0]
    cs = _centres(sx, sz)
    hoops = [(r, cx, cz + (h / 2) / sz) for r, (cx, cz) in zip(RINGS, cs)]
    clamps = []
    for k, deg in enumerate(TOUCH):
        f = math.radians(deg)
        a = _frame(hoops[k][1], hoops[k][2], hoops[k][0], sx, sz, f)
        b = _frame(hoops[k + 1][1], hoops[k + 1][2], hoops[k + 1][0], sx, sz, f)
        mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        span = math.hypot(a[0] - b[0], a[1] - b[1]) + BW + .9
        clamps.append((k, mx, mz, a[2], a[3], span))
    stands = []
    for k, deg in STANDOFFS:
        r, cx, cz = hoops[k]
        fr = _frame(cx, cz, r, sx, sz, math.radians(deg))
        stands.append((k, fr[0], fr[1]))
    return sx, sz, hoops, clamps, stands


def metal(p):
    o = root("wall_sculpture_metal"); w, d, h = p["width"], p["depth"], p["height"]; t = p["trim"]
    if t == "metal_dark":
        sheen = material_variant(t, "sculpture_satin_graphite_r15b", rough=.48, ramp=("#67645B", "#8B877C"))
    else:
        sheen = material_variant(t, "sculpture_satin_r15_" + t, rough=.45)
    y0 = -d / 2 + .5 + BD / 2                       # bar mid-plane; collars reach y = -d/2; wall at +d/2
    sx, sz, hoops, clamps, stands = layout(w, d, h)
    for k, (r, cx, cz) in enumerate(hoops):
        if k == 3:
            _ribbon(o, "brass_ribbon_hoop", cx, cz, r, sx, sz, y0, "brass")
        else:
            use_material(_ribbon(o, "hand_formed_metal_ribbon_%d" % k, cx, cz, r, sx, sz, y0, t), sheen)
    # long welded saddle collars wrapping each tangent pair of bars
    for k, x, z, nx, nz, span in clamps:
        brass = k == 2
        c = cube(o, "welded_clamp_%d" % k, (span, BD + 1.0, 4.2 if brass else 3.6), (x, y0, z),
                 "brass" if brass else t, 3, 3)
        c.rotation_euler[1] = math.atan2(-nz, nx)
        if not brass:
            use_material(c, sheen)
    # wall brackets: weld flange on the bar back, standoff tube, square wall plate, two screws
    yw = d / 2
    yb = y0 + BD / 2                                 # back face of the bars
    pt = .6                                          # wall plate thickness
    for j, (k, x, z) in enumerate(stands):
        fl = cylinder(o, "standoff_weld_flange_%d" % j, 1.05, .5, (x, yb + .2, z), t, 32, 1.2)
        fl.rotation_euler[0] = math.pi / 2; use_material(fl, sheen)
        L = (yw - pt) - (yb + .4) + .1
        s = cylinder(o, "mounting_standoff_%d" % j, .7, L, (x, yb + .4 + L / 2 - .05, z), t, 32, .8)
        s.rotation_euler[0] = math.pi / 2; use_material(s, sheen)
        ps = 3.8                                     # plate kept inside the declared height
        pz = min(max(z, ps / 2), h - ps / 2)
        pl = cube(o, "wall_mount_plate_%d" % j, (ps, pt, ps), (x, yw - pt / 2, pz), t, 2, 3)
        use_material(pl, sheen)
        for sgn in (-1, 1):
            sc = cylinder(o, "wall_plate_screw_%d_%d" % (j, (sgn + 1) // 2), .3, .3,
                          (x + sgn * 1.3, yw - pt - .1, pz), t, 16, .6)
            sc.rotation_euler[0] = math.pi / 2; use_material(sc, sheen)
    return o


def install(register): install_form(register, "wall_sculpture", "metal", metal, (80, 10, 75), "Open-work sculptural metal ribbons with asymmetrical nested arcs and physical wall standoffs", mount="wall", role="decor")
