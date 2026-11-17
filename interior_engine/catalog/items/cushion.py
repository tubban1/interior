"""Cushions: square, lumbar, round. Square / lumbar (2026-11-17 r3) are one closed, smooth stuffed
body: a rounded-square plan with straight sides and full corners and a superellipse section (crowned
faces rolling over a full edge), a slight hand-pressed centre dip, slightly thinner corners and
low-amplitude seeded creases toward the corners; a piped welt cord runs along the seam. The round
cushion (two panels sewn at a shared seam) is tufted with a covered centre button.

Pose "upright" stands the cushion on its lower edge leaning back (as on a sofa seat, face toward -Y);
pose "flat" lays it on its back panel. Either way it is centred on x=y=0 and rests on z=0; the contact
edge is flattened by 1.2 cm to read as weight sitting on the seat.
"""
import math
from mathutils import Vector, Matrix
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import rng, mesh_object, decor_meta

FABRICS = ["linen_oat", "cotton_white", "fabric_clay", "sofa_fabric", "fabric_ochre", "fabric_ink", "velvet_rust"]
PIPING = ["self", "contrast", "none"]
CONTRAST = {"linen_oat": "fabric_ink", "cotton_white": "fabric_ink", "fabric_clay": "linen_oat", "sofa_fabric": "linen_oat",
            "fabric_ochre": "cotton_white", "fabric_ink": "linen_oat", "velvet_rust": "linen_oat"}


def _ease(s):
    """Uniform s in [-1, 1] -> denser samples near the seam, where curvature is highest."""
    return math.sin(s * math.pi / 2)


def _plan_outline(W, H, n=7.0, step=1.2):
    """Rounded-square plan of a stuffed cover (superellipse |x/a|^n + |y/b|^n = 1), CCW from +X,
    resampled by arc length (even spacing; a parametric superellipse bunches points at the
    corners). Returns [(x, y, s)] with s = arc fraction 0..1."""
    a, b = W / 2, H / 2
    dense = []
    for i in range(4096):
        t = 2 * math.pi * i / 4096
        c, s = math.cos(t), math.sin(t)
        dense.append((a * math.copysign(abs(c) ** (2 / n), c), b * math.copysign(abs(s) ** (2 / n), s)))
    seg = [math.dist(dense[i], dense[(i + 1) % 4096]) for i in range(4096)]
    total = sum(seg)
    K = max(96, 4 * int(round(total / step / 4)))
    out, i, acc = [], 0, 0.0
    for k in range(K):
        target = total * k / K
        while acc + seg[i] < target:
            acc += seg[i]; i += 1
        t = (target - acc) / seg[i]
        (x0, y0), (x1, y1) = dense[i], dense[(i + 1) % 4096]
        out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, k / K))
    return out


