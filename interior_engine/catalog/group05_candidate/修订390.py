"""顶角石膏线（空心背）：经典反曲线（cyma recta）冠顶线，背面两处贴合面，面层厚度 = finish_thickness_cm。

A sprung, hollow-backed crown cornice as cast in plaster / PU, 220 x 8 x 10 cm by default: a 220 cm
run along the wall-ceiling junction, projecting 8 cm from the wall at the ceiling and dropping 10 cm
down the wall.  Contract frame: X along the run, front = local -Y (the room), the wall plane is
y = +D/2 and the ceiling plane z = 0, the cornice hangs down to z = -H.

Cross-section (u = distance from the wall, v = distance below the ceiling):
  * ceiling land   a flat strip on the ceiling plane at the front (about 2 cm wide);
  * top fillet     a square vertical fillet against the ceiling, then a quirked half-round bead;
  * cyma recta     the main decorative face, a deep S-curve: a cove (concave) under the bead that
                   turns into an ovolo (convex) lower down, about 0.9 cm off the chord either way;
  * bottom         a small fillet, a quirked quarter-round and a short square fillet down to the
                   wall, ending in a 1 cm wide flat underside against the wall;
  * wall land      a flat strip on the wall plane (about 2.7 cm high);
  * hollow back    a flat back face at the spring angle joining the two lands, so the cornice is a
                   cast shell: its thinnest point (behind the deepest part of the cove) is exactly
                   finish_thickness_cm (1.4 cm), and the corner between wall and ceiling is an open
                   triangular void, as on a real hollow-backed plaster or PU crown.
Every exposed arris of the profile is rounded with a real 1 mm radius (inside corners 0.6 mm) and
both saw-cut ends carry a 0.6 mm chamfer, so no edge renders knife-sharp.  The long faces are
smooth-shaded; only true corners are marked sharp.

Construction: two closed manifold solids.  The cornice shell is one extrusion of the outline above
with flat, ear-clipped end caps (the ends are clean square cuts that show the hollow section; a
corner is cut from the length on site).  The bead under the top fillet is run separately and glued
on, as an applied bead on a built-up cornice: its flat back sits exactly on the flat seat cut for it
in the shell (opposite-facing contact, no overlap, no gap), and its round face flows tangentially
into the quirk below, so it reads as one cast profile.  Nothing interpenetrates.

Material: the contract slot 装饰线条 (proposed default ivory_plaster), the same warm-white matte
paint as before.  Geometry is authored in final centimetres and mapped back through the contract
calibration, so both the default fit and the calibrated fit used for edited parameters land exactly
on the contract box [-W/2, -D/2, -H] .. [W/2, D/2, 0].  width_cm / surface_length_cm set the run
length (the cornice and the outline share both ends), depth_cm the projection, height_cm the drop,
finish_thickness_cm the shell thickness (it moves the hollow back and so the land widths); fillets,
beads and bevels keep their real size.
"""
import json
import math
from pathlib import Path

# ---------------------------------------------------------------------------- profile constants (cm)
TOP_FILLET = 0.80        # square fillet against the ceiling
BEAD_SET = 0.45          # bead seat set back behind the fillet face
BEAD_R = 0.38            # applied half-round bead
QUIRK = 0.30             # quirk step under the bead
NECK = 0.35              # short fillet above the cove
OGEE_SHARE = 0.10        # cyma amplitude as a share of its chord
OGEE_STEPS = 40
BOTTOM_REACH = 0.22      # where the cyma ends, as a share of the projection D
LOW_FILLET = 0.30        # fillet under the cyma
LOW_QUIRK = 0.25
LOW_OVOLO = 0.50         # quarter-round above the wall
FOOT = 0.50              # square fillet down to the wall
ROUND_CONVEX = 0.10      # arris radius
ROUND_CONCAVE = 0.06     # inside-corner radius
END_CHAMFER = 0.06       # saw-cut ends
SHARP_DEG = 30.0         # longitudinal edges sharper than this stay sharp
MIN_LAND = 1.0           # lands never narrower than this


