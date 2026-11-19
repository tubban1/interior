"""Macrame wall tapestry with a wooden hanging dowel and real rope knot work.

2026-11-19 r13 (review: thin zigzag line segments read as wire mesh; flat knot crossings; sparse
uniform weave; plain dowel and a black wire hanger): rebuilt like a real macrame hanging.
- 24 cords of cotton rope, each two plies twisted round each other (2.2 cm pitch, ~1 cm cord),
  so the rope twist is real geometry;
- every cord is looped over the dowel with a lark's head knot (loop + knot lump);
- alternating square-knot rows (bulky centre body + two side lobes) form a dense net, tight in
  the top band and narrowing row by row into a V;
- below the knots the cords hang as a thick fringe in an inverted V whose ends untwist and splay;
- the hanger is a cotton rope bound round the dowel; the dowel has turned end caps (trim).
One fibrous cotton rope material. Wall on +Y, the piece hangs in the y < 0 half.
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root, cylinder
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items._decor import mesh_object, add_sweep
from interior_engine.catalog.items.tableware import material_variant, use_material

N = 24            # cords
PITCH = 2.2       # ply twist pitch (cm)
PLY_R = .27       # ply radius (cm)
PLY_OFF = .26     # ply centre offset from the cord axis (cm)
YC = -1.0         # cord plane


def _ellipsoid(V, F, c, rx, ry, rz, seg=14, rings=8):
    rows = []
    for i in range(rings + 1):
        t = -math.pi / 2 + math.pi * i / rings
        if i == 0 or i == rings:
            rows.append([len(V)]); V.append((c[0], c[1], c[2] + rz * math.sin(t)))
            continue
        row = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            row.append(len(V)); V.append((c[0] + rx * math.cos(t) * math.cos(a), c[1] + ry * math.cos(t) * math.sin(a), c[2] + rz * math.sin(t)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        if len(a) == 1:
            F += [(a[0], b[(k + 1) % seg], b[k]) for k in range(seg)]
        elif len(b) == 1:
            F += [(a[k], a[(k + 1) % seg], b[0]) for k in range(seg)]
        else:
            F += [(a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]) for k in range(seg)]


def _square_knot(V, F, x, z):
    _ellipsoid(V, F, (x, YC, z), 1.15, .95, 1.7)
    for s in (-1, 1):
        _ellipsoid(V, F, (x + s * 1.2, YC - .05, z + .25), .75, .7, 1.0, 12, 6)


def _resample(pts, step=.4):
    out = [tuple(pts[0])]
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b)
        n = max(1, int(L / step))
        for i in range(1, n + 1):
            t = i / n
            out.append(tuple(a[c] + (b[c] - a[c]) * t for c in range(3)))
    return out


def _catmull2(pts, per=4):
    P = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for k in range(len(pts) - 1):
        p0, p1, p2, p3 = P[k], P[k + 1], P[k + 2], P[k + 3]
        for i in range(per):
            t = i / per
            out.append(tuple(.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t
                                   + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t ** 3) for c in range(3)))
    out.append(tuple(pts[-1]))
    return out


def _ply_paths(path, phase0, splay_len=6.0):
    """Two plies twisted round the (mostly vertical) cord path; the last splay_len cm untwist and
    open up into a brushed fringe end."""
    pts = _resample(_catmull2(path), .4)
    s = [0.0]
    for a, b in zip(pts, pts[1:]):
        s.append(s[-1] + math.dist(a, b))
    total = s[-1]
    cut = total - splay_len
    plies = ([], [])
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]
        tx, tz = b[0] - a[0], b[2] - a[2]
        ln = math.hypot(tx, tz) or 1.0
        n1 = (tz / ln, 0.0, -tx / ln)
        u = max(0.0, (s[i] - cut) / splay_len)                      # 0 .. 1 in the fringe end
        ss = min(s[i], cut) + max(0.0, s[i] - cut) * .25
        phi = phase0 + 2 * math.pi * ss / PITCH
        off = PLY_OFF + .75 * u * u
        for k, ply in enumerate(plies):
            f = phi + math.pi * k
            ply.append((p[0] + off * math.cos(f) * n1[0], p[1] + off * math.sin(f), p[2] + off * math.cos(f) * n1[2]))
    return plies


def macrame(p):
    o = root("wall_tapestry_macrame"); w, d, h = p["width"], p["depth"], p["height"]; t = p["trim"]
    rope = material_variant("cotton", "macrame_cotton_rope_r13", ramp=("#CDBFA6", "#F0E8DA"), rough=.92,
                            noise_scale=520, noise_detail=4, bump_strength=.6, bump_distance=.0005)
    zD = h * .92; rD = 1.6
    cap = .8
    dowel = cylinder(o, "solid_oak_hanging_dowel", rD, w - 2 * cap + .2, (0, 0, zD), "oak", 32, .6)
    dowel.rotation_euler[1] = math.pi / 2
    for s in (-1, 1):
        c = cylinder(o, "dowel_end_cap_%d" % (s > 0), rD + .2, cap, (s * (w / 2 - cap / 2), 0, zD), t, 32, 1.2)
        c.rotation_euler[1] = math.pi / 2
    V, F = [], []
    # hanging rope bound round the dowel just inside the end caps
    xa = w / 2 - cap - 2.0
    hang = [Vector((-xa, 0, zD + rD - .1)), Vector((-xa * .55, 0, zD + (h - .5 - zD) * .55)),
            Vector((0, 0, h - .5)), Vector((xa * .55, 0, zD + (h - .5 - zD) * .55)), Vector((xa, 0, zD + rD - .1))]
    pts = []
    for a, b in zip(hang, hang[1:]):
        for i in range(8):
            pts.append(a.lerp(b, i / 8))
    pts.append(hang[-1])
    add_sweep(V, F, [], 0, pts, [.4] * len(pts), 8)
    for s in (-1, 1):
        wrap = cylinder(o, "hanger_rope_binding_%d" % (s > 0), rD + .55, 2.4, (s * xa, 0, zD), "cotton", 32, 2.5)
        wrap.rotation_euler[1] = math.pi / 2
        use_material(wrap, rope)
    # cords: lark's head over the dowel, then twisted plies down through the knot rows
    sp = (w - 2 * cap - 3.0) / N
    xs = [(-(N - 1) / 2 + c) * sp for c in range(N)]
    zk0 = zD - rD - 1.6                                             # lark's head knot height
    rows = [zk0 - 5.0 - 4.2 * k for k in range(9)]
    knots = [dict() for _ in range(N)]                              # row -> cord x inside the knot
    for k, zr in enumerate(rows):
        half = (w / 2 - cap) * (1 - k / 9.5)
        for i in range(k % 2, N - 1, 2):
            xc = (xs[i] + xs[i + 1]) / 2
            if abs(xc) > half:
                continue
            _square_knot(V, F, xc, zr)
            knots[i][k] = xc - .7
            knots[i + 1][k] = xc + .7
    for c, x in enumerate(xs):
        # lark's head loop: a true arc over the dowel (-30 .. 200 deg), then a straight run that
        # leaves the arc tangentially down into the knot (no polyline corners to fold the tube)
        RL = rD + .4                                 # tube (r .5) presses .1 into the dowel, stays off the wall
        loop = [(x, RL * math.cos(math.radians(a)), zD + RL * math.sin(math.radians(a))) for a in range(-30, 201, 4)]
        loop += _resample([loop[-1], (x, YC, zk0)], .35)[1:]
        add_sweep(V, F, [], 0, [Vector(q) for q in loop], [.5] * len(loop), 8)
        if c % 2 == 0:
            _ellipsoid(V, F, ((x + xs[c + 1]) / 2, YC - .2, zk0), 1.7, .95, 1.1)
        end = h * (.06 + .17 * abs(c - (N - 1) / 2) / ((N - 1) / 2))
        path = [(x, YC, zk0)]
        last = zk0
        for k, zr in enumerate(rows):
            if k in knots[c]:
                xk = knots[c][k]
                # one control point per knot: the cord swings +-0.7 cm between knot rows over
                # 4.2 cm, and leaves the last knot over 7 cm. Steeper jogs made the 0.27 cm
                # plies fold over themselves (checked in pure Python: corner vs face normals).
                path.append((xk, YC, zr))
                last = zr
        end = min(end, last - 12.0)
        # evenly spaced points down the fringe (uneven Catmull-Rom spans overshoot near the knot)
        nf = max(1, int((last - 7.0 - end) / 4.0))
        path += [(x, YC, last - 7.0 - (last - 7.0 - end) * i / nf) for i in range(nf + 1)]
        for ply in _ply_paths(path, c * 1.3):
            add_sweep(V, F, [], 0, [Vector(q) for q in ply], [PLY_R] * len(ply), 6)
    use_material(mesh_object(o, "macrame_rope_and_knots", V, F, ["cotton"], smooth=True), rope)
    return o


def install(register): install_form(register, "wall_tapestry", "macrame", macrame, (72, 5, 105), "Macrame tapestry of individually suspended cords, diagonal knot pattern, fringe and solid wooden dowel", mount="wall", role="decor")