def _body_rect(W, H, T, dimple, crease, r, M=18, m=2.6):
    """2026-11-17 review r3 (square / lumbar: inflated balloon, pinched concave edges, opposed
    normals at the knife-edge seam): ONE closed, smooth stuffed body instead of two panels sewn at
    a zero-thickness knife edge. Plan = rounded square (full corners, straight sides, no scallop);
    section = superellipse (r^m + z^m = 1, m 2.6: flat-ish crowned faces rolling over a full
    edge to a vertical tangent at the seam). Each half is a height field over the plan
    (thickness only scales z), so the cover cannot fold: no opposed normals and no knife edge.
    Corners are a little thinner (fill settles away from the corners), the centre has the hand-
    pressed dip and light seeded tension creases run toward the corners.
    Local axes: x width, y height, z thickness. Returns verts, faces, seam (equator) loop."""
    ph = [r.uniform(0, 6.28) for _ in range(4)]
    ol = _plan_outline(W, H)
    K = len(ol)
    a, b = W / 2, H / 2
    c0 = 2 ** (-2 / 7.0)                       # |x/a||y/b| at the superellipse corner
    V, rings = [], []
    V.append((0.0, 0.0, T / 2 * (1 - dimple)))
    top_pole = 0
    for j in range(1, 2 * M):
        t = math.pi / 2 - math.pi * j / (2 * M)          # +pi/2 top .. -pi/2 bottom
        rr = abs(math.cos(t)) ** (2 / m)
        zf = math.copysign(abs(math.sin(t)) ** (2 / m), t) if j != M else 0.0
        ring = []
        for x0, y0, s in ol:
            cw = min(1.0, (abs(x0) / a * abs(y0) / b / c0) ** 3)
            f = 1 - dimple * math.exp(-rr * rr / .16)
            f *= 1 - .16 * cw * rr * rr                        # corners settle a little thinner
            f *= 1 + .03 * math.sin(2.3 * x0 / a * rr + ph[0]) * math.sin(2.9 * y0 / b * rr + ph[1])
            f *= 1 - crease * .045 * cw * rr ** 2 * (.5 + .5 * math.sin(2 * math.pi * 28 * s + ph[2 if zf >= 0 else 3]))
            z = T / 2 * zf * f
            if z < 0:
                z *= .96
            ring.append(len(V)); V.append((x0 * rr, y0 * rr, z))
        rings.append(ring)
    bot_pole = len(V); V.append((0.0, 0.0, -T / 2 * (1 - dimple) * .96))
    F = []
    first, last = rings[0], rings[-1]
    for k in range(K):
        k1 = (k + 1) % K
        F.append((top_pole, first[k], first[k1]))
        F.append((last[k1], last[k], bot_pole))
    for A, B in zip(rings, rings[1:]):
        for k in range(K):
            k1 = (k + 1) % K
            F.append((A[k1], A[k], B[k], B[k1]))
    return V, F, rings[M - 1]


def _panel_round(D, T, dimple, crease, r, M=22, K=64):
    ph = [r.uniform(0, 6.28) for _ in range(3)]
    V, F = [], []
    rings = {0: [], 1: []}
    for pass_ in (0, 1):
        pole = len(V); V.append((0, 0, (1 if pass_ == 0 else -.96) * T / 2 * (1 - dimple)))
        rows = [[pole]]
        for m in range(1, M + 1):
            s = math.sin(m / M * math.pi / 2)
            if pass_ == 1 and m == M:
                rows.append(rings[0][-1]); continue
            row = []
            for k in range(K):
                a = 2 * math.pi * k / K
                h = T / 2 * max(0.0, 1 - s * s) ** 0.4 * (1 - dimple * math.exp(-s * s / .05))
                # radial gathers pulled in by the tuft button
                h *= 1 + crease * .06 * math.sin(12 * a + ph[pass_]) * math.sin(math.pi * s) * (1 - s)
                rr = D / 2 * s * (1 + .012 * math.sin(3 * a + ph[2]))
                row.append(len(V)); V.append((rr * math.cos(a), rr * math.sin(a), h if pass_ == 0 else -h * .96))
            rows.append(row)
        rings[pass_] = rows
    for pass_, flip in ((0, False), (1, True)):
        rows = rings[pass_]
        for k in range(K):
            f = (rows[0][0], rows[1][k], rows[1][(k + 1) % K])
            F.append(tuple(reversed(f)) if flip else f)
        for a_, b_ in zip(rows[1:], rows[2:]):
            for k in range(K):
                f = (a_[k], b_[k], b_[(k + 1) % K], a_[(k + 1) % K])
                F.append(tuple(reversed(f)) if flip else f)
    return V, F, rings[0][-1]


