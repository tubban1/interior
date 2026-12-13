"""齐平过渡条（铝型材）：拉丝阳极氧化铝弧顶过渡条、两侧薄边收口、圆角端头、底面双卡槽，三颗沉头十字螺钉齐平埋入。

INT-B-415 threshold_transition / flush. One extruded aluminium transition strip, 92 x 7 x 0.8 cm by
default, laid across the joint between two floor finishes. Length along X, width along Y, height Z;
the underside stands on the floor at z = 0 and the contract box is [-W/2, -D/2, 0] .. [W/2, D/2, H].

Profile (one closed extruded section, a single solid):
  - top: ONE continuous, smooth crown. Height above the floor is
        z(y) = H - (H - toe) * (2.2 s^3 - 1.2 s^4),  s = |y| / (D/2),
    i.e. a nearly flat middle (the screw line, < 0.4 mm fall over the central 1 cm) that rolls
    smoothly into the two side ramps, which carry most of the fall over the outer ~2 cm (the
    contract detail 过渡斜边水平宽) at about 17-21 degrees. It is sampled densely (well under 2
    degrees between neighbouring facets) and smooth shaded, so it reads as one curve, not as flat
    bands (the review's faceting finding);
  - long edges: each ramp ends in a 0.7 mm toe whose nose is rounded (0.35 mm) and whose floor-side
    arris is rounded (0.3 mm), so the strip meets both floor finishes without a new step;
  - underside: flat bearing lands on the floor, with a central 14 x 2.5 mm screw channel along the
    whole length (its mouth arrises chamfered 0.3 mm) and two shallow 3.5 x 1 mm adhesive/keying
    grooves either side. The screw holes come out in the channel roof, so the screw shanks stand
    in the open channel on their way into the subfloor (the review's 'plain flat slab' and
    'screw tips poking through the underside' findings): seen from below the strip reads as an
    extruded profile with a fixing channel, not as a slab with stray tips.
Ends: the section is rounded off over 0.2 mm all round each sawn end (a lofted quarter round, not a
bevel modifier), with flat end faces; supporting rings keep the long smooth faces' normals exact.

Fixing: three countersunk cross-recess screws on the centre line (at 0 and +-0.39 W) sit in real
90-degree countersunk through holes, sized for a 4 mm (ST4.2-class) flooring screw: 9 mm
countersink, 4.5 mm through hole, 8.0 mm head (the review asked for a realistic 7-8 mm head; the
earlier 7.6 mm head read as a 4 mm dot in the 45 cm view). The heads (0.14 mm cylindrical margin,
0.06 mm top chamfer) sit 0.2 mm BELOW the crown, so nothing stands proud of the strip (the
review's placeholder-disc / trip-edge finding), and carry a tapered cross drive recess. Head and
countersink keep a 0.1 mm gap (no shared or crossing faces); the shank keeps 0.2 mm to the hole,
runs down through the channel and ends in a blunted gimlet point 0.15 mm above the floor plane
(the model cannot go below the contract box, so the part of the screw in the subfloor is not
modelled). The holes and recesses are built directly into the meshes
(stitched patches, no boolean), so every mesh is closed, consistently oriented and has no
coincident or coplanar faces.

Finish: original procedural brushed clear-anodised aluminium (or the dark anodised alternative of the
contract's material slot): one generated 512 px period tiled 2 x 2 into the 1024 px export tile, plus
a matching tangent normal map. The brushing runs ALONG the 92 cm length: fine single-row scratch
lines, medium and broad bands across the grain, a slow fade of each line along its length and
sparse longer bright/dark scratches; the normal map tilts across the grain only, which stretches the
highlights across the lines the way brushed metal does. An unconnected noise-scale probe sets the
export tile to 0.24 m (about 43 px per cm); the image repeats every half tile so the export's
seamless pass leaves it unchanged. Grain coordinates are authored (authored_m): U along the strip,
V the true arc length round the section, so the grain wraps continuously over crown, ramps and toes.
The screws are a plain satin stainless (clear) or black (dark) finish.

All lengths are centimetres in the finished frame and are mapped back through the contract
calibration, so the default fit and the calibrated fit used for edited parameters both land exactly on
the contract box. width_cm sets the length (screw positions follow it), depth_cm the section width
(the crown curve scales with it), height_cm the crown height; toe, roundings, grooves and screws keep
real size; primary_material_ref switches the anodised finish.
"""
import json
import math
from pathlib import Path

