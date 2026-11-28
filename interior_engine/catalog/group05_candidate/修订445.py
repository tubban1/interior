"""杯形雨链整体重建：旋压杯（卷边口、底孔翻边）、铆头横销、杯口焊耳与穿耳铆头提梁、长环链节、S 形檐钩与横杆、尾坠。

All parts share the one stainless finish chosen by primary_material_ref.  Geometry is authored in
final centimetres (z = 0 at the drip end, z = height at the eave datum) and mapped back through the
contract calibration, so the default fit and the calibrated fit for edited sizes give the same result.
Load path, top to bottom: hanger bar across the gutter outlet -> S hook -> bail of the first cup ->
ears welded to the rim -> cup wall -> cross pin above the drain hole -> long link through the drain hole -> bail of the next cup.
Each member is square to the one it hangs from, so successive cups turn a quarter like chain links:
the bail and link of a cup share one vertical plane and its cross pin is normal to that plane.
"""
import json
from math import sin, cos, pi, asin, atan2, degrees, radians, hypot, floor
from pathlib import Path

SEG = 80            # radial divisions of each spun cup (multiple of 4 keeps the plan extents exact)
WALL_STEPS = 14     # rings along each face of the wall, so reflections do not band
CUP_H = 10.5        # cm, drain lip to top of the rolled rim
WALL = .12          # sheet thickness
RIM_BEAD = .20      # radius of the rolled rim
LIP_BEAD = .13      # radius of the turned bead around the drain hole
PIN_Z = 1.45        # cross pin height above the drain lip
PIN_R = .20
WIRE_R = .17        # bails, links, tail eye
LINK_A = .58        # centre-line radius of the link ends
BAIL_RISE = 4.6     # bail apex above the rim
BAIL_APEX_R = .50
BAIL_BEND_R = .45
HOLE_Z = CUP_H + .34    # bail pivot: centre of the ear holes, clear above the rolled rim
EAR_T = .14         # stamped ear: plate thickness
EAR_HALF = .50      # half width; also the radius of its round top about the hole
EAR_HOLE = .23      # hole radius at mid thickness (the wire is .17, so it swings freely)
EAR_LOW = CUP_H - RIM_BEAD - .15   # lower edge of the ear, just under the rim bead it is welded to
EAR_CORNER = .16    # radius of the lower corners
EAR_SEAT = .03      # the ear is let this far into the outside of the bead (weld)
EAR_GAP = .30       # straight wire between the bail bend and the inner face of the ear
HOOK_R = .27
HOOK_LOW = .68      # centre-line radius of the lower turn of the S hook
HOOK_UP = .78
HOOK_SPINE = 3.0    # shortest distance between the two turn centres
BAR_R = .30
EYE_R = .50
PIN_HEAD = (.34, .13)   # radius and rise of the peened heads outside the wall
BAIL_HEAD = (.36, .12)  # covers the rounded mouth of the ear hole
# How far the outermost point (the bail head on an ear) stands beyond the rim bead.
EAR_OUT = EAR_T - EAR_SEAT - .02 + BAIL_HEAD[1]
HEAD_SEAT = .035    # the wire ends this far inside the outer face, under its head
WEIGHT_H = 5.0
UV_CM = 100.0       # authored texture coordinates are metres along the surface


def _root(f, a, b):
    fa = f(a)
    for _ in range(60):
        m = .5 * (a + b); fm = f(m)
        if (fm > 0) == (fa > 0): a, fa = m, fm
        else: b = m
    return .5 * (a + b)


def _ease(x):
    return .5 - .5 * cos(pi * x)