def _resample_smooth(pts, step, passes=4):
    """Closed polyline -> evenly spaced points (about `step` cm apart), lightly smoothed.
    The rect seam loop is sampled densely near the corners (_ease) and turns 90 deg there; a tube
    swept along it folded through itself (inner side of each corner turned inside out: the opposed
    normals reported on square/lumbar, QA 2026-11-14). Even spacing >= the tube diameter plus a
    small corner radius keeps every ring of the cord ahead of the previous one."""
    n = len(pts)
    seg = [(pts[(i + 1) % n] - pts[i]).length for i in range(n)]
    total = sum(seg)
    m = max(24, int(total / step))
    out, i, acc = [], 0, 0.0
    for k in range(m):
        target = total * k / m
        while acc + seg[i] < target and i < n - 1:
            acc += seg[i]; i += 1
        t = 0.0 if seg[i] <= 1e-9 else (target - acc) / seg[i]
        out.append(pts[i].lerp(pts[(i + 1) % n], t))
    for _ in range(passes):
        out = [(out[k - 1] + out[k] * 2 + out[(k + 1) % m]) / 4 for k in range(m)]
    return out


def _piping(V_src, loop, radius, sides=8, even=False):
    """Closed welt cord along the seam loop (cm)."""
    pts = [Vector(V_src[i]) for i in loop]
    if even:
        pts = _resample_smooth(pts, max(.8, radius * 2.2))
    n = len(pts)
    V, F = [], []
    rings = []
    for i in range(n):
        t = (pts[(i + 1) % n] - pts[i - 1]).normalized()
        out = Vector((t.y, -t.x, 0)).normalized()
        if out.dot(Vector((pts[i].x, pts[i].y, 0))) < 0:
            out = -out
        up = Vector((0, 0, 1))
        c = pts[i] + out * radius * .55
        ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides
            p = c + (out * math.cos(a) + up * math.sin(a)) * radius
            ring.append(len(V)); V.append((p.x, p.y, p.z))
        rings.append(ring)
    for i in range(n):
        a_, b_ = rings[i], rings[(i + 1) % n]
        for k in range(sides):
            F.append((a_[k], b_[k], b_[(k + 1) % sides], a_[(k + 1) % sides]))
    return V, F


def _pose(parts, pose, lean_deg, sink=1.2, floor_slope=0.0):
    """Transform local (x, y face-height, z thickness) to item space and rest on z=0."""
    if pose == "upright":
        R = Matrix.Rotation(math.radians(-lean_deg), 3, "X") @ Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
    else:
        R = Matrix.Identity(3)
    out = []
    for V in parts:
        out.append([R @ Vector(p) for p in V])
    allp = [p for V in out for p in V]
    zmin = min(p.z for p in allp)
    cx = (min(p.x for p in allp) + max(p.x for p in allp)) / 2
    cy = (min(p.y for p in allp) + max(p.y for p in allp)) / 2
    s = sink if pose == "upright" else sink * .5
    def settle(t):
        # Contact flattening without folding faces: the former max(0, t) crushed the lowest band
        # onto z=0 and flipped tiny faces (opposed normals, QA 2026-11-11). Quadratic ease on
        # t in [-s, s] (f(-s)=0, f(s)=s, f'(s)=1) is monotonic, so orientation is preserved.
        if t >= s:
            return t
        u = (t + s) / (2 * s)
        if floor_slope:
            # 2026-11-16 batch1 QA (2 opposed corner normals at the bottom ear of square/lumbar):
            # the quadratic ease has zero slope at the contact line, crushing the lowest band of
            # the ear into slivers whose smooth normals fold back. Cubic ease with f(0)=0, f(1)=s,
            # f'(1)=1 and a non-zero contact slope `floor_slope` (monotonic for .1 <= k <= .5).
            k = floor_slope
            return 2 * s * (k * u + (.5 - 2 * k) * u * u + k * u ** 3)
        return (t + s) ** 2 / (4 * s)
    res = []
    for V in out:
        res.append([(p.x - cx, p.y - cy, settle(p.z - zmin - s)) for p in V])
    return res


def _sharp_seam(ob, loop):
    """Mark the sewn seam as a sharp edge: front and back panels meet at a knife edge, and
    averaging their opposite normals there produced flipped corner normals (QA 2026-11-11)."""
    me = ob.data
    seam = set(loop)
    attr = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
    for e in me.edges:
        if e.vertices[0] in seam and e.vertices[1] in seam:
            attr.data[e.index].value = True
    me.update()