TAU = 2 * math.pi
AUTHORED_UV = 'authored_m'

# --------------------------------------------------------------------------- real sizes (cm)
TOE = 0.07            # height of the toe at each long edge
NOSE_R = 0.035        # rounding of the toe nose (toe face into ramp)
FOOT_R = 0.03         # rounding of the floor-side long arris
END_R = 0.02          # quarter-round on every sawn end arris
SUPPORT = 0.05        # supporting ring distance behind the end rounding
CROWN_A, CROWN_B = 2.2, -1.2   # crown fall g(s) = A s^3 + B s^4, g(1) = 1
CHAN_HW = 0.70        # underside screw channel half width at the floor (14 mm mouth)
CHAN_ROOF = 0.50      # channel half width at its roof (10 mm): splayed walls, a dovetail-free
                      # trapezoid that reads as a channel even in a flat-lit view from below
CHAN_D = 0.25         # screw channel depth (2.5 mm)
CHAN_CH = 0.03        # 0.3 mm chamfer on the channel mouth arrises
GROOVE_Y = 1.40       # underside groove centre lines
GROOVE_HW = 0.175     # groove half width at the mouth
GROOVE_SPLAY = 0.06   # groove walls lean in by this much over the groove depth
GROOVE_D = 0.10       # groove depth
PATCH = 0.60          # half size of the square top patch round each screw hole
CS_R = 0.45           # countersink radius at the (ideal) sharp rim
CS_ROUND = 0.08       # radius of the deburred rounding where the crown turns into the countersink
CS_ROUND_STEPS = 4
HOLE_R = 0.225        # through hole radius
HOLE_SEG = 40
HEAD_DROP = 0.020     # head top 0.2 mm below the crown
HEAD_GAP_R = 0.011    # radial clearance head cone / countersink cone (45 degrees)
HEAD_CH = 0.006       # 45-degree top chamfer on the head
HEAD_MARGIN = 0.014   # cylindrical margin under the chamfer
HEAD_R = CS_R - HEAD_GAP_R - HEAD_DROP - HEAD_CH - HEAD_MARGIN   # 0.399: an 8.0 mm head
HEAD_TOP_R = HEAD_R - HEAD_CH
SHANK_R = 0.205
SHANK_END = 0.015     # gimlet point stops this far above the floor plane
TIP_R = 0.045         # radius of the blunted gimlet point
TIP_L = 0.10          # length of the gimlet taper
HEAD_SEG = 40
RECESS_L, RECESS_W = 0.245, 0.064  # cross recess arm half length / half width at the head top (4.9 mm cross)
RECESS_D = 0.20
RECESS_TAPER = 0.33
SCREW_X = (-.39, 0.0, .39)          # fraction of the width
SCREW_TURN = (17.0, 52.0, 81.0)     # recess orientation per screw (degrees)

# --------------------------------------------------------------------------- finishes
TILE_M = 0.24          # export bake tile (noise-scale probe): 1024 px per 24 cm
PERIOD_PX = 512        # one period of the brushed image = half a tile
FINISH = {
    # screws: polished stainless (clear) / black oxide (dark): a different tone and a glossier
    # finish than the brushed strip, so the heads read as screws and not as empty holes
    'clear_anodized_aluminum': dict(srgb='c9cdce', rough=.30, screw='8f9396', screw_rough=.16),
    'dark_anodized_aluminum': dict(srgb='4a4e51', rough=.36, screw='1e2022', screw_rough=.24),
}