# ---------------------------------------------------------------------------- 2D helpers
def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def _norm(a):
    n = math.hypot(a[0], a[1])
    return (a[0] / n, a[1] / n)


def _cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def _area(poly):
    return .5 * sum(_cross(p, q) for p, q in zip(poly, poly[1:] + poly[:1]))


def arc(center, radius, a0, a1, steps):
    return [(center[0] + radius * math.cos(a0 + (a1 - a0) * k / steps),
             center[1] + radius * math.sin(a0 + (a1 - a0) * k / steps)) for k in range(steps + 1)]


def rounded(points, radii):
    """Replace each corner i with radius radii[i] > 0 by a tangent arc (closed polygon)."""
    n = len(points)
    out = []
    for i, p in enumerate(points):
        r = radii[i]
        if r <= 0:
            out.append(p)
            continue
        a, c = points[i - 1], points[(i + 1) % n]
        d1, d2 = _norm(_sub(p, a)), _norm(_sub(c, p))
        turn = math.atan2(_cross(d1, d2), d1[0] * d2[0] + d1[1] * d2[1])
        if abs(turn) < math.radians(2):
            out.append(p)
            continue
        tl = r * math.tan(abs(turn) / 2)
        lim = .45 * min(math.dist(a, p), math.dist(p, c))
        if tl > lim:
            tl = lim
            r = tl / math.tan(abs(turn) / 2)
        t1 = (p[0] - d1[0] * tl, p[1] - d1[1] * tl)
        side = 1 if turn > 0 else -1
        centre = (t1[0] - side * d1[1] * r, t1[1] + side * d1[0] * r)
        a0 = math.atan2(t1[1] - centre[1], t1[0] - centre[0])
        steps = max(2, math.ceil(math.degrees(abs(turn)) / 22.5))
        out.extend(arc(centre, r, a0, a0 + turn, steps))
    return out


def inset(poly, e):
    """Offset a CCW polygon inward by e (miter, limited)."""
    n = len(poly)
    out = []
    for i, p in enumerate(poly):
        a, c = poly[i - 1], poly[(i + 1) % n]
        d1, d2 = _norm(_sub(p, a)), _norm(_sub(c, p))
        n1, n2 = (-d1[1], d1[0]), (-d2[1], d2[0])          # left (inward) normals
        m = (n1[0] + n2[0], n1[1] + n2[1])
        ml = math.hypot(*m)
        if ml < 1e-9:
            m, ml = n1, 1.0
        m = (m[0] / ml, m[1] / ml)
        k = e / max(.35, m[0] * n1[0] + m[1] * n1[1])
        out.append((p[0] + m[0] * k, p[1] + m[1] * k))
    return out