class _Cup:
    """Section of the cup in (radius, height) for an 11 cm mouth; plan scaling happens when revolved."""
    def __init__(self):
        self.p0 = (1.25, LIP_BEAD + .024)
        self.p1 = (3.50, self.p0[1] + 4.85)
        self.p2 = (5.5 - 2 * RIM_BEAD, CUP_H - RIM_BEAD)
        n = self.normal(0)
        self.lip = (self.p0[0] + .5 * WALL * n[0], LIP_BEAD)
        self.p0 = (self.p0[0], LIP_BEAD - .5 * WALL * n[1])
        self.rim = (self.p2[0] + RIM_BEAD, self.p2[1])

    def inner(self, u):
        a = (1 - u) * (1 - u); b = 2 * u * (1 - u); c = u * u
        return (a * self.p0[0] + b * self.p1[0] + c * self.p2[0], a * self.p0[1] + b * self.p1[1] + c * self.p2[1])

    def normal(self, u):
        tr = (1 - u) * (self.p1[0] - self.p0[0]) + u * (self.p2[0] - self.p1[0])
        tz = (1 - u) * (self.p1[1] - self.p0[1]) + u * (self.p2[1] - self.p1[1])
        ln = hypot(tr, tz)
        return (tz / ln, -tr / ln)

    def outer(self, u):
        p = self.inner(u); n = self.normal(u)
        return (p[0] + WALL * n[0], p[1] + WALL * n[1])

    def r_in(self, z):
        return self.inner(_root(lambda u: self.inner(u)[1] - z, 0, 1))[0]

    def r_out(self, z):
        return self.outer(_root(lambda u: self.outer(u)[1] - z, 0, 1))[0]

    def lean_out(self, z, k):
        """Unit outward normal (radial, vertical) of the outer face at height z, for plan scale k."""
        n = self.normal(_root(lambda u: self.outer(u)[1] - z, 0, 1)); ln = hypot(n[0] / k, n[1])
        return (n[0] / k / ln, n[1] / ln)

    def section(self):
        gap = lambda p, c: hypot(p[0] - c[0], p[1] - c[1])
        ua = _root(lambda u: gap(self.inner(u), self.lip) - LIP_BEAD, 0, .3)
        ub = _root(lambda u: gap(self.outer(u), self.lip) - LIP_BEAD, 0, .3)
        uc = _root(lambda u: gap(self.outer(u), self.rim) - RIM_BEAD, .7, 1)
        # Extra rings hug each bead so the smooth shading stays tight in the creases.
        steps = [0., .006] + [k / WALL_STEPS for k in range(1, WALL_STEPS)] + [.994, 1.]
        loop = [self.inner(ua + (1 - ua) * t) for t in steps[:-2] + steps[-1:]]
        end = self.outer(uc)
        stop = degrees(atan2(end[1] - self.rim[1], end[0] - self.rim[0]))
        turn = [180 - 22.5 * k for k in range(1, 13)] + [.5 * (-90 + stop)]
        loop += [(self.rim[0] + RIM_BEAD * cos(radians(a)), self.rim[1] + RIM_BEAD * sin(radians(a))) for a in turn]
        loop += [self.outer(uc + (ub - uc) * t) for t in steps]
        a0 = atan2(loop[-1][1] - self.lip[1], loop[-1][0] - self.lip[0])
        a1 = atan2(loop[0][1] - self.lip[1], loop[0][0] - self.lip[0]) - 2 * pi
        loop += [(self.lip[0] + LIP_BEAD * cos(a0 + (a1 - a0) * k / 8), self.lip[1] + LIP_BEAD * sin(a0 + (a1 - a0) * k / 8)) for k in range(1, 8)]
        return loop


def _volume(verts, faces):
    total = 0.
    for f in faces:
        a = verts[f[0]]
        for i in range(1, len(f) - 1):
            b = verts[f[i]]; c = verts[f[i + 1]]
            total += a[0] * (b[1] * c[2] - b[2] * c[1]) + a[1] * (b[2] * c[0] - b[0] * c[2]) + a[2] * (b[0] * c[1] - b[1] * c[0])
    return total / 6


def _skin(rings, along, around, closed, hoops):
    """Join successive rings (a single point is a pole).  `along` holds one texture coordinate per ring
    (one extra when closed).  `hoops` puts the brushing direction around the rings (spun parts);
    otherwise it follows the path (drawn wire)."""
    verts = []; index = []
    for ring in rings:
        index.append(list(range(len(verts), len(verts) + len(ring)))); verts.extend(ring)
    n = max(len(r) for r in rings); faces = []; uvs = []
    steps = [(i, i + 1) for i in range(len(rings) - 1)] + ([(len(rings) - 1, 0)] if closed else [])
    for a, b in steps:
        sa = along[a]; sb = along[a + 1]; ra = index[a]; rb = index[b]
        if len(ra) == 1 and len(rb) == 1: continue
        for j in range(n):
            k = (j + 1) % n; t0 = around * j / n; t1 = around * (j + 1) / n
            if len(ra) == 1:
                face = [ra[0], rb[k], rb[j]]; uv = [(sa, .5 * (t0 + t1)), (sb, t1), (sb, t0)]
            elif len(rb) == 1:
                face = [ra[j], ra[k], rb[0]]; uv = [(sa, t0), (sa, t1), (sb, .5 * (t0 + t1))]
            else:
                face = [ra[j], ra[k], rb[k], rb[j]]; uv = [(sa, t0), (sa, t1), (sb, t1), (sb, t0)]
            faces.append(face); uvs.append([(t, s) if hoops else (s, t) for s, t in uv])
    if _volume(verts, faces) < 0:
        faces = [f[::-1] for f in faces]; uvs = [u[::-1] for u in uvs]
    return verts, faces, uvs