# --------------------------------------------------------------------------- section
def crown_z(y, a, h):
    s = min(abs(y) / a, 1.0)
    return h - (h - TOE) * (CROWN_A * s ** 3 + CROWN_B * s ** 4)


def crown_slope(a, h):
    """|dz/dy| at the long edge."""
    return (h - TOE) * (3 * CROWN_A + 4 * CROWN_B) / a


def profile(a, h, top_steps=28):
    """Closed section [(y, z)], counter-clockwise seen from +X, plus the indices of the top points
    inside the screw patch (in polygon order, i.e. descending y). The bottom centre segment is the
    closing edge n-1 -> 0."""
    gy, gw, gd = GROOVE_Y, GROOVE_HW, min(GROOVE_D, .2 * h)
    m = crown_slope(a, h)
    nrm = math.hypot(1.0, m)
    d2 = (-1.0 / nrm, m / nrm)                      # from the toe corner up the ramp
    alpha = math.acos(-m / nrm)                     # interior angle toe face / ramp
    t = NOSE_R / math.tan(alpha / 2)
    cy, cz = a - NOSE_R, TOE - t
    theta_e = math.atan2(1.0, m)
    c, cr, cd = CHAN_HW, CHAN_ROOF, CHAN_D
    k = CHAN_CH / cd                                 # chamfer: 0.3 mm up the splayed wall, 0.3 mm along the floor
    gs = GROOVE_SPLAY * gd / GROOVE_D
    half = [(cr, cd), (c - (c - cr) * k, CHAN_CH), (c + CHAN_CH, 0.0),
            (gy - gw, 0.0), (gy - gw + gs, gd), (gy + gw - gs, gd), (gy + gw, 0.0), (a - FOOT_R, 0.0)]
    for deg in (-60.0, -30.0):
        f = math.radians(deg)
        half.append((a - FOOT_R + FOOT_R * math.cos(f), FOOT_R + FOOT_R * math.sin(f)))
    half.append((a, FOOT_R))
    for k in range(5):                               # nose arc P1 .. P2
        th = theta_e * k / 4
        half.append((cy + NOSE_R * math.cos(th), cz + NOSE_R * math.sin(th)))
    y_end = half[-1][0]
    for k in range(top_steps - 1, 0, -1):            # ramp and crown, denser towards the edge
        y = PATCH + (y_end - PATCH) * (k / top_steps) ** 0.8
        half.append((y, crown_z(y, a, h)))
    half += [(PATCH, crown_z(PATCH, a, h)), (PATCH / 2, crown_z(PATCH / 2, a, h))]
    poly = half + [(0.0, h)] + [(-y, z) for y, z in reversed(half)]
    n = len(poly)
    top = [n // 2 - 2, n // 2 - 1, n // 2, n // 2 + 1, n // 2 + 2]
    assert [round(poly[i][0], 9) for i in top] == [PATCH, PATCH / 2, 0.0, -PATCH / 2, -PATCH], top
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1])) / 2
    assert area > 0, area
    return poly, top


def hole_rings(h):
    """Rings of the countersunk through hole, top to bottom: (radius, depth below h, crown weight).
    The 90-degree countersink is entered over a CS_ROUND deburred rounding (tangent to the crown and
    to the 45-degree cone), then runs down to the through hole, which ends in the channel roof."""
    t = CS_ROUND * math.tan(math.radians(22.5))
    out = []
    for k in range(CS_ROUND_STEPS + 1):
        phi = math.radians(45.0) * k / CS_ROUND_STEPS
        out.append((CS_R + t - CS_ROUND * math.sin(phi), CS_ROUND - CS_ROUND * math.cos(phi), 1 - k / CS_ROUND_STEPS))
    out.append((HOLE_R, CS_R - HOLE_R, 0.0))
    out.append((HOLE_R, h - CHAN_D, 0.0))
    return out


