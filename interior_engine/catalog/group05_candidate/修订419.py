"""INT-B-419 汀步小径（踏石）：四块独立的天然劈面石踏步，坐在一条连续、边缘不规则的细砾石垫层带上，沿步行方向左右错落。

A stepping-stone garden path, 120 x 235 x 6 cm by default. Front = local -Y; the path is laid on a
host path bed (pave mount), the bedding bottom sits at z = 0 and the contract box is
[-W/2, -D/2, 0] .. [W/2, D/2, H].

Construction, as such paths are laid:
* ONE continuous strip of fine gravel for the whole path (not a collar round every stone and
  not an outline that follows the stones): a flat bottom on the host and a level top,
  height_cm - thickness_cm thick, that ends in a loose, convex gravel edge (5-7 cm wide, about
  30-40 degrees at the host, varying round the bed). Its outline is a broad, rounded strip whose
  sides wander in and out by up to about 7 cm on slow, irregular waves; where a stone would
  otherwise come closer than about 11 cm to the edge the strip swells out gently over 30-50 cm
  (a smooth envelope, no local knobs round single stones). Its outermost points are the
  contract box (width_cm and depth_cm). The gravel top undulates by about +-2 mm between the stones and is
  exactly level within 4.5 cm of every stone, so each stone rests on it along its whole foot
  line: no gap, no overlap, no coplanar contact faces (the stone undersides are very slightly
  dished, 1.8 mm, as split stones are).
* Four natural cleft stepping stones (about 62-68 cm across, 37-40 cm along the path) alternate
  left and right of the centre line at a pitch of about 58 cm, with clear gaps of about 18-22 cm
  between them, so every stone is its own landing point and a straight walking line lands on
  every stone. thickness_cm is the thickness of the thickest stone at its highest point (the
  others are 90.5-96.5 % of it), so their tops do not all lie in one plane. width_cm and depth_cm
  stretch the stone outlines and the walking line a little; relief, edges and bed edge keep their
  real size.
* Outlines are natural cleft shapes: an irregular 6-8 sided polygon per stone with tight
  (2-3 cm) rounded corners and slightly wavy edges, sampled densely, so there are no long
  straight facets and the stones read as split slabs, not pebbles.
* Each stone is ONE closed solid with natural, uneven detail rather than an extruded paver:
  - a cleft top with real relief: two or three broad split facets meeting in soft ridges and
    hollows, one or two low cleft steps (3-6 mm) running across the stone on wavy lines, broad
    undulations and finer ripples in many directions, an edge that rolls down slightly, and 4-7 shallow spalls
    (conchoidal chips 2-5 mm deep, 4-10 cm long) along the edge. The top of every stone spans
    about 1.6-2.0 cm (times thickness_cm / 4) from its highest point to its lowest edge, so the
    edge thickness visibly varies round each stone. All of this is geometry; the stone relief map
    holds only crystal-scale detail (a centimetre-scale bump in a periodic map shows as a grid).
  - irregular, battered split sides: the side leans out towards the foot by up to about 1.1 cm in
    some places, stands nearly vertical in others and is slightly undercut in a few, with a
    profile curvature that changes along the edge, and it wanders in and out by up to about 6 mm
    along the edge, with small split-face bumps (2 mm, 3-6 cm long) in the middle of its height
    (one continuous cleft face from foot to arris, no crease);
  - a small, uneven arris: a quarter round of about 2.5-6 mm that varies along the edge (larger
    where the side is battered), with 6-9 short worn chips.
  The top and the inner side rings are built from rings that move towards the stone centre (so
  they cannot fold over at a tight corner) and close on a small crown, so there are no flat
  triangle-fan caps with interpolated normals on visible faces.
* Review-scene note: the factory QA renders put their floor 2 mm below the model
  (render_reimport.py), so a thin dark line shows under the gravel edge where it rests on that
  floor; on the host path bed the gravel edge meets the ground.

Finishes (generated here as periodic images with matching normal maps; nothing is downloaded):
* Stone: a medium-grained granite in the primary_material_ref colour (gray_stone = mid grey,
  warm_stone = warm buff): crisp crystal cells of feldspar (light), quartz (grey, slightly cool),
  scattered black mica/hornblende flakes in loose clusters, occasional larger feldspar crystals,
  thin grain boundaries and a light weathering film. The normal map gives every crystal its own
  small facet tilt and recesses the dark flakes. Three tone variants (the contract colour, a
  slightly darker warmer one, a slightly lighter cooler one, each with its own crystal pattern and
  roughness) are spread over the four stones. One period is 12 cm over 512 px (about 43 px/cm),
  laid 2 x 2 in the exporter's 1024 px tile so its half-tile cross-fade changes nothing; every
  stone gets its own UV rotation and offset, and the sides are mapped along the edge and up the
  slant of the side.
* Bedding: rounded gravel of 5-8 mm with grit in a sand matrix (mostly cool grey, some buff, dark
  and pale pebbles, shaded gaps), a little darker than the stones so stone and bed read apart,
  with a pebble relief normal map; 20 cm over 512 px, projected from above with its own rotation.

All lengths are centimetres in the finished frame and are mapped back through the stored contract
calibration, so the default fit and the calibrated fit used for edited parameters both land exactly
on the contract box.
"""
import json
import math
from bisect import bisect_right
from pathlib import Path
from random import Random

TAU = 2 * math.pi
AUTHORED_UV = 'authored_m'   # exporter uses this layer (divided by its 0.25 m tile) instead of its projection
EXPORT_TILE = 0.25

# ------------------------------------------------------------------ layout (cm, at the 120 x 235 default)
DESIGN_W, DESIGN_D = 120.0, 235.0
# half width, half depth, squareness exponent, plan rotation (deg), outline seed, centre x.
# Along the path the end stones are placed so the bed (grown round them) just reaches the box and
# the middle ones divide the walking line evenly (+ Y_JITTER).
STONES = [
    (31.0, 17.0, 2.70, 6.0, 41901, -13.5),
    (29.5, 16.5, 3.00, -8.5, 41902, 14.0),
    (32.0, 16.5, 2.40, 3.5, 41903, -12.5),
    (30.0, 17.0, 2.85, -5.5, 41904, 14.5),
]
Y_JITTER = [0.0, -0.8, 0.6, 0.0]
STONE_T = [1.0, 0.93, 0.965, 0.905]  # stone thickness as a fraction of thickness_cm (stone 0 = thickness_cm)
TONE = [0, 1, 2, 0]                  # stone tone variant per stone
N = 160                              # outline points per stone ring