def _split_folded(ob, passes=3):
    """2026-11-16 batch1 QA r2: a few sliver faces at the bottom ear of rect cushions still had a
    smooth corner normal pointing against the face (opposed normals). Mark those faces' edges
    sharp so their corners use the face's own normal; repeat because splitting can expose a
    neighbour. Geometry is untouched; only shading normals change."""
    me = ob.data
    attr = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
    for _ in range(passes):
        cn = me.corner_normals
        bad = [poly for poly in me.polygons
               if any(cn[li].vector.dot(poly.normal) < 0.05 for li in poly.loop_indices)]
        if not bad:
            return
        for poly in bad:
            for li in poly.loop_indices:
                attr.data[me.loops[li].edge_index].value = True
        me.update()


def _build(o, body, loop, p, pipe_r=.55, floor_slope=0.0):
    V, F = body
    parts = [V]
    pv = pf = None
    if p["piping"] != "none":
        # thicker, evenly swept welt cord so the piped edge reads (was a 3.8 mm knife edge)
        pv, pf = _piping(V, loop, pipe_r, sides=10, even=True)
        parts.append(pv)
    posed = _pose(parts, p["pose"], p["lean"], floor_slope=floor_slope)
    # the rect body is one smooth closed surface (no knife-edge seam to mark sharp)
    cover = mesh_object(o, "cover", posed[0], F, [p["fabric"]])
    if floor_slope:
        _split_folded(cover)
    if pv is not None:
        mat = p["fabric"] if p["piping"] == "self" else CONTRAST[p["fabric"]]
        mesh_object(o, "piping", posed[1], pf, [mat])
    return posed


def square(p):
    o = root("cushion_square")
    S = p["size"]
    body = _body_rect(S, S, p["fill"], p["dimple"], p["creases"], rng(p["seed"], 11))
    _build(o, body[:2], body[2], p, floor_slope=.35)
    set_dynamic(o, decor=decor_meta(o, "cushion", "rect", "surface", groups=0))
    return o


def lumbar(p):
    o = root("cushion_lumbar")
    body = _body_rect(p["width"], p["height"], p["fill"], p["dimple"], p["creases"], rng(p["seed"], 13))
    _build(o, body[:2], body[2], p, floor_slope=.35)
    set_dynamic(o, decor=decor_meta(o, "cushion", "rect", "surface", groups=0))
    return o


def round_(p):
    o = root("cushion_round")
    D, T = p["diameter"], p["fill"]
    V, F, loop = _panel_round(D, T, p["dimple"], p["creases"], rng(p["seed"], 17))
    parts = [V]
    pv, pf = (None, None)
    if p["piping"] != "none":
        pv, pf = _piping(V, loop, .38); parts.append(pv)
    # covered tuft buttons, front and back (small domes pressed into the dimple)
    bz = T / 2 * (1 - p["dimple"])
    BV, BF = [], []
    for sgn in (1, -1):
        base = len(BV)
        BV.append((0, 0, sgn * (bz + .55)))
        for m in range(1, 5):
            a = m / 4 * math.pi / 2
            for k in range(16):
                t = 2 * math.pi * k / 16
                BV.append((1.4 * math.sin(a) * math.cos(t), 1.4 * math.sin(a) * math.sin(t), sgn * (bz - .25 + .8 * math.cos(a))))
        for k in range(16):
            f = (base, base + 1 + k, base + 1 + (k + 1) % 16)
            BF.append(f if sgn > 0 else tuple(reversed(f)))
        for m in range(3):
            for k in range(16):
                a_, b_ = base + 1 + m * 16, base + 1 + (m + 1) * 16
                f = (a_ + k, b_ + k, b_ + (k + 1) % 16, a_ + (k + 1) % 16)
                BF.append(f if sgn > 0 else tuple(reversed(f)))
    parts.append(BV)
    posed = _pose(parts, p["pose"], p["lean"])
    _sharp_seam(mesh_object(o, "cover", posed[0], F, [p["fabric"]]), loop)
    if pv is not None:
        mesh_object(o, "piping", posed[1], pf, [p["fabric"] if p["piping"] == "self" else CONTRAST[p["fabric"]]])
    mesh_object(o, "button", posed[-1], BF, [CONTRAST[p["fabric"]] if p["piping"] == "contrast" else p["fabric"]])
    set_dynamic(o, decor=decor_meta(o, "cushion", "round", "surface", groups=0))
    return o