def inset(poly, dist):
    """Miter offset of the closed CCW polygon towards the inside of the solid."""
    if dist <= 0:
        return list(poly)
    n = len(poly)
    out = []
    for i in range(n):
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % n]
        e1 = (p1[0] - p0[0], p1[1] - p0[1])
        e2 = (p2[0] - p1[0], p2[1] - p1[1])
        l1, l2 = math.hypot(*e1), math.hypot(*e2)
        n1 = (-e1[1] / l1, e1[0] / l1)              # left of travel = inside (CCW)
        n2 = (-e2[1] / l2, e2[0] / l2)
        mx, my = n1[0] + n2[0], n1[1] + n2[1]
        ml = math.hypot(mx, my)
        mx, my = mx / ml, my / ml
        k = dist / max(mx * n1[0] + my * n1[1], .2)
        out.append((p1[0] + mx * k, p1[1] + my * k))
    return out


def arc_lengths(poly):
    n = len(poly)
    seg = [math.hypot(poly[(i + 1) % n][0] - poly[i][0], poly[(i + 1) % n][1] - poly[i][1]) for i in range(n)]
    start, acc = [], 0.0
    for s in seg:
        start.append(acc)
        acc += s
    return start, seg


def stitch(outer, inner, centre, pts):
    """Triangles (facing +Z, CCW from above) filling the ring between two CCW loops of vertex indices,
    both star-shaped about centre, merged by polar angle."""
    def ang(i):
        p = pts[i]
        return math.atan2(p[1] - centre[1], p[0] - centre[0])
    a0 = ang(outer[0])
    unwrap = lambda v: a0 + (v - a0) % TAU
    ao = [unwrap(ang(i)) for i in outer]
    ai = [unwrap(ang(i)) for i in inner]
    js = min(range(len(inner)), key=lambda j: ai[j])
    inner = inner[js:] + inner[:js]
    ai = ai[js:] + ai[:js]
    ao.append(ao[0] + TAU)
    ai.append(ai[0] + TAU)
    No, Ni = len(outer), len(inner)
    tris = []
    i = j = 0
    while i < No or j < Ni:
        if j == Ni or (i < No and ao[i + 1] <= ai[j + 1]):
            tris.append((outer[i % No], outer[(i + 1) % No], inner[j % Ni]))
            i += 1
        else:
            tris.append((outer[i % No], inner[(j + 1) % Ni], inner[j % Ni]))
            j += 1
    return tris