def _revolve(section, closed, kx, ky, z0, seg):
    rings = []; along = [0.]
    for r, z in section:
        if r < 1e-9: rings.append([(0., 0., z0 + z)])
        else: rings.append([(r * cos(2 * pi * j / seg) * kx, r * sin(2 * pi * j / seg) * ky, z0 + z) for j in range(seg)])
    pts = section + ([section[0]] if closed else [])
    for p, q in zip(pts, pts[1:]): along.append(along[-1] + hypot(q[0] - p[0], q[1] - p[1]) / UV_CM)
    return _skin(rings, along, .5, closed, True)   # two 25 cm tiles around, so the seam wraps


def _arc(c, r, a0, a1, n):
    sign = 1 if a1 >= a0 else -1; out = []
    for k in range(n + 1):
        a = radians(a0 + (a1 - a0) * k / n)
        out.append(((c[0] + r * cos(a), c[1] + r * sin(a)), (-sign * sin(a), sign * cos(a))))
    return out


def _chain(*parts):
    path = []
    for part in parts:
        for p, t in part:
            if path and hypot(p[0] - path[-1][0][0], p[1] - path[-1][0][1]) < 1e-7: continue
            path.append((p, t))
    return path


def _tube(path, plane, r, sides, closed, domed=True):
    """Round wire along a planar path of (point, unit tangent); open ends get domed caps, or flat
    ones where the end is buried in a wall."""
    if closed and hypot(path[0][0][0] - path[-1][0][0], path[0][0][1] - path[-1][0][1]) < 1e-7: path = path[:-1]
    if not closed and not domed:
        # A ring just inside each flat end keeps the smooth shading of the shank square.
        (p, t), (q, u) = path[0], path[-1]
        path = [path[0], ((p[0] + .03 * t[0], p[1] + .03 * t[1]), t)] + path[1:-1] + [((q[0] - .03 * u[0], q[1] - .03 * u[1]), u), path[-1]]
    def lift(p): return (p[0], 0., p[1]) if plane == 'XZ' else (0., p[0], p[1])
    side = (0., 1., 0.) if plane == 'XZ' else (1., 0., 0.)
    def hoop(p, t, rad):
        c = lift(p); n = lift((-t[1], t[0]))
        return [tuple(c[i] + rad * (cos(2 * pi * j / sides) * n[i] + sin(2 * pi * j / sides) * side[i]) for i in range(3)) for j in range(sides)]
    rings = [hoop(p, t, r) for p, t in path]; along = [0.]
    for (p, _), (q, _) in zip(path, path[1:] + (path[:1] if closed else [])): along.append(along[-1] + hypot(q[0] - p[0], q[1] - p[1]) / UV_CM)
    if not closed:
        for end, sign in ((0, -1), (-1, 1)):
            p, t = path[end]; cap = []; marks = []
            for k in (1, 2) if domed else ():
                a = radians(30 * k); q = (p[0] + sign * t[0] * r * sin(a), p[1] + sign * t[1] * r * sin(a))
                cap.append(hoop(q, t, r * cos(a))); marks.append(r * a / UV_CM)
            tip = r if domed else 0.
            cap.append([lift((p[0] + sign * t[0] * tip, p[1] + sign * t[1] * tip))]); marks.append(r * (pi / 2 if domed else 1) / UV_CM)
            if sign < 0:
                rings = cap[::-1] + rings; along = [along[0] - m for m in marks[::-1]] + along
            else:
                rings = rings + cap; along = along + [along[-1] + m for m in marks]
    return _skin(rings, along, 2 * pi * r / UV_CM, closed, False)