def install(register):
    seed = {"type": "integer", "default": 2, "minimum": 0, "maximum": 9999, "unit": "unitless",
            "description": "Variation seed for fill irregularity and crease phase (deterministic)"}
    common = lambda fabric, fill, lo, hi: {
        "fill": number("fill", fill, lo, hi, "Loft: centre thickness of the filled cushion"),
        "dimple": dict(number("dimple", .12, 0, .35, "Centre dip as a fraction of the thickness (hand-pressed look)"), unit="unitless"),
        "creases": dict(number("creases", 1.0, 0, 2.5, "Corner crease strength (0 = taut, 2.5 = slouchy)"), unit="unitless"),
        "fabric": choice(fabric, FABRICS, "Cover fabric from the shared material library"),
        "piping": choice("self", PIPING, "Welt cord on the seam: same fabric, contrast colour, or knife edge"),
        "pose": choice("upright", ["upright", "flat"], "upright: standing on its lower edge leaning back (on a sofa seat); flat: lying on its back panel"),
        "lean": dict(number("lean", 14, 0, 30, "Backward lean of the upright pose"), unit="degrees"),
        "seed": dict(seed)}
    rules = [{"relation": "on_top", "description": "On a sofa / armchair seat against the back (pose upright) or on a bed against the headboard; 2-5 per sofa, mixed sizes, larger behind smaller; the whole cushion set on one host counts as ONE decor group (metadata.decor.groups = 0 per cushion, count the set once)",
              "room_functions": ["living", "bedroom", "multi_use"]}]

    def meta(w, d, h, desc):
        return {"bbox_cm": {"min": [-w / 2, -d / 2, 0], "max": [w / 2, d / 2, h], "size": [w, d, h]},
                "mount": "surface", "clearance_cm": {"front": 5}, "support_surfaces": [], "role": "decor", "description": desc,
                "decor": {"category": "cushion", "footprint_cm": [w, d], "footprint_area_cm2": round(w * d, 1),
                          "footprint_shape": "rect", "groups": 0, "host_surface": "surface", "canopy_cm": [w, d]}}

    sp = {"size": number("size", 45, 35, 65, "Cover size (square, seam to seam)")}
    # 2026-11-17 review r3 (inflated balloon, ~21 cm deep): 15 cm loft (13.7 cm real cover
    # thickness) and a 10 deg lean. bbox below = measured default build (piping included).
    sp.update(common("linen_oat", 15, 9, 24))
    sp["lean"]["default"] = 10
    register("cushion", "square", square, sp, meta(46.7, 17.48, 44.8, "Square scatter cushion: one smooth stuffed cover with full rounded edges and corners, piped seam, centre dip."),
             rules, catalog_label_params=["size", "fill", "fabric"])

    lp = {"width": number("width", 55, 40, 80, "Cover width"), "height": number("height", 32, 25, 40, "Cover height")}
    lp.update(common("fabric_ochre", 12, 8, 20))
    lp["lean"]["default"] = 10
    register("cushion", "lumbar", lumbar, lp, meta(56.7, 13.56, 31.99, "Lumbar (oblong) cushion for the front row or a bed: smooth stuffed cover, full rounded edge, piped seam."),
             rules, catalog_label_params=["width", "height", "fabric"])

    rp = {"diameter": number("diameter", 40, 30, 55, "Cover diameter")}
    rp.update(common("velvet_rust", 13, 8, 20))
    rp["dimple"]["default"] = .28
    register("cushion", "round", round_, rp, meta(40, 16, 39, "Round tufted cushion with covered centre buttons and piped seam."),
             rules, catalog_label_params=["diameter", "fill", "fabric"])