# --------------------------------------------------------------------------- strip mesh
def strip(w, d, h):
    """verts (cm), faces, per-face corner UVs (m), flat face indices, screw centres."""
    a = d / 2
    poly, top = profile(a, h)
    n = len(poly)
    start, seg = arc_lengths(poly)
    x0, x1 = -w / 2, w / 2
    holes = [f * w for f in SCREW_X]
    rings = []
    for deg in (0, 30, 60, 90):
        th = math.radians(deg)
        rings.append((x0 + END_R * (1 - math.cos(th)), END_R * (1 - math.sin(th)), None))
    rings.append((x0 + END_R + SUPPORT, 0.0, None))
    for xc in holes:
        rings += [(xc - PATCH, 0.0, ('A', xc)), (xc + PATCH, 0.0, ('B', xc))]
    rings.append((x1 - END_R - SUPPORT, 0.0, None))
    for deg in (90, 60, 30, 0):
        th = math.radians(deg)
        rings.append((x1 - END_R * (1 - math.cos(th)), END_R * (1 - math.sin(th)), None))
    xs = [r[0] for r in rings]
    assert all(q > p for p, q in zip(xs, xs[1:])), xs
    verts = []
    for x, ins, _ in rings:
        verts += [(x, y, z) for y, z in inset(poly, ins)]
    faces, uvs, flat = [], [], []
    top_ids = set(top)
    top_edges = {i for i in range(n) if i in top_ids and (i + 1) % n in top_ids}
    bottom_edge = n - 1
    s_top0 = start[top[2]]
    s_bot = start[n - 1] + poly[0][0]               # arc length at y = 0 on the bottom centre edge

    def side_uv(j, i, corner):
        r, p = corner
        s = start[i] + (seg[i] if p != i else 0.0)
        return (rings[r][0] / 100, s / 100)

    for j in range(len(rings) - 1):
        hole = rings[j][2] is not None and rings[j][2][0] == 'A'
        for i in range(n):
            i1 = (i + 1) % n
            if hole and (i in top_edges or i == bottom_edge):
                continue
            corners = [(j, i), (j, i1), (j + 1, i1), (j + 1, i)]
            faces.append(tuple(r * n + p for r, p in corners))
            uvs.append([side_uv(j, i, c) for c in corners])
    last = len(rings) - 1
    for f in (tuple(reversed(range(n))), tuple(range(last * n, last * n + n))):
        flat.append(len(faces))
        faces.append(f)
        uvs.append([(verts[k][1] / 100 + .31, verts[k][2] / 100 + .07) for k in f])

    def planar_top(k):
        return (verts[k][0] / 100, (s_top0 - verts[k][1]) / 100)

    def planar_bottom(k):
        return (verts[k][0] / 100, (s_bot + verts[k][1]) / 100)

    for j, (_, _, tag) in enumerate(rings):
        if tag is None or tag[0] != 'A':
            continue
        xc = tag[1]
        A, B = j * n, (j + 1) * n
        T = top
        outer = [B + i for i in reversed(T)] + [A + i for i in T]
        rings_h = []
        for r, dz, w in hole_rings(h):
            ring = []
            for k in range(HOLE_SEG):
                f = TAU * k / HOLE_SEG
                c, s = math.cos(f), math.sin(f)
                ring.append(len(verts))
                # w blends from the local crown (rim) to the ideal 45-degree countersink (cone)
                z = h - dz - w * (h - crown_z(r * s, a, h))
                verts.append((xc + r * c, r * s, z))
            rings_h.append(ring)
        rim, low = rings_h[0], rings_h[-1]
        for tri in stitch(outer, rim, (xc, 0.0), verts):
            faces.append(tri)
            uvs.append([planar_top(k) for k in tri])
        for up, dn in zip(rings_h, rings_h[1:]):
            for k in range(HOLE_SEG):
                k1 = (k + 1) % HOLE_SEG
                f = (up[k], up[k1], dn[k1], dn[k])
                faces.append(f)
                uvs.append([planar_top(q) for q in f])
        rect = [B + n - 1, B + 0, A + 0, A + n - 1]
        for tri in stitch(rect, low, (xc, 0.0), verts):
            f = tuple(reversed(tri))
            faces.append(f)
            uvs.append([planar_bottom(k) for k in f])
    return verts, faces, uvs, flat, holes


# --------------------------------------------------------------------------- screw mesh
def cross(L, wd, turn):
    c, s = math.cos(turn), math.sin(turn)
    pts = [(L, -wd), (L, wd), (wd, wd), (wd, L), (-wd, L), (-wd, wd), (-L, wd), (-L, -wd),
           (-wd, -wd), (-wd, -L), (wd, -L), (wd, -wd)]
    return [(x * c - y * s, x * s + y * c) for x, y in pts]