def _spline(points, cuts):
    out = []
    for i in range(len(points) - 1):
        a = points[max(i - 1, 0)]; b = points[i]; c = points[i + 1]; d = points[min(i + 2, len(points) - 1)]
        for k in range(cuts):
            t = k / cuts
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(2)))
    return out + [points[-1]]


def _join(*parts):
    verts = []; faces = []; uvs = []
    for v, f, t in parts:
        faces += [[k + len(verts) for k in face] for face in f]; verts += v; uvs += t
    return verts, faces, uvs


def _link(z_top, z_low, plane):
    """Long oval link in a vertical plane, given the heights of its upper and lower centre lines."""
    return _tube(_chain(_arc((0, z_top - LINK_A), LINK_A, 0, 180, 12), _arc((0, z_low + LINK_A), LINK_A, 180, 360, 12)), plane, WIRE_R, 12, True)


def _button(plane, at, axis, size):
    """Peened head seated on the wall: a low dome turned about `axis`, both given in the plane."""
    radius, rise = size; seat = .015
    def lift(p): return (p[0], 0., p[1]) if plane == 'XZ' else (0., p[0], p[1])
    side = (0., 1., 0.) if plane == 'XZ' else (1., 0., 0.)
    d = lift(axis); e = lift((-axis[1], axis[0])); o = lift(at)
    ball = (radius * radius + (rise - seat) ** 2) / (2 * (rise - seat)); spread = asin(radius / ball)
    profile = [(0., -.07), (radius, -.07), (radius, seat)]
    profile += [(ball * sin(spread * (1 - k / 5)), rise - ball * (1 - cos(spread * (1 - k / 5)))) for k in range(1, 5)] + [(0., rise)]
    rings = []; along = [0.]
    for rho, t in profile:
        if rho < 1e-9: rings.append([tuple(o[i] + t * d[i] for i in range(3))])
        else: rings.append([tuple(o[i] + t * d[i] + rho * (cos(2 * pi * j / 16) * e[i] + sin(2 * pi * j / 16) * side[i]) for i in range(3)) for j in range(16)])
    for a, b in zip(profile, profile[1:]): along.append(along[-1] + hypot(b[0] - a[0], b[1] - a[1]) / UV_CM)
    return _skin(rings, along, 2 * pi * radius / UV_CM, False, True)


def _heads(plane, reach, z, lean, size):
    """The two heads of a wire that crosses the cup at height z; `reach` is the outer wall radius there."""
    return [_button(plane, (s * (reach - .02 * lean[0]), z - .02 * lean[1]), (s * lean[0], lean[1]), size) for s in (-1, 1)]


def _pin(plane, reach, z, lean):
    """Cross pin through both walls above the drain hole, peened over outside."""
    stop = reach - HEAD_SEAT
    return _join(_tube([((-stop, z), (1, 0)), ((stop, z), (1, 0))], plane, PIN_R, 12, False, False), *_heads(plane, reach, z, lean, PIN_HEAD))


