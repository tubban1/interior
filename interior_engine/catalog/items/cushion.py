"""Cushions: square, lumbar, round. Soft-body volume built as two parametric fabric panels sewn at a
shared seam (no box primitives): the panels bulge with a (1-u^2)(1-v^2)^0.4 fill profile, the sides
scallop inwards and the corners pull out into "ears" like a real zip cushion, the centre has a slight
hand-pressed dip, and low-amplitude seeded creases radiate from the corners. A piped welt cord runs
along the seam (edge stitching). The round cushion is tufted with a covered centre button.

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


def _panel_rect(W, H, T, dimple, pinch, crease, r, N=36):
    """Closed pillow surface (cm), local axes: x width, y height, z thickness. Returns verts, faces,
    ordered seam loop indices and seam outward directions."""
    ph = [r.uniform(0, 6.28) for _ in range(6)]
    V, F = [], []
    top = [[0] * (N + 1) for _ in range(N + 1)]
    bot = [[0] * (N + 1) for _ in range(N + 1)]
    for pass_ in (0, 1):
        for i in range(N + 1):
            for j in range(N + 1):
                u, v = _ease(-1 + 2 * i / N), _ease(-1 + 2 * j / N)
                edge = i in (0, N) or j in (0, N)
                if pass_ == 1 and edge:
                    bot[i][j] = top[i][j]
                    continue
                x = W / 2 * u * (1 - pinch * (1 - v * v))
                y = H / 2 * v * (1 - pinch * (1 - u * u) * W / max(W, H) * 1.4)
                # 2026-11-14 form QA r2 (thin wedge profile, ears pinched to points): quartic
                # fall-off keeps the fill out toward the sides and corners (a stuffed cushion, not
                # a pillow case) while the cover still closes at the seam.
                g = max(0.0, (1 - u ** 4) * (1 - v ** 4))
                h = T / 2 * g ** 0.32 * (1 - dimple * math.exp(-(u * u + v * v) / .16))
                # soft irregular fill + corner creases (tension lines towards the ears)
                h *= 1 + .05 * math.sin(2.3 * u + ph[0]) * math.sin(2.9 * v + ph[1])
                c = (abs(u) * abs(v)) ** 2.5
                ang = math.atan2(v, u)
                h -= crease * T * .07 * c * (.5 + .5 * math.sin(14 * ang + ph[2 + pass_]))
                # Keep a 0.8 mm loft off the seam: creases used to clamp interior points to 0, so front
                # and back panels coincided there (duplicate faces, flipped normals - QA 2026-11-11).
                h = max(h, 0.0 if edge else .08)
                z = h if pass_ == 0 else -h * .96
                idx = len(V); V.append((x, y, z))
                (top if pass_ == 0 else bot)[i][j] = idx
    for grid, flip in ((top, False), (bot, True)):
        for i in range(N):
            for j in range(N):
                q = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
                own = [k for k, c in enumerate(((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)))
                       if top[c[0]][c[1]] != bot[c[0]][c[1]]]
                if len(own) == 1:
                    # Seam corner (3 shared vertices): split through the own vertex, otherwise both
                    # panels triangulate to the same triangle (duplicate faces, QA 2026-11-11).
                    k = own[0]; q = q[k:] + q[:k]
                    for f in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                        F.append(tuple(reversed(f)) if flip else f)
                    continue
                F.append(tuple(reversed(q)) if flip else tuple(q))
    loop = [top[i][0] for i in range(N)] + [top[N][j] for j in range(N)] + \
           [top[i][N] for i in range(N, 0, -1)] + [top[0][j] for j in range(N, 0, -1)]
    return V, F, loop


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
    cover = mesh_object(o, "cover", posed[0], F, [p["fabric"]])
    _sharp_seam(cover, loop)
    if floor_slope:
        _split_folded(cover)
    if pv is not None:
        mat = p["fabric"] if p["piping"] == "self" else CONTRAST[p["fabric"]]
        mesh_object(o, "piping", posed[1], pf, [mat])
    return posed


def square(p):
    o = root("cushion_square")
    S = p["size"]
    body = _panel_rect(S, S, p["fill"], p["dimple"], .045, p["creases"], rng(p["seed"], 11))
    _build(o, body[:2], body[2], p, floor_slope=.35)
    set_dynamic(o, decor=decor_meta(o, "cushion", "rect", "surface", groups=0))
    return o


def lumbar(p):
    o = root("cushion_lumbar")
    body = _panel_rect(p["width"], p["height"], p["fill"], p["dimple"], .04, p["creases"], rng(p["seed"], 13))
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
    sp.update(common("linen_oat", 16, 9, 24))
    register("cushion", "square", square, sp, meta(45, 22, 44, "Square scatter cushion: filled two-panel cover, scalloped sides, corner ears, piped seam, centre dip."),
             rules, catalog_label_params=["size", "fill", "fabric"])

    lp = {"width": number("width", 55, 40, 80, "Cover width"), "height": number("height", 32, 25, 40, "Cover height")}
    lp.update(common("fabric_ochre", 13, 8, 20))
    register("cushion", "lumbar", lumbar, lp, meta(55, 18, 31, "Lumbar (oblong) cushion for the front row or a bed."),
             rules, catalog_label_params=["width", "height", "fabric"])

    rp = {"diameter": number("diameter", 40, 30, 55, "Cover diameter")}
    rp.update(common("velvet_rust", 13, 8, 20))
    rp["dimple"]["default"] = .28
    register("cushion", "round", round_, rp, meta(40, 16, 39, "Round tufted cushion with covered centre buttons and piped seam."),
             rules, catalog_label_params=["diameter", "fill", "fabric"])