def screw(xc, h, turn_deg):
    """Countersunk cross-recess screw seated in the countersink at (xc, 0): verts (cm), faces."""
    zt = h - HEAD_DROP
    cone_c = CS_R - HEAD_GAP_R                       # head cone: r = cone_c - (h - z)
    zm = zt - HEAD_CH - HEAD_MARGIN
    lathe = [(HEAD_TOP_R, zt), (HEAD_R, zt - HEAD_CH), (HEAD_R, zm),
             (SHANK_R, h - (cone_c - SHANK_R)), (SHANK_R, SHANK_END + TIP_L), (TIP_R, SHANK_END)]
    assert abs(HEAD_R - (cone_c - (h - zm))) < 1e-9
    verts, faces = [], []
    rings = []
    for r, z in lathe:
        ring = []
        for k in range(HEAD_SEG):
            f = TAU * k / HEAD_SEG
            ring.append(len(verts))
            verts.append((xc + r * math.cos(f), r * math.sin(f), z))
        rings.append(ring)
    for up, dn in zip(rings, rings[1:]):
        for k in range(HEAD_SEG):
            k1 = (k + 1) % HEAD_SEG
            faces.append((up[k], dn[k], dn[k1], up[k1]))
    cap = len(faces)
    faces.append(tuple(reversed(rings[-1])))         # blunted point, facing down (flat shaded)
    turn = math.radians(turn_deg)
    top = []
    for x, y in cross(RECESS_L, RECESS_W, turn):
        top.append(len(verts))
        verts.append((xc + x, y, zt))
    bot = []
    for x, y in cross(RECESS_L * RECESS_TAPER, RECESS_W * RECESS_TAPER, turn):
        bot.append(len(verts))
        verts.append((xc + x, y, zt - RECESS_D))
    faces += stitch(rings[0], top, (xc, 0.0), verts)
    for k in range(12):
        k1 = (k + 1) % 12
        faces.append((top[k], top[k1], bot[k1], bot[k]))
    for q in ((0, 1, 2, 11), (2, 3, 4, 5), (5, 6, 7, 8), (8, 9, 10, 11), (11, 2, 5, 8)):
        faces.append(tuple(bot[i] for i in q))
    return verts, faces, [cap]


# --------------------------------------------------------------------------- mesh checks
def face_normal(verts, f):
    nx = ny = nz = 0.0
    for a, b in zip(f, f[1:] + f[:1]):
        p, q = verts[a], verts[b]
        nx += (p[1] - q[1]) * (p[2] + q[2])
        ny += (p[2] - q[2]) * (p[0] + q[0])
        nz += (p[0] - q[0]) * (p[1] + q[1])
    m = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return (nx / m, ny / m, nz / m)


def check_closed(faces):
    directed = set()
    for f in faces:
        f = list(f)
        for a, b in zip(f, f[1:] + f[:1]):
            assert (a, b) not in directed, ('edge used twice in one direction', a, b)
            directed.add((a, b))
    for a, b in directed:
        assert (b, a) in directed, ('open edge', a, b)


def signed_volume(verts, faces):
    vol = 0.0
    for f in faces:
        p0 = verts[f[0]]
        for i in range(1, len(f) - 1):
            p1, p2 = verts[f[i]], verts[f[i + 1]]
            vol += (p0[0] * (p1[1] * p2[2] - p1[2] * p2[1]) - p0[1] * (p1[0] * p2[2] - p1[2] * p2[0])
                    + p0[2] * (p1[0] * p2[1] - p1[1] * p2[0])) / 6.0
    return vol


def sharp_edges(verts, faces, limit_deg=35.0, flat=()):
    owners = {}
    for fi, f in enumerate(faces):
        f = list(f)
        for a, b in zip(f, f[1:] + f[:1]):
            owners.setdefault(frozenset((a, b)), []).append(fi)
    normals = [face_normal(verts, list(f)) for f in faces]
    lim = math.cos(math.radians(limit_deg))
    flat = set(flat)
    out = set()
    for e, fs in owners.items():
        if len(fs) == 2:
            n1, n2 = normals[fs[0]], normals[fs[1]]
            if fs[0] in flat or fs[1] in flat or n1[0] * n2[0] + n1[1] * n2[1] + n1[2] * n2[2] < lim:
                out.add(e)
    return out


# --------------------------------------------------------------------------- finishes
def _lin(c):
    return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4


def _hex_lin(hexcode):
    return [_lin(int(hexcode[i:i + 2], 16) / 255) for i in (0, 2, 4)]


def _periodic_1d(rng, n, kmax, slope):
    import numpy as np
    i = np.arange(n) / n
    out = np.zeros(n)
    for k in range(1, kmax + 1):
        out += k ** -slope * np.cos(TAU * k * i + rng.uniform(0, TAU))
    return (out - out.mean()) / out.std()