def _ear(plane, side, face_in, z_cup):
    """Stamped ear welded to the outside of the rolled rim: a flat tab with a round top and a drilled
    hole above the rim, all edges rounded.  `face_in` is the radial position of its inner face and
    `side` (+1 / -1) the end of the bail plane it sits on.  Built as one closed ring of sections
    (front face, hole, back face, outer edge), so the shell is a clean torus."""
    zh = z_cup + HOLE_Z; low = z_cup + EAR_LOW; edge = EAR_T / 2; flat = .03; n = 40
    def inside(w, v):
        if v >= zh: return w * w + (v - zh) ** 2 <= EAR_HALF ** 2
        if v < low or abs(w) > EAR_HALF: return False
        if v < low + EAR_CORNER and abs(w) > EAR_HALF - EAR_CORNER:
            return (abs(w) - EAR_HALF + EAR_CORNER) ** 2 + (v - low - EAR_CORNER) ** 2 <= EAR_CORNER ** 2
        return True
    def normal(w, v):
        if v >= zh - 1e-9: return (w / EAR_HALF, (v - zh) / EAR_HALF)
        if v < low + EAR_CORNER and abs(w) > EAR_HALF - EAR_CORNER:
            dw = abs(w) - EAR_HALF + EAR_CORNER; dv = v - low - EAR_CORNER; ln = hypot(dw, dv)
            return ((1 if w > 0 else -1) * dw / ln, dv / ln)
        return (0., -1.) if abs(v - low) < 1e-6 else ((1. if w > 0 else -1.), 0.)
    outline = []; hole = []
    for j in range(n):
        a = -pi / 2 + 2 * pi * j / n; d = (cos(a), sin(a))
        t = _root(lambda t: 1 if not inside(t * d[0], zh + t * d[1]) else -1, 0, 3)
        p = (t * d[0], zh + t * d[1]); outline.append((p, normal(*p))); hole.append(((EAR_HOLE * d[0], zh + EAR_HOLE * d[1]), d))
    mid = face_in + edge
    def lift(w, v, q):
        r = side * (mid + q)
        return (w, r, v) if plane == 'YZ' else (r, w, v)
    def ring(points, inset, q):
        return [lift(p[0] - inset * m[0], p[1] - inset * m[1], q) for p, m in points]
    def hole_ring(inset, q):
        return [lift(p[0] + inset * m[0], p[1] + inset * m[1], q) for p, m in hole]
    rings = [ring(outline, edge + flat, edge), hole_ring(edge + flat, edge)]
    rings += [hole_ring(edge - edge * cos(radians(a)), edge * sin(radians(a))) for a in range(90, -91, -30)]
    rings += [hole_ring(edge + flat, -edge), ring(outline, edge + flat, -edge)]
    rings += [ring(outline, edge - edge * cos(radians(a)), edge * sin(radians(a))) for a in range(-90, 91, 30)]
    along = [0.]
    for a, b in zip(rings, rings[1:] + rings[:1]):
        along.append(along[-1] + sum(hypot(hypot(p[0] - q[0], p[1] - q[1]), p[2] - q[2]) for p, q in zip(a, b)) / n / UV_CM)
    return _skin(rings, along, 4 * EAR_HALF / UV_CM, True, False)


def _bail(z_cup, plane, face_in, face_out):
    """Wire handle in a vertical plane.  Each end runs straight out through the hole of an ear on the
    rim, clear above the bead, and is headed on the outside of the ear; it never meets the cup wall."""
    z0 = z_cup + HOLE_Z; top = z_cup + CUP_H + BAIL_RISE; yb = -(face_in - EAR_GAP); stop = face_out - HEAD_SEAT
    lean = (1., 0.)
    def miss(deg):
        a = radians(deg)
        by = yb + BAIL_BEND_R * sin(a); bz = z0 + BAIL_BEND_R * (1 - cos(a))
        ty = -BAIL_APEX_R * sin(a); tz = top - BAIL_APEX_R * (1 - cos(a))
        return (ty - by) * sin(a) - (tz - bz) * cos(a)
    lean_deg = _root(miss, 1, 89)
    path = _chain([((-stop, z0), (1, 0))],
                  _arc((yb, z0 + BAIL_BEND_R), BAIL_BEND_R, -90, -90 + lean_deg, 5),
                  _arc((0, top - BAIL_APEX_R), BAIL_APEX_R, 90 + lean_deg, 90 - lean_deg, 10),
                  _arc((-yb, z0 + BAIL_BEND_R), BAIL_BEND_R, 270 - lean_deg, 270, 5),
                  [((stop, z0), (1, 0))])
    return _join(_tube(path, plane, WIRE_R, 12, False, False), *_heads(plane, face_out, z0, lean, BAIL_HEAD))


def _hook(z_low, z_up):
    """S hook in the YZ plane; z_low and z_up are the centres of its two turns."""
    cross = degrees(asin((HOOK_LOW + HOOK_UP) / (z_up - z_low)))
    path = _chain(_arc((0, z_low), HOOK_LOW, 400, 270, 13), _arc((0, z_low), HOOK_LOW, 270, 180 - cross, 9),
                  _arc((0, z_up), HOOK_UP, -cross, 90, 10), _arc((0, z_up), HOOK_UP, 90, 220, 13))
    return _tube(path, 'YZ', HOOK_R, 16, False)