def ear_clip(poly):
    """Triangulate a simple CCW polygon; returns CCW index triples."""
    idx = list(range(len(poly)))
    tris = []

    def inside(p, a, b, c):
        return (_cross(_sub(b, a), _sub(p, a)) > 1e-12 and _cross(_sub(c, b), _sub(p, b)) > 1e-12
                and _cross(_sub(a, c), _sub(p, c)) > 1e-12)

    guard = 0
    while len(idx) > 3 and guard < 100000:
        guard += 1
        best = None
        m = len(idx)
        for k in range(m):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % m]
            a, b, c = poly[i0], poly[i1], poly[i2]
            cr = _cross(_sub(b, a), _sub(c, b))
            if cr <= 1e-12:
                continue
            if any(inside(poly[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            # prefer the fattest ear (keeps caps free of slivers)
            la, lb, lc = math.dist(a, b), math.dist(b, c), math.dist(c, a)
            q = cr / max(1e-12, la * la + lb * lb + lc * lc)
            if best is None or q > best[0]:
                best = (q, k)
        if best is None:
            # numerically flat leftovers: take the most convex vertex
            k = max(range(m), key=lambda k: _cross(_sub(poly[idx[k]], poly[idx[k - 1]]),
                                                    _sub(poly[idx[(k + 1) % m]], poly[idx[k]])))
        else:
            k = best[1]
        tris.append((idx[k - 1], idx[k], idx[(k + 1) % m]))
        idx.pop(k)
    tris.append(tuple(idx))
    return tris


# ---------------------------------------------------------------------------- the section
def section(D, H, t):
    """Shell outline (CCW, u from wall, v below ceiling), the bead outline, and the back geometry."""
    f1, q, r = TOP_FILLET, BEAD_SET, BEAD_R
    A0 = (D, 0.0)
    A1 = (D, f1)
    A2 = (D - q, f1)                       # bead seat top (covered by the bead)
    A3 = (D - q, f1 + 2 * r)               # bead seat bottom
    A4 = (D - q - QUIRK, f1 + 2 * r)
    S = (D - q - QUIRK, f1 + 2 * r + NECK)
    ue = BOTTOM_REACH * D
    ve = H - FOOT - LOW_OVOLO - LOW_FILLET
    E = (ue, ve)
    chord = _sub(E, S)
    L = math.hypot(*chord)
    dch = (chord[0] / L, chord[1] / L)
    n_out = (dch[1], -dch[0])              # right normal: toward the room (+u, +v)
    if n_out[0] < 0:
        n_out = (-n_out[0], -n_out[1])
    A = OGEE_SHARE * L
    ogee = []
    for k in range(1, OGEE_STEPS):
        s = k / OGEE_STEPS
        off = -A * math.sin(2 * math.pi * s)          # cove (into the shell) above, ovolo below
        ogee.append((S[0] + chord[0] * s + n_out[0] * off, S[1] + chord[1] * s + n_out[1] * off))
    B1 = (ue, ve + LOW_FILLET)
    B2 = (ue - LOW_QUIRK, ve + LOW_FILLET)
    oc = (ue - LOW_QUIRK - LOW_OVOLO, ve + LOW_FILLET)
    ovolo = arc(oc, LOW_OVOLO, 0.0, math.pi / 2, 8)[1:-1]
    B3 = (oc[0], oc[1] + LOW_OVOLO)
    B4 = (oc[0], H)
    B5 = (0.0, H)
    # Hollow back: a flat at the spring angle (parallel to the cyma chord), placed so the thinnest
    # point of the shell is exactly t.
    front = [A0, A1, A2, A3, A4, S] + ogee + [E, B1, B2] + ovolo + [B3, B4]
    reach = min(p[0] * n_out[0] + p[1] * n_out[1] for p in front)
    back = reach - t
    uc = back / n_out[0]                   # back flat meets the ceiling
    vw = back / n_out[1]                   # back flat meets the wall
    uc = min(uc, D - MIN_LAND)
    vw = min(vw, H - MIN_LAND)
    BW = (0.0, vw)
    BC = (uc, 0.0)
    pts, rad = [], []

    def put(p, rr):
        pts.append(p)
        rad.append(rr)

    put(A0, ROUND_CONVEX); put(A1, ROUND_CONVEX); put(A2, 0.0); put(A3, 0.0)
    put(A4, ROUND_CONCAVE); put(S, ROUND_CONVEX)
    for p in ogee:
        put(p, 0.0)
    put(E, ROUND_CONCAVE); put(B1, ROUND_CONVEX); put(B2, ROUND_CONCAVE)
    for p in ovolo:
        put(p, 0.0)
    put(B3, ROUND_CONCAVE); put(B4, ROUND_CONVEX); put(B5, ROUND_CONVEX)
    put(BW, ROUND_CONVEX); put(BC, ROUND_CONVEX)
    shell = rounded(pts, rad)
    bead = arc((D - q, f1 + r), r, -math.pi / 2, math.pi / 2, 12)
    info = dict(uc=uc, vw=vw, ceiling_land=D - uc, wall_land=H - vw, amplitude=A, chord=L,
                min_thickness=min(p[0] * n_out[0] + p[1] * n_out[1] for p in front) - (uc * n_out[0]))
    return shell, bead, info


# ---------------------------------------------------------------------------- 3D extrusion
def extrude(outline, x0, x1, e):
    """Closed prism along X with chamfered ends.  outline: CCW list of (y, z).  Returns verts, faces,
    flat face indices and sharp edges (as vertex pairs)."""
    n = len(outline)
    cap = inset(outline, e)
    rings = [(cap, x0), (outline, x0 + e), (outline, x1 - e), (cap, x1)]
    verts = []
    for poly, x in rings:
        verts.extend((x, y, z) for y, z in poly)
    faces, flat = [], set()
    for ring in range(3):
        a, b = ring * n, (ring + 1) * n
        for i in range(n):
            j = (i + 1) % n
            if ring != 1:
                flat.add(len(faces))
            faces.append((a + i, a + j, b + j, b + i))
    tris = ear_clip(cap)
    for tri in tris:                                       # -X end: reversed
        flat.add(len(faces))
        faces.append((tri[2], tri[1], tri[0]))
    for tri in tris:                                       # +X end
        flat.add(len(faces))
        faces.append(tuple(3 * n + k for k in tri))
    sharp = set()
    for ring in range(4):
        base = ring * n
        for i in range(n):
            sharp.add(frozenset((base + i, base + (i + 1) % n)))
    for i in range(n):
        d1 = _norm(_sub(outline[i], outline[i - 1]))
        d2 = _norm(_sub(outline[(i + 1) % n], outline[i]))
        ang = math.degrees(abs(math.atan2(_cross(d1, d2), d1[0] * d2[0] + d1[1] * d2[1])))
        if ang > SHARP_DEG:
            sharp.add(frozenset((n + i, 2 * n + i)))
    return verts, faces, flat, sharp


def thickness_of(params, layout):
    t = params.get('finish_thickness_cm')
    if t is None:
        try:
            t = float(layout['detail']['default'])
        except Exception:
            t = 1.4
    return float(t)


def parts(w, d, h, t):
    """[(name, verts cm in the contract frame, faces, flat faces, sharp edges)], section info."""
    t = max(.6, min(t, .3 * min(d, h)))
    shell, bead, info = section(d, h, t)
    out = []
    for name, outline in (('crown.ogee.cornice', shell), ('ceiling.bead', bead)):
        yz = [(d / 2 - u, -v) for u, v in outline]       # 180 deg turn of (u, v): stays CCW
        if _area(yz) < 0:
            yz.reverse()
        verts, faces, flat, sharp = extrude(yz, -w / 2, w / 2, END_CHAMFER)
        out.append((name, verts, faces, flat, sharp))
    return out, info


# ---------------------------------------------------------------------------- build
def fit_of(n, dims):
    """Scale and shift (metres) that the runtime applies to this item when a parameter is edited."""
    ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
    return list(ref['fit_scale']), [r * v / 100 for r, v in zip(ref['fit_offset_relative'], dims)]


def build(n, b):
    w, d, h = [float(v) for v in b.dims]
    t = thickness_of(b.params, b.layout)
    scale, shift = fit_of(n, b.dims)
    to_m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    paint = b.layout['material']['proposed_default']
    built, _ = parts(w, d, h, t)
    for name, verts, faces, flat, sharp in built:
        ob = b.create(name, [to_m(v) for v in verts], faces, paint, True, recalc=False)
        me = ob.data
        for poly in me.polygons:
            poly.use_smooth = poly.index not in flat
        attr = me.attributes.get('sharp_edge') or me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE')
        attr.data.foreach_set('value', [frozenset((ed.vertices[0], ed.vertices[1])) in sharp for ed in me.edges])
        me.update()
