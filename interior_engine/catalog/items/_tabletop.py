"""Shared helpers for the task09 families (tablecloth, tray, balloon, banner).
Private module (leading "_"): the registry registers nothing from it.

- contour(): rounded-rectangle (or circle) outline sampled at ~equal arc length, with outward
  normals and the arc-length coordinate of every sample (cm).
- contour_lathe(): "lathe" a (d, z) section around such an outline: d is the offset along the
  outward normal. First / last ring are fan-capped to the centre. Used for trays (round and rect
  share one code path) and for the tablecloth top.
- catmull(): smooth a short control polyline (2-D tuples) into many samples.
All inputs are centimetres; deterministic (no random numbers here).
"""
import math
from mathutils import Vector


def contour(w, d, rc, step=1.5):
    """Outline of a w x d rounded rectangle with corner radius rc (rc >= min/2 -> stadium / circle).
    Returns list of (Vector2 point, Vector2 outward normal, s arc length)."""
    rc = min(rc, w / 2, d / 2)
    hx, hy = w / 2 - rc, d / 2 - rc
    # pieces: 4 straight sides + 4 quarter arcs, counter-clockwise starting at +X side middle
    segs = []
    corners = [(hx, hy, 0), (-hx, hy, 90), (-hx, -hy, 180), (hx, -hy, 270)]
    sides = [((w / 2, 0), (w / 2, hy)), ((hx, d / 2), (-hx, d / 2)), ((-w / 2, hy), (-w / 2, -hy)),
             ((-hx, -d / 2), (hx, -d / 2)), ((w / 2, -hy), (w / 2, 0))]
    normals = [(1, 0), (0, 1), (-1, 0), (0, -1), (1, 0)]

    def line(i):
        (a, b), n = sides[i], normals[i]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        return L, lambda t, a=a, b=b, n=n: (Vector((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)), Vector(n))

    def arc(i):
        cx, cy, a0 = corners[i]
        L = math.pi / 2 * rc

        def f(t, cx=cx, cy=cy, a0=a0):
            a = math.radians(a0 + 90 * t)
            n = Vector((math.cos(a), math.sin(a)))
            return Vector((cx, cy)) + n * rc, n
        return L, f
    for i in range(4):
        segs.append(line(i)); segs.append(arc(i))
    segs.append(line(4))
    total = sum(L for L, _ in segs)
    n = max(48, int(round(total / step)))
    out = []
    for k in range(n):
        s = total * k / n
        acc = 0.0
        for L, f in segs:
            if L <= 1e-9:
                continue
            if acc + L >= s - 1e-9:
                p, nn = f(min(1.0, (s - acc) / L)); break
            acc += L
        out.append((p, nn, s))
    return out, total


def contour_lathe(V, F, FM, mat, outline, section, z0=0.0, cap_first=True, cap_last=True, warp=None, ngon=False):
    """section: list of (d, z) or (d, z, scale). Each ring = outline point * scale + normal * d at
    height z0 + z (scale < 1 shrinks toward the centre without the self-overlap of a big inset).
    warp(k, i, Vector3) -> Vector3 may displace ring i, sample k (folds, ripples).
    Rings must be ordered so that the outward side is on the right of (ring -> next ring), i.e.
    the same counter-clockwise convention as lathe_into (bottom centre -> out -> up -> top centre)."""
    rings = []
    m = len(outline)
    for i, sec in enumerate(section):
        dd, z = sec[0], sec[1]
        sc = sec[2] if len(sec) > 2 else 1.0
        ring = []
        for k, (p, nrm, s) in enumerate(outline):
            q = Vector((p.x * sc + nrm.x * dd, p.y * sc + nrm.y * dd, z0 + z))
            if warp:
                q = warp(k, i, q)
            ring.append(len(V)); V.append((q.x, q.y, q.z))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(m):
            F.append((a[k], a[(k + 1) % m], b[(k + 1) % m], b[k])); FM.append(mat)
    for ring, flip, use in ((rings[0], True, cap_first), (rings[-1], False, cap_last)):
        if not use:
            continue
        if ngon:            # one planar polygon: no fan slivers on flat panels
            F.append(tuple(reversed(ring)) if flip else tuple(ring)); FM.append(mat)
            continue
        c = Vector((0, 0, 0))
        for vi in ring:
            c += Vector(V[vi])
        c /= len(ring)
        ci = len(V); V.append((c.x, c.y, c.z))
        for k in range(m):
            f = (ring[k], ring[(k + 1) % m], ci)
            F.append(tuple(reversed(f)) if flip else f); FM.append(mat)
    return rings


def catmull(ctrl, per=6):
    """Centripetal-ish uniform Catmull-Rom through 2-D control points (keeps the end points)."""
    P = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(per):
            t = j / per; t2 = t * t; t3 = t2 * t
            out.append(tuple(.5 * (2 * p1[c] + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2
                                   + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in range(2)))
    out.append(tuple(ctrl[-1]))
    return out


def hook_sweeps(V, F, FM, xs, add_sweep):
    """Brass cup hooks on the wall plane y=0 at x positions xs (same look as string_lights)."""
    for x in xs:
        hk = [Vector((x, 0, 0)), Vector((x, -1.4, 0)), Vector((x, -2.8, -.35)), Vector((x, -3.4, .1)), Vector((x, -3.4, .8))]
        add_sweep(V, F, FM, 0, hk, [.14] * len(hk), 6)
        add_sweep(V, F, FM, 0, [Vector((x, 0, 0)), Vector((x, -.25, 0))], [.45, .45], 12)


def flat_planar(ob, cos_min=.99995):
    """Flat-shade the horizontal planar panels (cloth top, tray floor / bottom): smooth-shaded
    fans + sliver quads there show as faint diagonal seams in Workbench cavity / EEVEE."""
    for poly in ob.data.polygons:
        if abs(poly.normal.z) > cos_min:
            poly.use_smooth = False
    return ob