def _weight(z_top):
    body = _spline([(0, 0), (.28, .35), (.72, 1.15), (1.16, 2.05), (1.42, 2.85), (1.45, 3.3), (1.30, 3.8), (.95, 4.15), (.62, 4.36), (.45, 4.55), (.42, 4.75)], 3)
    body += [(.42, 4.90), (.40, 4.96), (.34, 5.0), (.22, 5.0), (0, 5.0)]
    return _revolve([(r, z * WEIGHT_H / 5.0) for r, z in body], False, 1, 1, z_top - WEIGHT_H, 40)


def _steel(b, key):
    """Take the palette stainless from make_material and finish it as real sheet metal: fully metallic,
    a tone darker (a pure mirror of a lit white floor otherwise washes out, while much darker reads
    as gunmetal against a grey studio floor), with fine directional brushing carried by a base-colour
    image.  The streaks run along U; the exporter keeps the `authored_m` coordinates, so they follow
    the spinning marks of the cups and the drawing direction of the wire.
    The pattern repeats every half tile both ways, which the exporter's seamless pass leaves untouched."""
    import hashlib
    import bpy
    import numpy as np
    mat = b.material(key)
    shader = next(node for node in mat.node_tree.nodes if node.type == 'BSDF_PRINCIPLED')
    if shader.inputs['Base Color'].is_linked: return key
    brushed = 'brushed' in key.lower()
    tone = [.83 * (12.92 * c if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055) for c in shader.inputs['Base Color'].default_value[:3]]
    depth = .060 if brushed else .038
    half = 512; rng = np.random.default_rng(int.from_bytes(hashlib.sha256(('445' + key).encode()).digest()[:4], 'big'))
    fine = rng.standard_normal(half)
    def mean(width):
        return sum(np.roll(fine, k) for k in range(-(width // 2), width // 2 + 1)) / width
    # Band-limited scratches about a millimetre apart: they resolve as brushing close up and
    # average to an even tone at a distance instead of gathering into broad bands.
    rows = mean(3) - mean(11); rows = rows / rows.std()
    # Each streak fades in and out a few times along its length, periodically.
    waves = rng.integers(1, 4, half); phase = rng.uniform(0, 2 * pi, half)
    drift = np.cos(2 * pi * np.outer(waves, (np.arange(half) + .5) / half) + phase[:, None])
    shade = np.tile(1 + depth * np.clip(rows[:, None] + .40 * drift, -2.4, 2.4), (2, 2))
    size = 2 * half; pixels = np.ones((size, size, 4), np.float32)
    pixels[:, :, :3] = np.clip(np.array(tone)[None, None, :] * shade[:, :, None], 0, 1)
    image = bpy.data.images.new('Texture_' + key, width=size, height=size, alpha=False)
    image.pixels.foreach_set(pixels.ravel()); image.pack()
    node = mat.node_tree.nodes.new('ShaderNodeTexImage'); node.image = image
    mat.node_tree.links.new(node.outputs['Color'], shader.inputs['Base Color'])
    shader.inputs['Metallic'].default_value = 1.0
    shader.inputs['Roughness'].default_value = .36 if brushed else .34   # satin: soft, not mirror-bright
    mat.diffuse_color = (*[((c + .055) / 1.055) ** 2.4 for c in tone], 1)
    return key


def _calibration(dims):
    """Inverse of the stored fit, so authored centimetres land exactly on the contract box."""
    scale = (1., 1., 1.); shift = (0., 0., 0.)
    try:
        ref = json.loads((Path(__file__).resolve().parent / 'contracts' / 'INT-B-445.json').read_bytes())['calibration']
        scale = tuple(ref['fit_scale']); shift = tuple(o * d / 100 for o, d in zip(ref['fit_offset_relative'], dims))
    except (OSError, KeyError, ValueError):
        pass
    height = dims[2]
    def raw(p):
        final = (p[0] / 100, p[1] / 100, (p[2] - height) / 100)
        return tuple((final[i] - shift[i]) / scale[i] for i in range(3))
    return raw


def layout(height, pitch):
    """Vertical stations in final centimetres.  Cup pitch is the contract value; what is left over
    lengthens the hook spine first and the tail link after that."""
    link = PIN_Z + PIN_R + WIRE_R - (CUP_H + BAIL_RISE - pitch - 2 * WIRE_R)
    head = BAIL_RISE - WIRE_R + HOOK_LOW + HOOK_SPINE + HOOK_UP
    tail = link - (PIN_Z + PIN_R + WIRE_R) - WIRE_R * 2 + 2 * EYE_R - .02 + WEIGHT_H
    count = max(1, int(floor((height - head - CUP_H - tail) / pitch + 1e-9)) + 1)
    spare = max(0., height - head - CUP_H - tail - (count - 1) * pitch)
    grow = min(spare, 4.) + .5 * max(0., spare - 4.)
    return dict(count=count, link=link, spine=HOOK_SPINE + grow, drop=spare - grow, rim=height - head - grow)


def build(n, b):
    width, depth, height = b.dims
    key = b.params.get('primary_material_ref') or b.layout.get('material', {}).get('proposed_default', 'satin_stainless')
    pitch = float(b.layout.get('detail', {}).get('default', 18.0))
    steel = _steel(b, key); raw = _calibration(b.dims)
    # The cups are drawn for an 11 cm rim; the ears and bail heads stand EAR_OUT beyond it and set the plan box.
    kx = (width / 2 - EAR_OUT) / 5.5; ky = (depth / 2 - EAR_OUT) / 5.5
    plan = layout(height, pitch)

    def emit(name, part):
        verts, faces, uvs = part
        ob = b.create(name, [raw(v) for v in verts], faces, steel, True, recalc=True)
        mesh = getattr(ob, 'data', None)
        if mesh is None: return ob
        # The glTF stage replaces box-projected UVs but keeps a layer of this name (metres).
        layer = mesh.uv_layers.new(name='authored_m').data
        for poly in mesh.polygons:
            source = faces[poly.index]; coords = uvs[poly.index]
            for corner in poly.loop_indices:
                vertex = mesh.loops[corner].vertex_index
                if vertex in source: layer[corner].uv = coords[source.index(vertex)]
        return ob

    cup = _Cup(); section = cup.section()
    grow = {'XZ': kx, 'YZ': ky}
    for j in range(plan['count']):
        base = plan['rim'] - CUP_H - j * pitch
        # Bail and link plane; cross pin plane.  The first bail spans X, square to the hook, so its ears
        # sit left and right where a front three-quarter view sees both.
        own, square = ('XZ', 'YZ') if j % 2 == 0 else ('YZ', 'XZ')
        emit(f'funnel_cup.{j + 1:02d}', _revolve(section, True, kx, ky, base, SEG))
        emit(f'cup_crosspin.{j + 1:02d}', _pin(square, cup.r_out(PIN_Z) * grow[square], base + PIN_Z, cup.lean_out(PIN_Z, grow[square])))
        face_in = (cup.rim[0] + RIM_BEAD) * grow[own] - EAR_SEAT
        for side, tag in ((-1, 'a'), (1, 'b')):
            emit(f'cup_rim_ear.{j + 1:02d}{tag}', _ear(own, side, face_in, base))
        emit(f'cup_bail_handle.{j + 1:02d}', _bail(base, own, face_in, face_in + EAR_T))
        hang = base + PIN_Z + PIN_R + WIRE_R
        last = j == plan['count'] - 1
        low = hang - plan['link'] - (plan['drop'] if last else 0)
        emit('tail_link' if last else f'interlinked_chain_link.{j + 1:02d}', _link(hang, low, own))
    # Drip end: a turned weight keeps the chain plumb; its eye is cast into the neck.
    eye = low + 2 * WIRE_R - EYE_R
    emit('tail_weight_eye', _tube(_arc((0, eye), EYE_R, 0, 360, 24), square, WIRE_R, 12, True))
    emit('drip_end_weight', _weight(eye - EYE_R + .02))
    # Eave end: the hook carries the first bail and hangs over a bar laid across the gutter outlet.
    turn = plan['rim'] + BAIL_RISE - WIRE_R - HOOK_R + HOOK_LOW
    emit('gutter_hook', _hook(turn, turn + plan['spine']))
    bar = turn + plan['spine'] + HOOK_UP - HOOK_R - BAR_R
    reach = .47 * width - BAR_R
    emit('gutter_outlet_hanger_bar', _tube([((-reach, bar), (1, 0)), ((reach, bar), (1, 0))], 'XZ', BAR_R, 16, False))