# ------------------------------------------------------------------ stone details (cm)
SIDE_S = (0.12, 0.34, 0.60, 0.84)    # side rings as fraction of the side height (one smooth profile)
SIDE_FINE = 0.22                     # small split-face bumps (zero at the foot and the arris)
SIDE_WANDER = 0.55                   # split-face in/out wander, correlated over the side height
BATTER_MEAN, BATTER_AMP = 0.45, 0.85  # foot sticks out by 0.4 +- 0.72 cm (battered .. slightly undercut)
ARRIS_MIN, ARRIS_VAR = 0.25, 0.22    # arris radius range along the edge (times a per-stone factor)
ARRIS_BATTER = 0.22                  # extra arris radius per cm of batter
CHIP = 0.45                          # extra arris radius in a worn chip
ARRIS_MAX = 1.0
ARRIS_STEPS = 4
RING1 = 0.30                         # first top ring inside the arris (along the edge normals)
TOP_D = (1.2, 2.5, 3.9, 5.4, 7.0, 8.7, 10.5, 12.4, 14.4, 16.5, 18.7, 20.9, 23.1, 25.3, 27.6, 29.9, 32.2, 34.6, 37.0, 39.5)
UNDER = (3.0, 0.10, 0.18)            # underside: ring inset, its rise, centre rise (a slight dish)

# ------------------------------------------------------------------ gravel bed (cm)
BED_N = 192          # outline points
BED_GROW = 11.0      # bed outline = stone outlines grown by this much (then smoothed, waved, fitted)
BED_FLOOR = 0.94     # the bed never narrows below this fraction of the box (rounded-rectangle strip)
BED_SQ = 3.2         # squareness of that strip outline
FEATHER = (6.0, 1.0)  # convex gravel edge width: mean +- variation (a gentler, angle-of-repose edge)
FLAT = 4.0           # gravel exactly level this far round every stone foot
BLEND = 6.0          # ... then blends into the undulation over this distance
UNDULATE = 0.20      # +- gravel undulation at a 2 cm bed
EDGE_E = (0.6, 1.5, 2.7, 4.2, 6.0, 8.0, 10.4, 13.0)  # rings near the bed edge (cm in from the edge)
BED_STEP = 3.0       # ring spacing further in

# ------------------------------------------------------------------ finishes
BED_NAME = 'fine_gravel_bedding'
BED_SRGB = '4f4c47'
BED_ROUGH = 0.92
STONE_PERIOD = 0.12  # m per 512 px period (about 43 px/cm)
BED_PERIOD = 0.20
HALF = 512
# Base stone colours chosen so the stones read mid grey / warm buff under the catalogue lighting;
# the enum keeps its grey / warm meaning. Tone variants: (name suffix, rgb factor, roughness).
STONE_SRGB = {'gray_stone': '605f59', 'warm_stone': '7b6d55'}
TONES = [('', (1.0, 1.0, 1.0), 0.66), ('_tone_b', (0.86, 0.845, 0.81), 0.71), ('_tone_c', (1.10, 1.11, 1.13), 0.62)]
MARK = 'int_b_419_finish_c13'


# ------------------------------------------------------------------ calibration
def calibration(n, dims):
    scale, shift = (1., 1., 1.), (0., 0., 0.)
    try:
        ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
        scale = tuple(ref['fit_scale'])
        shift = tuple(o * d / 100 for o, d in zip(ref['fit_offset_relative'], dims))
    except (OSError, KeyError, ValueError):
        pass
    return list(scale), list(shift)


# ------------------------------------------------------------------ 2D helpers
def _resample(dense, count):
    """Closed polyline -> count points, denser where the outline turns (corners)."""
    m = len(dense)
    seg = []
    for i in range(m):
        p0, p1, p2 = dense[i - 1], dense[i], dense[(i + 1) % m]
        ax, ay = p1[0] - p0[0], p1[1] - p0[1]
        bx, by = p2[0] - p1[0], p2[1] - p1[1]
        la, lb = math.hypot(ax, ay), math.hypot(bx, by)
        turn = abs(math.atan2(ax * by - ay * bx, ax * bx + ay * by))
        kappa = turn / max(.5 * (la + lb), 1e-9)
        seg.append(lb * (1 + 8.0 * kappa))
    total = sum(seg)
    out, acc, i = [], 0.0, 0
    for j in range(count):
        target = total * j / count
        while acc + seg[i] < target:
            acc += seg[i]
            i += 1
        f = (target - acc) / seg[i]
        p, q = dense[i], dense[(i + 1) % m]
        out.append((p[0] + f * (q[0] - p[0]), p[1] + f * (q[1] - p[1])))
    return out