def brushed_maps(seed=415, n=PERIOD_PX):
    """One periodic n x n period of brushed metal: shade (n, n) around 1 and normal (n, n, 3).
    Rows are V (across the grain), columns U (along the grain)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    fine = rng.standard_normal(n)
    fine = (np.roll(fine, 1) + 2 * fine + np.roll(fine, -1)) / 4
    fine = (fine - fine.mean()) / fine.std()
    medium = _periodic_1d(rng, n, 56, .9)
    broad = _periodic_1d(rng, n, 5, .4)
    # each line fades in and out slowly along its length (periodic along U)
    knots = 6
    coarse = rng.standard_normal((n, knots))
    pos = np.arange(n) / n * knots
    k0 = np.floor(pos).astype(int) % knots
    k1 = (k0 + 1) % knots
    tt = pos - np.floor(pos)
    tt = .5 - .5 * np.cos(np.pi * tt)
    fade = coarse[:, k0] * (1 - tt)[None, :] + coarse[:, k1] * tt[None, :]
    fade = (np.roll(fade, 1, axis=0) + 2 * fade + np.roll(fade, -1, axis=0)) / 4
    lines = fine[:, None] * (1 + .45 * fade)

    def streaks(prob, length):
        hits = (rng.random((n, n)) < prob).astype(np.float64)
        acc = np.zeros_like(hits)
        for j in range(length):
            acc += np.roll(hits, j, axis=1) * math.sin(math.pi * (j + .5) / length)
        acc = (acc + .6 * np.roll(acc, 1, axis=0) + .6 * np.roll(acc, -1, axis=0)) / 2.2
        return np.minimum(acc, 1.0)
    bright = streaks(.0011, 110)
    dark = streaks(.0007, 170)
    speck = rng.standard_normal((n, n))
    speck = (speck + np.roll(speck, 1, axis=1) + np.roll(speck, 2, axis=1)) / 3
    shade = (1 + .060 * lines + .035 * medium[:, None] + .022 * broad[:, None]
             + .10 * bright - .09 * dark + .010 * speck)
    height = lines + .55 * medium[:, None] + 1.4 * bright - 1.2 * dark
    dv = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) / 2
    du = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) / 2
    k = .055 / dv.std()
    nrm = np.stack([-k * du, -k * dv, np.ones_like(du)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    return shade, nrm


def _principled(mat):
    return next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')


def strip_material(variant):
    import bpy
    import numpy as np
    name = 'threshold_brushed_' + variant
    if bpy.data.materials.get(name):
        return name
    spec = FINISH[variant]
    tint = np.array(_hex_lin(spec['srgb']))
    shade, nrm = brushed_maps()
    lin = np.clip(tint[None, None, :] * shade[:, :, None], 0, 1)
    srgb = np.where(lin <= .0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - .055)
    S = 2 * PERIOD_PX
    tex = np.ones((S, S, 4), np.float32)
    tex[:, :, :3] = np.tile(srgb, (2, 2, 1))
    img = bpy.data.images.new('Texture_' + name, width=S, height=S, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    tex[:, :, :3] = np.tile(nrm * .5 + .5, (2, 2, 1))
    bump = bpy.data.images.new('Relief_' + name, width=S, height=S, alpha=False, is_data=True)
    bump.colorspace_settings.name = 'Non-Color'
    bump.pixels.foreach_set(tex.ravel())
    bump.pack()
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = _principled(mat)
    # The export sizes its bake tile from the first noise node (tile = 300 / scale m); this
    # unconnected probe sets 0.24 m. It feeds nothing and is dropped when the material is rebuilt.
    probe = tree.nodes.new('ShaderNodeTexNoise')
    probe.inputs['Scale'].default_value = 300.0 / TILE_M
    colour = tree.nodes.new('ShaderNodeTexImage')
    colour.image = img
    colour.extension = 'REPEAT'
    tree.links.new(colour.outputs['Color'], shader.inputs['Base Color'])
    relief = tree.nodes.new('ShaderNodeTexImage')
    relief.image = bump
    relief.extension = 'REPEAT'
    nmap = tree.nodes.new('ShaderNodeNormalMap')
    nmap.inputs['Strength'].default_value = 1.0
    tree.links.new(relief.outputs['Color'], nmap.inputs['Color'])
    tree.links.new(nmap.outputs['Normal'], shader.inputs['Normal'])
    shader.inputs['Metallic'].default_value = 1.0
    shader.inputs['Roughness'].default_value = spec['rough']
    mat.diffuse_color = (*tint.tolist(), 1)
    mat.metallic = 1.0
    mat.roughness = spec['rough']
    return name


def screw_material(variant):
    import bpy
    name = 'threshold_screw_' + ('stainless' if variant.startswith('clear') else 'black')
    if bpy.data.materials.get(name):
        return name
    spec = FINISH[variant]
    lin = _hex_lin(spec['screw'])
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    p = _principled(mat)
    p.inputs['Base Color'].default_value = (*lin, 1)
    p.inputs['Metallic'].default_value = 1.0
    p.inputs['Roughness'].default_value = spec['screw_rough']
    mat.diffuse_color = (*lin, 1)
    mat.metallic = 1.0
    mat.roughness = spec['screw_rough']
    return name


# --------------------------------------------------------------------------- build
def fit_of(n, dims):
    """Scale and shift (metres) the runtime applies to this item when a parameter is edited."""
    ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
    return list(ref['fit_scale']), [r * v / 100 for r, v in zip(ref['fit_offset_relative'], dims)]


def _edge_attr(me, name, kind, values):
    attr = me.attributes.get(name) or me.attributes.new(name, kind, 'EDGE')
    attr.data.foreach_set('value', values)
    me.update()


def _triangulate_ngons(ob):
    tri = ob.modifiers.new('ngon_triangles', 'TRIANGULATE')
    tri.min_vertices = 5
    for attr, value in (('quad_method', 'BEAUTY'), ('ngon_method', 'BEAUTY')):
        if hasattr(tri, attr):
            setattr(tri, attr, value)


def _finish_mesh(ob, verts, faces, flat=()):
    me = ob.data
    sharp = sharp_edges(verts, faces, flat=flat)
    _edge_attr(me, 'sharp_edge', 'BOOLEAN',
               [frozenset((e.vertices[0], e.vertices[1])) in sharp for e in me.edges])
    for fi in flat:
        me.polygons[fi].use_smooth = False
    me.update()
    _triangulate_ngons(ob)


def build(n, b):
    W, D, H = [float(v) for v in b.dims]
    variant = str(b.params.get('primary_material_ref', 'clear_anodized_aluminum'))
    if variant not in FINISH:
        variant = 'clear_anodized_aluminum'
    scale, shift = fit_of(n, (W, D, H))
    raw = lambda q: tuple((q[k] / 100 - shift[k]) / scale[k] for k in range(3))
    alu = strip_material(variant)
    steel = screw_material(variant)
    verts, faces, uvs, flat, holes = strip(W, D, H)
    assert signed_volume(verts, faces) > 0
    ob = b.create('threshold.flush_transition_strip', [raw(v) for v in verts], faces, alu, True, recalc=False)
    me = ob.data
    layer = me.uv_layers.get(AUTHORED_UV) or me.uv_layers.new(name=AUTHORED_UV)
    for poly, corners in zip(me.polygons, uvs):
        assert poly.loop_total == len(corners)
        for li, uv in zip(poly.loop_indices, corners):
            layer.data[li].uv = uv
    _finish_mesh(ob, verts, faces, flat)
    for k, (xc, turn) in enumerate(zip(holes, SCREW_TURN)):
        sv, sf, sflat = screw(xc, H, turn)
        assert signed_volume(sv, sf) > 0
        so = b.create(f'countersunk_cross_screw.{k}', [raw(v) for v in sv], sf, steel, True, recalc=False)
        _finish_mesh(so, sv, sf, sflat)