def _hull(pts):
    pts = sorted(set(pts))
    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and ((out[-1][0] - out[-2][0]) * (p[1] - out[-2][1])
                                     - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(p)
        return out
    lower, upper = half(pts), half(reversed(pts))
    return lower[:-1] + upper[:-1]          # counter-clockwise


def _smooth_closed(pts, sigma_pts):
    """Gaussian smoothing of a closed, evenly spaced polyline (rounds the corners, keeps edges straight)."""
    m = len(pts)
    span = int(3 * sigma_pts)
    wts = [math.exp(-.5 * (k / sigma_pts) ** 2) for k in range(-span, span + 1)]
    tot = sum(wts)
    out = []
    for i in range(m):
        x = y = 0.0
        for k, wk in zip(range(-span, span + 1), wts):
            p = pts[(i + k) % m]
            x += wk * p[0]
            y += wk * p[1]
        out.append((x / tot, y / tot))
    return out


def _smooth_values(vals, sigma):
    m = len(vals)
    span = int(3 * sigma)
    wts = [math.exp(-.5 * (k / sigma) ** 2) for k in range(-span, span + 1)]
    tot = sum(wts)
    return [sum(wk * vals[(i + k) % m] for k, wk in zip(range(-span, span + 1), wts)) / tot for i in range(m)]


def inward_normals(pts):
    out = []
    n = len(pts)
    for j in range(n):
        p, q = pts[j - 1], pts[(j + 1) % n]
        tx, ty = q[0] - p[0], q[1] - p[1]
        m = math.hypot(tx, ty) or 1.0
        out.append((-ty / m, tx / m))
    return out


def offset(pts, nrm, inset):
    """Offset along the inward normals; inset is a number or one value per point."""
    if not isinstance(inset, (list, tuple)):
        inset = [inset] * len(pts)
    return [(x + d * nx, y + d * ny) for (x, y), (nx, ny), d in zip(pts, nrm, inset)]


def area_centroid(pts):
    a = cx = cy = 0.0
    for j in range(len(pts)):
        (x0, y0), (x1, y1) = pts[j - 1], pts[j]
        c = x0 * y1 - x1 * y0
        a += c
        cx += (x0 + x1) * c
        cy += (y0 + y1) * c
    if abs(a) < 1e-12:
        return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    return cx / (3 * a), cy / (3 * a)


def radial_inset(pts, c, dist):
    """Move every point towards c by dist (at most 85 % of its radius); keeps the angular order."""
    out = []
    for x, y in pts:
        vx, vy = x - c[0], y - c[1]
        r = math.hypot(vx, vy) or 1e-9
        s = max(r - dist, .15 * r) / r
        out.append((c[0] + vx * s, c[1] + vy * s))
    return out


def _cum(pts):
    s = [0.0]
    for j in range(len(pts)):
        p, q = pts[j], pts[(j + 1) % len(pts)]
        s.append(s[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    return s


def _edge_field(rng, u, freqs, amp):
    """Smooth periodic field along the outline (u = arc fraction 0..1), values about -amp..amp."""
    terms = [(rng.randint(lo, hi), rng.uniform(.5, 1.0), rng.uniform(0, TAU)) for lo, hi in freqs]
    tot = sum(a for _, a, _ in terms)
    return [amp * sum(a * math.sin(TAU * k * x + ph) for k, a, ph in terms) / tot for x in u]


def _smoothstep(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _seg_dist2(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    t = 0.0 if l2 <= 0 else min(1.0, max(0.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    qx, qy = ax + t * dx - px, ay + t * dy - py
    return qx * qx + qy * qy


def _inside(px, py, poly):
    c = False
    n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i - 1], poly[i]
        if (y0 > py) != (y1 > py) and px < x0 + (py - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


# ------------------------------------------------------------------ outlines
def outline(spec, sx, sy):
    """Counter-clockwise cleft-stone outline about (0, 0), in finished cm: an irregular polygon
    (6-8 sides) with well rounded corners and slightly wavy edges."""
    a, b, ex, rot, seed = spec[:5]
    rng = Random(seed)
    k = rng.choice((6, 7, 7, 8))
    base = rng.uniform(0, TAU)
    corners = []
    for i in range(k):
        th = base + TAU * (i + rng.uniform(-.27, .27)) / k
        c, s = math.cos(th), math.sin(th)
        r = 1.07 * (abs(c / a) ** ex + abs(s / b) ** ex) ** (-1 / ex) * rng.uniform(.97, 1.05)
        corners.append((r * c, r * s))
    poly = _hull(corners)
    step = .25
    dense = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        n = max(1, int(math.hypot(q[0] - p[0], q[1] - p[1]) / step))
        dense += [(p[0] + (q[0] - p[0]) * j / n, p[1] + (q[1] - p[1]) * j / n) for j in range(n)]
    dense = _smooth_closed(dense, rng.uniform(2.2, 3.2) / step)
    length = _cum(dense)[-1]
    waves = [(rng.randint(3, 5), rng.uniform(.35, .6), rng.uniform(0, TAU))]
    waves += [(rng.randint(9, 16), rng.uniform(.12, .22), rng.uniform(0, TAU)) for _ in range(2)]
    nrm = inward_normals(dense)
    acc, wavy = 0.0, []
    for j, (p, nv) in enumerate(zip(dense, nrm)):
        if j:
            acc += math.hypot(p[0] - dense[j - 1][0], p[1] - dense[j - 1][1])
        off = sum(am * math.sin(TAU * kk * acc / length + ph) for kk, am, ph in waves)
        wavy.append((p[0] + off * nv[0], p[1] + off * nv[1]))
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    placed = [((x * cr - y * sr) * sx, (x * sr + y * cr) * sy) for x, y in wavy]
    return _resample(placed, N)


# ------------------------------------------------------------------ mesh helpers
def sweep(rings):
    """Closed solid from rings [(points, z or [z per point])]; a ring of one point is a pole.
    Returns verts, faces and per face [(ring, step)] per corner (step unwrapped 0..N)."""
    verts, idx = [], []
    for pts, z in rings:
        ids = []
        for j, (x, y) in enumerate(pts):
            ids.append(len(verts))
            verts.append((x, y, z[j] if isinstance(z, (list, tuple)) else z))
        idx.append(ids)
    faces, meta = [], []
    for i in range(len(idx) - 1):
        a, b = idx[i], idx[i + 1]
        n = max(len(a), len(b))
        for j in range(n):
            k = (j + 1) % n
            corners = [(i, a[j % len(a)], j), (i, a[k % len(a)], j + 1),
                       (i + 1, b[k % len(b)], j + 1), (i + 1, b[j % len(b)], j)]
            seen, face, info = set(), [], []
            for ring, v, step in corners:
                if v in seen:
                    continue
                seen.add(v)
                face.append(v)
                info.append((ring, step))
            if len(face) >= 3:
                faces.append(tuple(face))
                meta.append(info)
    return verts, faces, meta


def face_normal(verts, f):
    nx = ny = nz = 0.0
    f = list(f)
    for a, b in zip(f, f[1:] + f[:1]):
        p, q = verts[a], verts[b]
        nx += (p[1] - q[1]) * (p[2] + q[2])
        ny += (p[2] - q[2]) * (p[0] + q[0])
        nz += (p[0] - q[0]) * (p[1] + q[1])
    m = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return (nx / m, ny / m, nz / m)


def sharp_edges(verts, faces, limit_deg=35.0):
    owners = {}
    for fi, f in enumerate(faces):
        f = list(f)
        for a, b in zip(f, f[1:] + f[:1]):
            owners.setdefault(frozenset((a, b)), []).append(fi)
    normals = [face_normal(verts, f) for f in faces]
    lim = math.cos(math.radians(limit_deg))
    out = set()
    for e, fs in owners.items():
        if len(fs) == 2:
            n1, n2 = normals[fs[0]], normals[fs[1]]
            if n1[0] * n2[0] + n1[1] * n2[1] + n1[2] * n2[2] < lim:
                out.add(e)
    return out


# ------------------------------------------------------------------ stone
def stone_part(o, foot_z, tk, seed, ts):
    """One stepping stone about its outline o whose foot rests at foot_z and whose highest point is
    foot_z + tk. ts = thickness_cm / 4 scales the top relief. Returns verts, faces, meta, the
    outline arc table, the foot ring, the per-vertex slant distance up the side (for the UVs) and
    the ring index range of the side (foot .. arris)."""
    rng = Random(seed * 7 + 3)
    m = len(o)
    arc = _cum(o)
    length = arc[-1]
    u = [arc[j] / length for j in range(m)]
    nrm = inward_normals(o)
    c0 = area_centroid(o)
    ax = max(abs(p[0] - c0[0]) for p in o)
    ay = max(abs(p[1] - c0[1]) for p in o)

    # Split-face side: wander (shared over the height + a part that drifts from foot to arris) and
    # a batter that changes along the edge (leaning out, near vertical, slightly undercut).
    common = _edge_field(rng, u, [(4, 8), (9, 15), (17, 26)], SIDE_WANDER)
    fine = _edge_field(rng, u, [(30, 44), (45, 62)], SIDE_FINE)
    low_f = _edge_field(rng, u, [(6, 11), (13, 22), (25, 40)], SIDE_WANDER)
    high_f = _edge_field(rng, u, [(6, 11), (13, 22), (25, 40)], SIDE_WANDER)

    def wv(s):
        return [.62 * c + .38 * ((1 - s) * a_ + s * b_) + f_ * math.sin(math.pi * min(1.0, 1.15 * s)) ** .5
                for c, a_, b_, f_ in zip(common, low_f, high_f, fine)]

    bat = [BATTER_MEAN + BATTER_AMP * v for v in _edge_field(rng, u, [(2, 4), (5, 9)], 1.0)]
    pexp = [1.3 + .35 * v for v in _edge_field(rng, u, [(3, 6)], 1.0)]

    base_c = _edge_field(rng, u, [(3, 6), (8, 14)], 1.0)
    a_scale = rng.uniform(.85, 1.2)
    arris = [(ARRIS_MIN + ARRIS_VAR * (.5 + .5 * v)) * a_scale + ARRIS_BATTER * max(b_, 0.0)
             for v, b_ in zip(base_c, bat)]
    for _ in range(rng.randint(6, 9)):
        uc, wc = rng.random(), rng.uniform(.8, 2.4) / length
        amp = CHIP * rng.uniform(.6, 1.0)
        for j in range(m):
            d = abs(u[j] - uc)
            d = min(d, 1 - d)
            arris[j] += amp * math.exp(-.5 * (d / wc) ** 2)
    arris = [min(a_, ARRIS_MAX) for a_ in arris]

    # ---- top rings: the arris line, one ring along the normals, then rings towards the centre.
    w_top = wv(1.0)
    edge_in = [w_top[j] + arris[j] for j in range(m)]
    edge0 = offset(o, nrm, edge_in)
    cx, cy = area_centroid(edge0)
    rad = [math.hypot(x - cx, y - cy) for x, y in edge0]
    top_rings = [edge0, offset(o, nrm, [e + RING1 for e in edge_in])]
    top_e = [[0.0] * m, [RING1] * m]
    kn = len(TOP_D)
    for i, dist in enumerate(TOP_D):
        kap = .07 + (.95 - .07) * i / (kn - 1)
        pts, es = [], []
        for j, (x, y) in enumerate(edge0):
            dd = min(dist, kap * rad[j])
            s = 1 - dd / rad[j]
            pts.append((cx + (x - cx) * s, cy + (y - cy) * s))
            es.append(dd)
        top_rings.append(pts)
        top_e.append(es)

    # ---- cleft top relief (cm), different on every stone.
    def plane():
        ang = rng.uniform(0, TAU)
        g = rng.uniform(.012, .024)
        qx = c0[0] + rng.uniform(-.45, .45) * ax
        qy = c0[1] + rng.uniform(-.45, .45) * ay
        gx, gy = g * math.cos(ang), g * math.sin(ang)
        return lambda x, y: gx * (x - qx) + gy * (y - qy)
    facets = [plane() for _ in range(3)]
    ksoft = .30

    def smax(a_, b_):
        mx = max(a_, b_)
        return mx + ksoft * math.log(math.exp((a_ - mx) / ksoft) + math.exp((b_ - mx) / ksoft))

    def smin(a_, b_):
        return -smax(-a_, -b_)

    crown = rng.uniform(.15, .30)
    steps = []
    for _ in range(rng.choice((1, 2, 2))):
        ang = rng.uniform(0, TAU)
        nx_, ny_ = math.cos(ang), math.sin(ang)
        qx = c0[0] + rng.uniform(-.35, .35) * ax
        qy = c0[1] + rng.uniform(-.35, .35) * ay
        steps.append((nx_, ny_, qx, qy, rng.uniform(1.5, 3.0), TAU / rng.uniform(18, 30), rng.uniform(0, TAU),
                      rng.uniform(.50, .80) * rng.choice((-1, 1))))
    waves = []
    for lo, hi, alo, ahi in ((16.0, 34.0, .07, .12), (16.0, 34.0, .07, .12), (16.0, 34.0, .07, .12), (16.0, 34.0, .07, .12),
                             (7.0, 12.0, .025, .04), (7.0, 12.0, .025, .04), (7.0, 12.0, .025, .04),
                             (7.0, 12.0, .025, .04), (7.0, 12.0, .025, .04)):
        ang = rng.uniform(0, TAU)
        lam = rng.uniform(lo, hi)
        waves.append((math.cos(ang) * TAU / lam, math.sin(ang) * TAU / lam, rng.uniform(0, TAU), rng.uniform(alo, ahi)))
    roll = [.12 + .10 * (.5 + .5 * v) for v in _edge_field(rng, u, [(2, 5), (6, 10)], 1.0)]
    spalls = []
    for _ in range(rng.randint(4, 7)):
        spalls.append((rng.random() * length, rng.uniform(2.0, 5.0), rng.uniform(1.5, 3.5), rng.uniform(.20, .45)))

    def relief(x, y, e, j):
        r2 = ((x - c0[0]) / ax) ** 2 + ((y - c0[1]) / ay) ** 2
        z = crown * (1 - r2)
        z += smin(smax(facets[0](x, y), facets[1](x, y)), facets[2](x, y) + .25)
        for nx_, ny_, qx, qy, aw, kw, ph, hs in steps:
            along = -(x - qx) * ny_ + (y - qy) * nx_
            sd = (x - qx) * nx_ + (y - qy) * ny_ + aw * math.sin(kw * along + ph)
            z += hs * (.5 + .5 * math.tanh(sd / 1.1))
        z += sum(am * math.sin(kx * x + ky * y + ph) for kx, ky, ph, am in waves)
        z -= roll[j] * math.exp(-e / 2.2)
        s_here = arc[j]
        for sc, wc, reach, depth in spalls:
            d = abs(s_here - sc)
            d = min(d, length - d)
            z -= depth * math.exp(-.5 * (d / wc) ** 2) * math.exp(-(e / reach) ** 2)
        return z

    raw = [[relief(x, y, e, j) for j, ((x, y), e) in enumerate(zip(ring, es))] for ring, es in zip(top_rings, top_e)]
    pole_raw = relief(cx, cy, 99.0, 0)
    hi_ = max(max(max(r) for r in raw), pole_raw)
    lo_ = min(min(min(r) for r in raw), pole_raw)
    span = rng.uniform(1.6, 2.0) * ts          # highest point .. lowest edge of this stone
    k_rel = span / max(hi_ - lo_, 1e-6)
    zt = foot_z + tk - hi_ * k_rel                 # top relief z = zt + k_rel * raw
    top_z = [[zt + k_rel * v for v in r] for r in raw]
    pole_z = zt + k_rel * pole_raw
    z_edge = top_z[0]

    # ---- rings: underside dish, foot, side, arris, top, crown.
    foot_in = [w - b_ for w, b_ in zip(wv(0.0), bat)]
    foot = offset(o, nrm, foot_in)
    fc = area_centroid(foot)
    rings = [([fc], foot_z + UNDER[2]), (radial_inset(foot, fc, UNDER[0]), foot_z + UNDER[1]), (foot, foot_z)]
    for s in SIDE_S:
        zs = [foot_z + s * (z_edge[j] - arris[j] - foot_z) for j in range(m)]
        ins = [w - bat[j] * (1 - s) ** pexp[j] for j, w in enumerate(wv(s))]
        rings.append((offset(o, nrm, ins), zs))
    for k in range(ARRIS_STEPS):
        ang = math.pi / 2 * k / ARRIS_STEPS
        ins = [w_top[j] + arris[j] * (1 - math.cos(ang)) for j in range(m)]
        zs = [z_edge[j] - arris[j] + arris[j] * math.sin(ang) for j in range(m)]
        rings.append((offset(o, nrm, ins), zs))
    side_lo = 2
    side_hi = len(rings)               # = index of edge0 (the first top ring)
    for ring, zs in zip(top_rings, top_z):
        rings.append((ring, zs))
    rings.append(([(cx, cy)], pole_z))
    # Slant distance up the side from the foot, per side ring and point (unstretched side UVs).
    slant = {side_lo: [0.0] * m}
    for i in range(side_lo + 1, side_hi + 1):
        (pa, za), (pb, zb) = rings[i - 1], rings[i]
        za = za if isinstance(za, (list, tuple)) else [za] * m
        zb = zb if isinstance(zb, (list, tuple)) else [zb] * m
        slant[i] = [slant[i - 1][j] + math.sqrt((pb[j][0] - pa[j][0]) ** 2 + (pb[j][1] - pa[j][1]) ** 2 + (zb[j] - za[j]) ** 2)
                    for j in range(m)]
    verts, faces, meta = sweep(rings)
    return dict(verts=verts, faces=faces, meta=meta, arc=arc, foot=foot, slant=slant,
                side=(side_lo, side_hi), rings=rings)


# ------------------------------------------------------------------ gravel bed
def bed_outline(points, w, d):
    """Star-shaped (about the origin) bed outline that holds every given point, smoothed, waved
    and fitted so its outermost points are exactly the contract box."""
    nb = 720
    req = [0.0] * nb
    for x, y in points:
        b = int((math.atan2(y, x) % TAU) / TAU * nb) % nb
        r = math.hypot(x, y)
        for db in range(-3, 4):
            if req[(b + db) % nb] < r:
                req[(b + db) % nb] = r
    a_, b_ = w / 2, d / 2
    th = [TAU * (i + .5) / nb for i in range(nb)]
    raw = [max(req[i], BED_FLOOR * (abs(math.cos(t) / a_) ** BED_SQ + abs(math.sin(t) / b_) ** BED_SQ) ** (-1 / BED_SQ))
           for i, t in enumerate(th)]
    # A broad, smooth envelope: the strip only swells gently (over 20-40 cm) where a stone needs
    # room, never in local knobs; slow waves then take it in where it is wider than it must be.
    def cover(rs, sigma):
        """Raise rs smoothly until it holds raw: spread each shortfall with a max filter and a
        Gaussian of the same width, so the correction is a broad swell, not a kink."""
        span = int(2 * sigma)
        for _ in range(40):
            short = [max(0.0, q - r) for r, q in zip(rs, raw)]
            if max(short) < 1e-3:
                break
            wide = [max(short[(i + k) % nb] for k in range(-span, span + 1)) for i in range(nb)]
            bump = _smooth_values(wide, sigma)
            rs = [r + 1.05 * b_ for r, b_ in zip(rs, bump)]
        return rs
    rs = _smooth_values(raw, 7.0)
    rs = cover(rs, 30.0)
    rng = Random(41999)
    waves = [(rng.randint(4, 7), rng.uniform(0, TAU)), (rng.randint(9, 14), rng.uniform(0, TAU)), (rng.randint(17, 23), rng.uniform(0, TAU))]
    amps = (4.5, 2.0, .8)            # cm; the waves only cut in where the bed is wider than it must be
    slack = _smooth_values([r - q for r, q in zip(rs, raw)], 12.0)
    cut = [sum(am * (.5 + .5 * math.sin(k * t + ph)) for am, (k, ph) in zip(amps, waves)) for t in th]
    rs = [r - c * max(sl, 0.0) / (max(sl, 0.0) + c + 1e-6) for r, c, sl in zip(rs, cut, slack)]
    rs = _smooth_values(rs, 4.0)
    rs = cover(rs, 26.0)
    pts = _resample([(r * math.cos(t), r * math.sin(t)) for r, t in zip(rs, th)], BED_N)
    # Fit: scale each half (x > 0, x < 0, y > 0, y < 0) so the extremes are the box; this keeps
    # rays through the origin, so the outline stays star-shaped about it.
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    kxp, kxn = a_ / max(xs), a_ / -min(xs)
    kyp, kyn = b_ / max(ys), b_ / -min(ys)
    fitted = [(x * (kxp if x > 0 else kxn), y * (kyp if y > 0 else kyn)) for x, y in pts]
    return fitted, (min(kxp, kxn, kyp, kyn), max(kxp, kxn, kyp, kyn))


def bed_part(edge, feet, levels, hb):
    """Continuous gravel bed: flat bottom at z = 0, convex loose edge rising from the host to the
    bed level, level top with a slight undulation away from the stones, exactly level (at each
    stone's foot height) within FLAT of every stone foot. Returns verts, faces, meta, the ring
    radii f, the outline angles and the number of contact quads that had to be levelled."""
    m = len(edge)
    rmax = max(math.hypot(x, y) for x, y in edge)
    es = list(EDGE_E)
    while es[-1] + BED_STEP < .965 * rmax:
        es.append(es[-1] + BED_STEP)
    fr = [1.0] + [1 - e / rmax for e in es]
    radius = [math.hypot(x, y) for x, y in edge]
    rng = Random(41998)
    u = [j / m for j in range(m)]
    feather = [FEATHER[0] + FEATHER[1] * v for v in _edge_field(rng, u, [(3, 6), (7, 12)], 1.0)]
    und = []
    for lo, hi in ((25.0, 45.0), (25.0, 45.0), (11.0, 18.0), (11.0, 18.0)):
        ang, lam = rng.uniform(0, TAU), rng.uniform(lo, hi)
        und.append((math.cos(ang) * TAU / lam, math.sin(ang) * TAU / lam, rng.uniform(0, TAU)))
    amp = UNDULATE * min(1.0, hb / 2.0)
    boxes = []
    for poly in feet:
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        boxes.append((min(xs) - FLAT - BLEND, max(xs) + FLAT + BLEND, min(ys) - FLAT - BLEND, max(ys) + FLAT + BLEND))
    base = min(levels)

    def height(x, y, e, j):
        # distance to the nearest stone foot (0 inside) and that stone's level
        best, lvl = 1e9, base
        for poly, box, lv in zip(feet, boxes, levels):
            if not (box[0] <= x <= box[1] and box[2] <= y <= box[3]):
                continue
            if _inside(x, y, poly):
                best, lvl = 0.0, lv
                break
            d2 = min(_seg_dist2(x, y, poly[i - 1][0], poly[i - 1][1], poly[i][0], poly[i][1]) for i in range(len(poly)))
            dd = math.sqrt(d2)
            if dd < best:
                best, lvl = dd, lv
        mask = _smoothstep((best - FLAT) / BLEND) if best < 1e8 else 1.0
        n_ = sum(math.sin(kx * x + ky * y + ph) for kx, ky, ph in und) / len(und)
        level = base + amp * 1.6 * n_
        if mask < 1.0:
            level = lvl * (1 - mask) + level * mask    # mask = 0 (exactly level) within FLAT
        if e is None:
            return level
        s = e / feather[j]
        return level * (1 - (1 - s) ** 2) if s < 1 else level

    rings = [([(0.0, 0.0)], 0.0), (edge, 0.0)]
    for f in fr[1:]:
        pts = [(x * f, y * f) for x, y in edge]
        zs = [height(px, py, (1 - f) * radius[j], j) for j, (px, py) in enumerate(pts)]
        rings.append((pts, zs))
    rings.append(([(0.0, 0.0)], height(0.0, 0.0, None, 0)))

    # Safety: every bed quad under a stone foot point (and foot edge quarter points) must be
    # level at that stone's foot height, so the stone rests on it along the whole foot line.
    ang = [math.atan2(y, x) for x, y in edge]
    start = min(range(m), key=lambda j: ang[j] % TAU)
    order = [(ang[(start + i) % m] - ang[start]) % TAU for i in range(m)]
    levelled = 0
    zrings = [r[1] for r in rings]
    for poly, lv in zip(feet, levels):
        samples = []
        for i in range(len(poly)):
            (x0, y0), (x1, y1) = poly[i - 1], poly[i]
            samples += [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in (0.0, .25, .5, .75)]
        for px, py in samples:
            a = (math.atan2(py, px) - ang[start]) % TAU
            i0 = (bisect_right(order, a) - 1) % m
            j0 = (start + i0) % m
            j1 = (j0 + 1) % m
            (ax_, ay_), (bx_, by_) = edge[j0], edge[j1]
            # ray from the origin through p meets the outline segment j0-j1 at radius R
            dx, dy = bx_ - ax_, by_ - ay_
            den = px * dy - py * dx
            if abs(den) < 1e-12:
                continue
            t = (ax_ * dy - ay_ * dx) / den
            f = 1.0 / t if t > 0 else 1.0   # p = t * (ray point on outline) ... p is f of the way
            ri = len(fr) - 1                 # inside the innermost ring: the crown fan
            for k in range(len(fr) - 1):
                if fr[k] >= f >= fr[k + 1]:
                    ri = k
                    break
            for rk in (ri + 1, ri + 2):      # ring index in `rings` (fr[k] is ring k + 1)
                if rk <= 1 or rk >= len(rings) - 1:
                    continue                 # never the knife edge; the crown pole is checked below
                zs = zrings[rk]
                for jj in (j0, j1):
                    if abs(zs[jj] - lv) > 1e-9:
                        zs[jj] = lv
                        levelled += 1
            if ri == len(fr) - 1 and abs(rings[-1][1] - lv) > 1e-9:
                rings[-1] = (rings[-1][0], lv)
                levelled += 1
    verts, faces, meta = sweep(rings)
    return dict(verts=verts, faces=faces, meta=meta, levelled=levelled, rings=rings)


# ------------------------------------------------------------------ layout
def _whole_periods(length_cm, period_m):
    n = max(1, round(length_cm / (100 * period_m)))
    return n * 100 * period_m / length_cm


def layout(w, d, h, t):
    """Parts in finished cm: list of dicts (name, verts, faces, role, tone, uv per face corner)."""
    sx, sy = w / DESIGN_W, d / DESIGN_D
    hb = h - t
    ts = t / 4.0
    shapes = [outline(spec, sx, sy) for spec in STONES]
    # plan extent of each stone including the most its foot can stick out (batter + wander)
    reach = BATTER_MEAN + BATTER_AMP + SIDE_WANDER + .1
    ext = []
    for o in shapes:
        grown = offset(o, inward_normals(o), -reach)
        ext.append((min(p[1] for p in grown), max(p[1] for p in grown)))
    y0 = -d / 2 + BED_GROW + .3 - ext[0][0]
    y3 = d / 2 - BED_GROW - .3 - ext[-1][1]
    count = len(STONES)
    stones = []
    for k, (spec, o) in enumerate(zip(STONES, shapes)):
        cx = spec[5] * sx
        cy = y0 + (y3 - y0) * k / (count - 1) + Y_JITTER[k] * sy
        o = [(x + cx, y + cy) for x, y in o]
        stones.append(stone_part(o, hb, t * STONE_T[k], spec[4], ts))
    # The bed holds every stone (foot and arris) grown by BED_GROW.
    grow = []
    for st in stones:
        for ring_pts in (st['foot'], st['rings'][st['side'][1]][0]):
            nrm = inward_normals(ring_pts)
            grow += offset(ring_pts, nrm, -BED_GROW)
    edge, fit = bed_outline(grow, w, d)
    bed = bed_part(edge, [st['foot'] for st in stones], [hb] * len(stones), hb)

    parts = []
    k_stone = EXPORT_TILE / (2 * STONE_PERIOD)
    for k, (spec, st) in enumerate(zip(STONES, stones)):
        rng = Random(spec[4] + 11)
        phi = rng.uniform(0, TAU)
        ou, ov = rng.uniform(0, 1), rng.uniform(0, 1)
        cphi, sphi = math.cos(phi), math.sin(phi)

        def planar(x, y, kk, cphi=cphi, sphi=sphi, ou=ou, ov=ov):
            return ((x * cphi + y * sphi) / 100 * kk + ou, (-x * sphi + y * cphi) / 100 * kk + ov)

        sv, sf, sm, arc = st['verts'], st['faces'], st['meta'], st['arc']
        lo_, hi_ = st['side']
        fs = _whole_periods(arc[-1], STONE_PERIOD)
        uv = []
        for f, info in zip(sf, sm):
            rings_ = [ring for ring, _ in info]
            if min(rings_) >= lo_ and max(rings_) <= hi_:
                uv.append([(arc[step] * fs / 100 * k_stone + ou, st['slant'][ring][step % N] / 100 * k_stone + ov)
                           for ring, step in info])
            else:
                uv.append([planar(sv[v][0], sv[v][1], k_stone) for v in f])
        parts.append(dict(name='individual_stepping_stone', role='stone', tone=TONE[k], limit=35.0,
                          verts=sv, faces=sf, uv=uv, rings=st['rings'], side=st['side']))
    k_bed = EXPORT_TILE / (2 * BED_PERIOD)
    rng = Random(41997)
    phi = rng.uniform(0, TAU)
    ou, ov = rng.uniform(0, 1), rng.uniform(0, 1)
    cphi, sphi = math.cos(phi), math.sin(phi)
    bv = bed['verts']
    buv = [[((bv[v][0] * cphi + bv[v][1] * sphi) / 100 * k_bed + ou, (-bv[v][0] * sphi + bv[v][1] * cphi) / 100 * k_bed + ov)
            for v in f] for f in bed['faces']]
    parts.append(dict(name='gravel_bedding', role='bed', tone=0, limit=40.0, verts=bv, faces=bed['faces'], uv=buv,
                      levelled=bed['levelled'], fit=fit, edge=edge, rings=bed['rings']))
    return parts


# ------------------------------------------------------------------ textures (numpy, in Blender)
def _noise(rng, c, n=HALF):
    """Periodic smooth isotropic noise, unit std, correlation length c px."""
    import numpy as np
    k = np.fft.fftfreq(n)
    filt = np.exp(-.5 * ((2 * math.pi * k[None, :] * c) ** 2 + (2 * math.pi * k[:, None] * c) ** 2))
    f = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * filt).real
    return (f - f.mean()) / (f.std() + 1e-12)


def _grad(hgt):
    """Periodic central-difference slopes, normalised so their rms is 1 (per pixel units)."""
    import numpy as np
    gx = (np.roll(hgt, -1, axis=1) - np.roll(hgt, 1, axis=1)) * .5
    gy = (np.roll(hgt, -1, axis=0) - np.roll(hgt, 1, axis=0)) * .5
    k = math.sqrt(float((gx ** 2 + gy ** 2).mean())) or 1.0
    return gx / k, gy / k


def _ramp(x, a, b):
    import numpy as np
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _blur(img, c):
    import numpy as np
    n = img.shape[0]
    k = np.fft.fftfreq(n)
    filt = np.exp(-.5 * ((2 * math.pi * k[None, :] * c) ** 2 + (2 * math.pi * k[:, None] * c) ** 2))
    return np.fft.ifft2(np.fft.fft2(img) * filt).real


def _voronoi(rng, m, warp=0.3, warp_c=5.0, n=HALF):
    """Periodic jittered-grid Voronoi with m x m cells, domain-warped so cells look irregular.
    Returns F1, F2 (in cell sizes) and the cell id per pixel."""
    import numpy as np
    cs = n / m
    jit = rng.random((m, m, 2))
    sxs = (np.arange(m)[None, :] + .08 + .84 * jit[:, :, 0]) * cs
    sys_ = (np.arange(m)[:, None] + .08 + .84 * jit[:, :, 1]) * cs
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    if warp:
        xx = xx + warp * cs * _noise(rng, warp_c * cs / 4, n)
        yy = yy + warp * cs * _noise(rng, warp_c * cs / 4, n)
    ci = np.floor(yy / cs).astype(int)
    cj = np.floor(xx / cs).astype(int)
    f1 = np.full((n, n), np.inf)
    f2 = np.full((n, n), np.inf)
    ident = np.zeros((n, n), int)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            ii = (ci + di) % m
            jj = (cj + dj) % m
            dx = xx - sxs[ii, jj]
            dx -= n * np.round(dx / n)
            dy = yy - sys_[ii, jj]
            dy -= n * np.round(dy / n)
            dist = np.hypot(dx, dy)
            upd = dist < f1
            f2 = np.where(upd, f1, np.minimum(f2, dist))
            ident = np.where(upd, ii * m + jj, ident)
            f1 = np.where(upd, dist, f1)
    return f1 / cs, f2 / cs, ident


def stone_maps(seed):
    """Medium-grained cleft granite: rgb multipliers (mean 1) and slopes (sx, sy)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    n = HALF
    pc = HALF / (100 * STONE_PERIOD)            # px per cm (about 43)
    cells = lambda size_cm: max(8, round(100 * STONE_PERIOD / size_cm))
    clus = _noise(rng, .64 * pc)
    # Matrix crystals about 2.5 mm: feldspar, quartz and dark mica/hornblende.
    m1 = cells(.25)
    f1, f2, idm = _voronoi(rng, m1, .22, 4.0)
    r = rng.random(m1 * m1)[idm]
    jit = rng.standard_normal(m1 * m1)[idm]
    dark_t = .955 - .012 * clus
    feld = r < .50
    dark = r >= dark_t
    mult = np.where(feld, 1.17 + .05 * jit, np.where(dark, .40 + .05 * jit, .90 + .05 * jit))
    hue = np.where(feld[:, :, None], np.array([1.0, .985, .955]), np.where(dark[:, :, None], np.array([1.0, 1.0, 1.0]),
                                                                            np.array([.975, .99, 1.02])))
    # Occasional larger feldspar crystals (5-7 mm).
    m2 = cells(.64)
    b1, _, idb = _voronoi(rng, m2, .2, 5.0)
    rb = rng.random(m2 * m2)[idb]
    pheno = (rb > .84) & (b1 < .30 + .16 * rng.random(m2 * m2)[idb])
    pj = rng.standard_normal(m2 * m2)[idb]
    mult = np.where(pheno, 1.24 + .04 * pj, mult)
    hue = np.where(pheno[:, :, None], np.array([1.0, .98, .95]), hue)
    # Fine dark flakes (1-1.5 mm), loosely clustered: salt-and-pepper rather than large chips.
    m3 = cells(.13)
    g1, _, idf = _voronoi(rng, m3, .3, 4.0)
    rf = rng.random(m3 * m3)[idf]
    flake = (rf > .93 - .015 * clus) & (g1 < .55)
    mult = np.where(flake, .33 + .05 * rng.standard_normal(m3 * m3)[idf], mult)
    dark_all = (dark & ~pheno) | flake
    # Thin grain boundaries.
    edge = f2 - f1
    bd = 1 - _ramp(edge, .03, .14)
    mult = mult * (1 - .10 * bd)
    # Weathering film, tonal clouds and fine grain.
    mean = float(mult.mean())
    mult = .87 * mult + .13 * mean
    # Nothing coarser than a few millimetres and nothing rare (no isolated stains or clouds): in a
    # 12 cm periodic tile any such feature repeats on a visible grid (it read as rows of dimples).
    # The noise fields are still drawn so the crystal pattern below stays the reviewed one.
    _noise(rng, 2.1 * pc)
    mult = mult * (1 + .02 * _noise(rng, .5 * pc) + .035 * _noise(rng, .8))
    _noise(rng, 1.4 * pc)
    # High-pass: take out what is left of the tone variation coarser than about 1 cm (chance
    # clusters of light or dark crystals), so the 12 cm tile is even at mid distance and shows no
    # repeating blotches; the crystal-scale contrast is untouched.
    mult = mult / mult.mean()
    mult = mult - .9 * (_blur(mult, .45 * pc) - 1.0)
    rgb = mult[:, :, None] * hue
    # Relief: a facet tilt per crystal, recessed dark flakes, a fine 3-8 mm grain and pixel-scale
    # micro-roughness, so the surface keeps a crisp, slightly sparkling relief at any distance. No
    # centimetre-scale bumps: in a 12 cm periodic map they read as a regular grid of dimples.
    tx = .10 * rng.standard_normal(m1 * m1)[idm]
    ty = .10 * rng.standard_normal(m1 * m1)[idm]
    tx = np.where(pheno, .06 * rng.standard_normal(m2 * m2)[idb], tx)
    ty = np.where(pheno, .06 * rng.standard_normal(m2 * m2)[idb], ty)
    gx1, gy1 = _grad(_blur(-dark_all.astype(float), 1.2))
    gx2, gy2 = _grad(_noise(rng, .18 * pc))
    gx3, gy3 = _grad(_noise(rng, 1.0))
    gx4, gy4 = _grad(_blur(-bd, .8))
    sx = tx + .06 * gx1 + .035 * gx2 + .05 * gx3 + .025 * gx4
    sy = ty + .06 * gy1 + .035 * gy2 + .05 * gy3 + .025 * gy4
    sx = sx - .9 * _blur(sx, .45 * pc)      # same high-pass for the relief: no broad dents
    sy = sy - .9 * _blur(sy, .45 * pc)
    return np.clip(rgb, .2, 1.7), sx, sy


def bed_maps(seed):
    """Gravel (5-8 mm rounded pebbles) and grit in a sand matrix."""
    import numpy as np
    rng = np.random.default_rng(seed)
    big_n = 30                       # 6.7 mm cells: 5-8 mm rounded pebbles
    p1, _, idp = _voronoi(rng, big_n, .32, 6.0)
    rad = .40 + .16 * rng.random(big_n * big_n)[idp]
    dome = np.sqrt(np.clip(1 - (p1 / rad) ** 2, 0, 1))
    q1, _, idq = _voronoi(rng, 96, .3, 4.0)
    keep = rng.random(96 * 96)[idq] < .75
    gdome = np.sqrt(np.clip(1 - (q1 / (.36 + .12 * rng.random(96 * 96)[idq])) ** 2, 0, 1)) * keep * .55
    big = dome >= gdome
    hgt = np.maximum(dome, gdome)

    def tint(ids, count):
        rv = rng.random(count)[ids]
        val = np.select([rv < .38, rv < .66, rv < .82, rv < .94], [1.02, 1.14, .66, 1.38], .96)
        val = val * (1 + .07 * rng.standard_normal(count)[ids])
        hue = np.where((rv >= .38)[:, :, None] & (rv < .66)[:, :, None], np.array([1.0, .965, .90]),
                       np.where((rv >= .94)[:, :, None], np.array([1.0, .92, .82]), np.array([.985, 1.0, 1.01])))
        return val, hue

    vb, hb_ = tint(idp, big_n * big_n)
    vg, hg = tint(idq, 96 * 96)
    val = np.where(big, vb, vg)
    hue = np.where(big[:, :, None], hb_, hg)
    covered = hgt > 0
    sand = .62 * (1 + .12 * _noise(rng, .8) + .05 * _noise(rng, 3))
    shade = np.where(covered, val * (.70 + .30 * np.sqrt(hgt)), sand)
    hue = np.where(covered[:, :, None], hue, np.array([1.0, .975, .93]))
    shade = shade * (1 + .04 * _noise(rng, 40))
    shade = shade / shade.mean()
    rgb = shade[:, :, None] * hue
    gx1, gy1 = _grad(_blur(hgt, .7))
    gx2, gy2 = _grad(_noise(rng, .8))
    sx = .36 * gx1 + .05 * gx2
    sy = .36 * gy1 + .05 * gy2
    return np.clip(rgb, .25, 1.8), sx, sy


def _lin(hexcode):
    out = []
    for i in (0, 2, 4):
        c = int(hexcode[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return out


def _principled(mat):
    return next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')


def _tone_hex(srgb, factor):
    return ''.join('%02x' % max(0, min(255, round(int(srgb[i:i + 2], 16) * f))) for i, f in zip((0, 2, 4), factor))


def material(name, srgb, rough, maps):
    """Principled material: periodic base colour image and a tangent normal image (1024 px, 2 x 2
    periods of 512 px)."""
    import bpy
    import numpy as np
    old = bpy.data.materials.get(name)
    if old is not None:
        if old.get(MARK) == srgb:
            return old
        old.name = name + '.superseded'
    mat = bpy.data.materials.new(name)
    mat[MARK] = srgb
    mat.use_nodes = True
    nt = mat.node_tree
    p = _principled(mat)
    rgb, sx, sy = maps()
    tint = np.array([int(srgb[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    s = 2 * rgb.shape[0]
    tex = np.ones((s, s, 4), np.float32)
    tex[:, :, :3] = np.tile(np.clip(tint[None, None, :] * rgb, 0, 1), (2, 2, 1))
    img = bpy.data.images.new('Texture_' + name, width=s, height=s, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = img
    node.extension = 'REPEAT'
    nt.links.new(node.outputs['Color'], p.inputs['Base Color'])
    nrm = np.stack([-sx, -sy, np.ones_like(sx)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    tex[:, :, :3] = np.tile(nrm * .5 + .5, (2, 2, 1))
    nimg = bpy.data.images.new('Relief_' + name, width=s, height=s, alpha=False, is_data=True)
    nimg.colorspace_settings.name = 'Non-Color'
    nimg.pixels.foreach_set(tex.ravel())
    nimg.pack()
    nnode = nt.nodes.new('ShaderNodeTexImage')
    nnode.image = nimg
    nnode.extension = 'REPEAT'
    nmap = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(nnode.outputs['Color'], nmap.inputs['Color'])
    nt.links.new(nmap.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Metallic'].default_value = 0.0
    p.inputs['Roughness'].default_value = rough
    for key, value in (('Coat Weight', 0.0), ('Sheen Weight', 0.0), ('Transmission Weight', 0.0), ('Emission Strength', 0.0)):
        if key in p.inputs:
            p.inputs[key].default_value = value
    mat.diffuse_color = (*_lin(srgb), 1)
    mat.roughness = rough
    return mat


# ------------------------------------------------------------------ build
def _edge_attr(me, name, values):
    attr = me.attributes.get(name) or me.attributes.new(name, 'BOOLEAN', 'EDGE')
    attr.data.foreach_set('value', values)
    me.update()


def build(n, b):
    w, d, h = [float(v) for v in b.dims]
    t = float(b.params.get('thickness_cm', 4.0))
    t = min(t, h - .3)                     # the contract keeps h - t >= 0.64 cm; never a zero bedding
    key = str(b.params.get('primary_material_ref', 'gray_stone'))
    if key not in STONE_SRGB:
        key = 'gray_stone'
    base = STONE_SRGB[key]
    scale, shift = calibration(n, (w, d, h))
    to_m = lambda q: tuple((q[k] / 100 - shift[k]) / scale[k] for k in range(3))
    parts = layout(w, d, h, t)
    used = sorted({p['tone'] for p in parts if p['role'] == 'stone'})
    stone_mats = {}
    for i in used:
        suffix, factor, rough = TONES[i]
        seed = 4190 + (0 if key == 'gray_stone' else 7) + 31 * i
        stone_mats[i] = material(key + suffix, _tone_hex(base, factor), rough, lambda s=seed: stone_maps(s))
    bed = material(BED_NAME, BED_SRGB, BED_ROUGH, lambda: bed_maps(4199))
    for part in parts:
        verts, faces = part['verts'], part['faces']
        mat = stone_mats[part['tone']] if part['role'] == 'stone' else bed
        ob = b.create(part['name'], [to_m(v) for v in verts], faces, mat.name, smooth=True)
        me = ob.data
        sharp = sharp_edges(verts, faces, part['limit'])
        _edge_attr(me, 'sharp_edge', [frozenset((e.vertices[0], e.vertices[1])) in sharp for e in me.edges])
        layer = me.uv_layers.new(name=AUTHORED_UV)
        k = 0
        for corners in part['uv']:
            for u, v in corners:
                layer.data[k].uv = (u, v)
                k += 1
        me.update()
