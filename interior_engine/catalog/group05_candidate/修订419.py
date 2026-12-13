"""INT-B-419 汀步小径（踏石）：四块独立的天然劈面花岗岩踏石，每块坐在自己的细砾石垫层上，沿步行方向左右错落。

A stepping-stone garden path, 120 x 235 x 6 cm by default. Front = local -Y; the path is laid on a
host path bed (pave mount), the bedding bottoms sit at z = 0 and the contract box is
[-W/2, -D/2, 0] .. [W/2, D/2, H].

Construction, as such paths are laid:
* Four natural cleft granite stepping stones, each set on its own small bed of fine gravel and
  grit, so every stone is an independent landing point and stone and foundation read as two
  materials. thickness_cm is the thickness of the thickest stone at its highest point (the others
  are 90.5-96.5 % of it); the bedding takes the rest of the height (height_cm - stone thickness),
  so both parameters keep their effect.
* Walking line: the stones (about 73-83 cm across, 44-50 cm along the path) alternate left and right
  of the centre line at a pitch of about 60 cm along the path; they overlap across the centre by
  about 40 cm, so a straight walking line lands on every stone at a normal stride, and clear gaps of
  about 12-18 cm separate them (4-10 cm between the gravel aprons). The width and depth parameters stretch the stone outlines a little
  and move the stones so the outermost bedding or stone edges land exactly on the contract box;
  edge details, bedding and relief keep their real size.
* Outlines are natural cleft flagstone shapes: an irregular 6-8 sided polygon per stone with
  rounded corners and slightly wavy edges, sampled densely, so there are no long straight facets.
* Each stone is ONE closed solid with natural, uneven detail rather than a pad:
  - a split-stone side: ONE continuous cleft face from the foot to the arris; it wanders in and
    out by up to about 3 mm along the edge (a field shared over the whole height plus a part that
    drifts smoothly from foot to arris, so there is no crease that reads as two stacked layers),
    with a small batter that eases out to vertical where the arris starts;
  - a small, uneven arris: a quarter round whose radius changes along the edge between about 2.5
    and 5 mm (times a per-stone factor of 0.8-1.25), with 6-9 short worn chips up to about 1 cm;
  - an uneven cleft top: a crown, a tilt, broad undulations (16-34 cm) and finer ripples
    (7-12 cm, 0.5-0.9 mm), different on every stone (about 1-1.6 cm from the highest point down to the
    lowest edge), so the edge thickness visibly varies along each stone;
  - the stones differ in thickness (thickness_cm for the thickest, 90.5-96.5 % for the others)
    and are set at slightly different depths (0-4 mm), so their tops do not all lie in one plane;
    the bed under a thinner or deeper set stone is correspondingly thicker or thinner.
  The foot sits straight on the bed (no chamfer notch, which showed as a dark seam).
  The top is built from rings that start 3.5 mm inside the arris (so smooth shading cannot spread
  the edge rounding over the top; the wider rings are radial insets, which cannot fold over at a
  tight cleft corner) and close on a smooth crown, so there are no flat triangle-fan
  caps with interpolated normals on visible faces.
* Each bed is ONE closed solid of fine gravel, a setting bed rather than a pad: a flat bottom on
  the host and a concave apron that rises from a feathered knife edge on the host to the stone
  foot, at the SAME distance all round the stone (an even offset of the stone outline, 1.7 x the
  bed height + 0.5 cm, 1.5-5 cm; 3.9 cm at the default 2 cm bed, about 40 deg next to the stone and
  flattening out to the host), so there are no vertical walls and no uneven ledges. Under the
  stone its top dips by 0.4-0.8 mm, so stone and bed touch only along the stone's foot line: no
  coplanar contact faces, no overlap, nothing floats. Neighbouring aprons stay apart (at least
  about 1 cm at every contract extreme).
* Review-scene note: the factory QA renders put their floor 2 mm below the model
  (render_reimport.py), so a thin dark line shows under any edge that rests on the floor; on the
  host path bed the knife edge meets the ground.

Finishes (generated here as periodic images with matching normal maps; nothing is downloaded):
* Stone: a medium-grained granite in the primary_material_ref colour (gray_stone = mid grey,
  warm_stone = warm buff): crisp crystal cells of feldspar (light), quartz (grey, slightly cool),
  scattered black mica/hornblende flakes in loose clusters, occasional larger feldspar crystals,
  thin grain boundaries and a light weathering film. The normal map gives
  every crystal its own small facet tilt, recesses the dark flakes and adds a fine cleft relief.
  Three tone variants (the contract colour, a slightly darker warmer one, a slightly lighter
  cooler one, each with its own crystal pattern and roughness) are spread over the four stones, so
  neighbouring stones differ visibly in tone (about -14 % / +10 %) as natural stones from one batch do. One period is 12 cm over
  512 px (about 43 px/cm, a 2-5 mm crystal spans 9-21 px), laid 2 x 2 in the exporter's 1024 px
  tile so its half-tile cross-fade changes nothing; every stone gets its own UV rotation and offset.
  The relief map holds only crystal-scale detail (facet tilts, recessed flakes, 3-8 mm grain);
  everything coarser than about 1 cm is left to the geometry (crown, undulations, ripples), because
  a centimetre-scale bump in a 12 cm periodic map shows as a regular grid of dimples. With a
  roughness of 0.62-0.71 the top keeps a crisp crystalline relief instead of a soft, felt-like
  matt surface.
* Bedding: rounded fine gravel of 3-8 mm in a grit-and-sand matrix (mostly cool grey, some buff,
  dark and pale pebbles with shaded gaps) with a pebble relief normal map; 20 cm over 512 px. The slope is mapped
  along the outline and down the slope (not projected from above), so the pebbles stay round on
  the steep part next to the stone. Side and slope mappings wrap onto a whole number of periods.

All lengths are centimetres in the finished frame and are mapped back through the stored contract
calibration, so the default fit and the calibrated fit used for edited parameters both land exactly
on the contract box.
"""
import json
import math
from pathlib import Path
from random import Random

TAU = 2 * math.pi
AUTHORED_UV = 'authored_m'   # exporter uses this layer (divided by its 0.25 m tile) instead of its projection
EXPORT_TILE = 0.25

# ------------------------------------------------------------------ layout (cm, at the 120 x 235 default)
DESIGN_W, DESIGN_D = 120.0, 235.0
# half width, half depth, squareness exponent, plan rotation (deg), outline seed, design centre x
STONES = [
    (43.0, 21.5, 2.70, 6.0, 41901, -11.0),
    (39.0, 22.0, 3.00, -8.5, 41902, 12.0),
    (45.5, 20.5, 2.40, 3.5, 41903, -8.0),
    (41.5, 21.5, 2.85, -5.5, 41904, 14.0),
]
Y_JITTER = [0.0, 1.6, -1.4, 0.0]     # cm, middle stones only
SET_DEPTH = [0.0, 0.30, 0.15, 0.40]  # cm the stone sits lower (at a 2 cm bed; scaled for thinner beds)
STONE_T = [1.0, 0.93, 0.965, 0.905]  # stone thickness as a fraction of thickness_cm (stone 0 = thickness_cm)
TONE = [0, 1, 2, 0]                  # stone tone variant per stone
N = 128                              # outline points per ring

# ------------------------------------------------------------------ real-scale details (cm)
BATTER = 0.18        # side inset at the foot (the cleft sides lean in slightly, no undercut notch)
SIDE_S = (0.12, 0.36, 0.62, 0.84)   # side rings as fraction of the side height (one smooth profile)
SIDE_WANDER = 0.30   # split-face in/out wander, correlated over the side height (no crease)
ARRIS_MIN, ARRIS_VAR = 0.26, 0.22   # arris radius range along the edge (times a per-stone factor)
CHIP = 0.45          # extra arris radius in a worn chip
ARRIS_MAX = 0.95     # cap where chips overlap
ARRIS_STEPS = 4
TOP_INSETS = (0.35, 1.1, 2.6)       # top rings inside the arris
TOP_SCALES = (0.84, 0.72, 0.60, 0.48, 0.37, 0.27, 0.18, 0.09)
BED_F = (0.93, 0.84, 0.73, 0.60, 0.46, 0.32, 0.18, 0.07)   # slope rings, fraction of the apron (outer -> inner)
BED_P = 1.8          # apron profile exponent (concave: about 40 deg at the stone, feathered to the host)
BED_SLOPE = 1.7      # apron width per cm of bed height (+ BED_W0), clamped to BED_WMIN..BED_WMAX
BED_W0, BED_WMIN, BED_WMAX = 0.5, 1.5, 5.0
UNDER = 1.5          # bedding ring this far under the stone foot
DIP = (0.04, 0.08)   # bedding top dip under the stone (ring, centre)

# ------------------------------------------------------------------ finishes
BED_NAME = 'fine_gravel_bedding'
BED_SRGB = '5c5a55'
BED_ROUGH = 0.92
STONE_PERIOD = 0.12  # m per 512 px period (about 43 px/cm)
BED_PERIOD = 0.20
HALF = 512
# Base stone colours chosen so the stones read mid grey / warm buff under the catalogue lighting;
# the enum keeps its grey / warm meaning. Tone variants: (name suffix, rgb factor, roughness).
STONE_SRGB = {'gray_stone': '605f59', 'warm_stone': '7b6d55'}
TONES = [('', (1.0, 1.0, 1.0), 0.66), ('_tone_b', (0.86, 0.845, 0.81), 0.71), ('_tone_c', (1.10, 1.11, 1.13), 0.62)]
MARK = 'int_b_419_finish'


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


# ------------------------------------------------------------------ outlines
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


def outline(spec, sx, sy):
    """Counter-clockwise flagstone outline about (0, 0), in finished cm: an irregular cleft polygon
    (6-8 sides) with well rounded corners and slightly wavy edges."""
    a, b, ex, rot, seed, _ = spec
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
    dense = _smooth_closed(dense, rng.uniform(4.5, 6.5) / step)
    # Slight waviness of the cleft edges (offset along the normal, a few mm).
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
    """Move every point towards c by dist (at most 85 % of its radius). Unlike an offset along the
    normals this can never fold over at a tight corner, because the angular order about c is kept
    (the outlines are star-shaped about their centroid)."""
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


# ------------------------------------------------------------------ parts
def stone_part(o, top_z, t, seed):
    """One stepping stone about (0, 0) whose highest point is at top_z and underside at top_z - t.
    Returns stone verts, faces, meta, the outline arc table, the foot ring (for the bed), the
    outline normals and the foot inset from the outline per point."""
    rng = Random(seed * 7 + 3)
    m = len(o)
    arc = _cum(o)
    u = [arc[j] / arc[-1] for j in range(m)]
    nrm = inward_normals(o)
    xs = [p[0] for p in o]
    ys = [p[1] for p in o]
    ax, ay = max(abs(v) for v in xs), max(abs(v) for v in ys)

    # Top relief: crown, tilt, broad undulations and finer cleft ripples, different per stone.
    crown = rng.uniform(.45, .70)
    tilt_ang, tilt = rng.uniform(0, TAU), rng.uniform(.004, .008)
    tgx, tgy = tilt * math.cos(tilt_ang), tilt * math.sin(tilt_ang)
    waves = []
    for lo, hi, alo, ahi in ((16.0, 34.0, .10, .20), (16.0, 34.0, .10, .20), (16.0, 34.0, .10, .20),
                             (7.0, 12.0, .05, .09), (7.0, 12.0, .05, .09)):
        ang = rng.uniform(0, TAU)
        lam = rng.uniform(lo, hi)
        waves.append((math.cos(ang) * TAU / lam, math.sin(ang) * TAU / lam, rng.uniform(0, TAU), rng.uniform(alo, ahi)))

    def relief(x, y):
        r2 = (x / ax) ** 2 + (y / ay) ** 2
        return (crown * (1 - r2) + tgx * x + tgy * y
                + sum(am * math.sin(kx * x + ky * y + ph) for kx, ky, ph, am in waves))

    # Split-face side wander: one field shared by the whole side plus a part that drifts smoothly
    # from the foot to the arris, so the side is one continuous cleft face without a crease.
    common = _edge_field(rng, u, [(4, 8), (9, 15), (17, 26)], SIDE_WANDER)
    low_f = _edge_field(rng, u, [(6, 11), (13, 22), (25, 40)], SIDE_WANDER)
    high_f = _edge_field(rng, u, [(6, 11), (13, 22), (25, 40)], SIDE_WANDER)

    def wv(s):
        return [.62 * c + .38 * ((1 - s) * a_ + s * b_) for c, a_, b_ in zip(common, low_f, high_f)]

    base_c = _edge_field(rng, u, [(3, 6), (8, 14)], 1.0)
    a_scale = rng.uniform(.8, 1.25)        # every stone has its own arris size
    arris = [(ARRIS_MIN + ARRIS_VAR * (.5 + .5 * v)) * a_scale for v in base_c]
    for _ in range(rng.randint(6, 9)):
        uc, wc = rng.random(), rng.uniform(.8, 2.4) / arc[-1]
        amp = CHIP * rng.uniform(.6, 1.0)
        for j in range(m):
            d = abs(u[j] - uc)
            d = min(d, 1 - d)
            arris[j] += amp * math.exp(-.5 * (d / wc) ** 2)
    arris = [min(a_, ARRIS_MAX) for a_ in arris]

    # Top rings (all at relief height).
    w_top = wv(1.0)
    edge_in = [w_top[j] + arris[j] for j in range(m)]
    edge0 = offset(o, nrm, edge_in)
    cx, cy = area_centroid(edge0)
    # The first ring just inside the arris follows the edge normals (it fixes the shading of the
    # arris); the wider ones are radial insets, which cannot fold at the tighter cleft corners.
    top_rings = [edge0, offset(o, nrm, [e + TOP_INSETS[0] for e in edge_in])]
    top_rings += [radial_inset(edge0, (cx, cy), ins) for ins in TOP_INSETS[1:]]
    for s in TOP_SCALES:
        top_rings.append([(cx + (x - cx) * s, cy + (y - cy) * s) for x, y in edge0])
    top_z_rel = [[relief(x, y) for x, y in ring] for ring in top_rings]
    pole_rel = relief(cx, cy)
    peak = max(max(max(zs) for zs in top_z_rel), pole_rel)
    zt = top_z - peak
    zb = top_z - t
    z_edge = [zt + z for z in top_z_rel[0]]

    rings = [([(0.0, 0.0)], zb)]
    # The foot sits straight on the bed (no chamfer notch that would read as a dark seam); the
    # side leans in by a small batter that eases out towards the arris (vertical where it starts).
    foot_in = [BATTER + w for w in wv(0.0)]
    foot = offset(o, nrm, foot_in)
    rings.append((foot, zb))
    for s in SIDE_S:
        zs = [zb + s * (z_edge[j] - arris[j] - zb) for j in range(m)]
        rings.append((offset(o, nrm, [BATTER * (1 - s) ** 2 + w for w in wv(s)]), zs))
    for k in range(ARRIS_STEPS):
        ang = math.pi / 2 * k / ARRIS_STEPS
        ins = [w_top[j] + arris[j] * (1 - math.cos(ang)) for j in range(m)]
        zs = [z_edge[j] - arris[j] + arris[j] * math.sin(ang) for j in range(m)]
        rings.append((offset(o, nrm, ins), zs))
    for ring, zs in zip(top_rings, top_z_rel):
        rings.append((ring, [zt + z for z in zs]))
    rings.append(([(cx, cy)], zt + pole_rel))
    verts, faces, meta = sweep(rings)
    return verts, faces, meta, arc, foot, nrm, foot_in


def apron_width(hb):
    return min(BED_WMAX, max(BED_WMIN, BED_SLOPE * hb + BED_W0))


def bed_part(o, nrm, foot, foot_in, hb):
    """Fine-gravel setting bed under one stone: flat bottom at z = 0, a concave apron that rises
    from a feathered knife edge on the host to the stone foot (z = hb) at the SAME distance all
    round the stone (an even offset of the stone outline), and a slight dip under the stone."""
    m = len(foot)
    rw = apron_width(hb)
    # Ring at fraction f of the apron (0 = stone foot, 1 = outer edge): an offset of the smooth
    # stone outline; the small split-face wander of the foot fades out within the first rings.
    rings = [([(0.0, 0.0)], 0.0), (offset(o, nrm, [-rw] * m), 0.0)]
    for f in BED_F:
        rings.append((offset(o, nrm, [fi * (1 - f) ** 2 - f * rw for fi in foot_in]), hb * (1 - f) ** BED_P))
    rings.append((foot, hb))
    rings.append((radial_inset(foot, area_centroid(foot), UNDER), hb - DIP[0]))
    rings.append(([(0.0, 0.0)], hb - DIP[1]))
    # Distance along the slope from the outer edge, per ring and outline point (for an unstretched
    # gravel mapping on the slope; the steep part near the stone would smear a plan projection).
    prof = [None, [0.0] * m]
    for i in range(2, len(rings) - 2):
        (pa, za), (pb, zb) = rings[i - 1], rings[i]
        za = za if isinstance(za, (list, tuple)) else [za] * m
        zb = zb if isinstance(zb, (list, tuple)) else [zb] * m
        prof.append([prof[-1][j] + math.sqrt((pb[j][0] - pa[j][0]) ** 2 + (pb[j][1] - pa[j][1]) ** 2 + (zb[j] - za[j]) ** 2)
                     for j in range(m)])
    verts, faces, meta = sweep(rings)
    # Along-the-outline coordinate taken on the middle of the apron, so the pebbles are stretched
    # at most a few per cent at the inner and outer rings.
    mid = _cum(offset(o, nrm, [-.5 * rw] * m))
    return verts, faces, meta, prof, len(rings) - 3, mid   # last slope ring = the stone foot


def _extent(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)


def _fit_centres(cs, lo_ext, hi_ext, lo, hi):
    """Stretch centre positions (shapes untouched) so min(c + lo_ext) = lo and max(c + hi_ext) = hi."""
    alpha, beta = 1.0, 0.0
    for _ in range(8):
        pos = [alpha * c + beta for c in cs]
        i = min(range(len(cs)), key=lambda k: pos[k] + lo_ext[k])
        j = max(range(len(cs)), key=lambda k: pos[k] + hi_ext[k])
        if i == j or abs(cs[j] - cs[i]) < 1e-9:
            beta = (lo - lo_ext[i] + hi - hi_ext[j]) / 2 - alpha * cs[i]
            break
        alpha = ((hi - hi_ext[j]) - (lo - lo_ext[i])) / (cs[j] - cs[i])
        beta = lo - lo_ext[i] - alpha * cs[i]
    return [alpha * c + beta for c in cs]


def _whole_periods(length_cm, period_m):
    n = max(1, round(length_cm / (100 * period_m)))
    return n * 100 * period_m / length_cm


def layout(w, d, h, t):
    """Parts in finished cm: list of dicts (name, verts, faces, role, tone, uv per face corner)."""
    sx, sy = w / DESIGN_W, d / DESIGN_D
    hb = h - t
    depth_scale = min(1.0, hb / 2.0)
    local = []
    for k, spec in enumerate(STONES):
        o = outline(spec, sx, sy)
        dk = SET_DEPTH[k] * depth_scale
        tk = t * STONE_T[k]
        sv, sf, sm, arc, foot, nrm, foot_in = stone_part(o, h - dk, tk, spec[4])
        bv, bf, bm, prof, last, mid = bed_part(o, nrm, foot, foot_in, h - dk - tk)
        local.append((sv, sf, sm, arc, bv, bf, (bm, prof, last, mid)))
    ext = [_extent(lc[0] + lc[4]) for lc in local]
    xs = _fit_centres([spec[5] * sx for spec in STONES], [e[0] for e in ext], [e[1] for e in ext], -w / 2, w / 2)
    # Even pitch along the path, front stone on the front edge and rear stone on the rear edge.
    y0 = -d / 2 - ext[0][2]
    y3 = d / 2 - ext[-1][3]
    ys = [y0 + (y3 - y0) * k / (len(STONES) - 1) + Y_JITTER[k] * sy for k in range(len(STONES))]
    parts = []
    for k, (spec, (sv, sf, sm, arc, bv, bf, (bm, prof, last, farc))) in enumerate(zip(STONES, local)):
        cx, cy = xs[k], ys[k]
        rng = Random(spec[4] + 11)
        phi = rng.uniform(0, TAU)
        ou, ov = rng.uniform(0, 1), rng.uniform(0, 1)
        cphi, sphi = math.cos(phi), math.sin(phi)
        k_stone = EXPORT_TILE / (2 * STONE_PERIOD)

        def planar(x, y, kk):
            return ((x * cphi + y * sphi) / 100 * kk + ou, (-x * sphi + y * cphi) / 100 * kk + ov)

        uv = []
        # Around the sides the perimeter is mapped onto a whole number of texture periods (a change
        # of at most a few per cent), so the wrap-around of the side mapping has no seam.
        fs = _whole_periods(arc[-1], STONE_PERIOD)
        for f, info in zip(sf, sm):
            nz = face_normal(sv, f)[2]
            if abs(nz) > .55:
                uv.append([planar(sv[v][0], sv[v][1], k_stone) for v in f])
            else:
                uv.append([(arc[step] * fs / 100 * k_stone + ou, sv[v][2] / 100 * k_stone + ov)
                           for v, (ring, step) in zip(f, info)])
        parts.append(dict(name='individual_stepping_stone', role='stone', tone=TONE[k], limit=35.0,
                          verts=[(x + cx, y + cy, z) for x, y, z in sv], faces=sf, uv=uv))
        k_bed = EXPORT_TILE / (2 * BED_PERIOD)
        fb = _whole_periods(farc[-1], BED_PERIOD)
        m = len(farc) - 1
        buv = []
        for f, info in zip(bf, bm):
            rings_ = [ring for ring, _ in info]
            if min(rings_) >= 1 and max(rings_) <= last:
                # The gravel slope: along the outline x distance down the slope, unstretched.
                buv.append([(farc[step] * fb / 100 * k_bed + ou, prof[ring][step % m] / 100 * k_bed + ov)
                            for ring, step in info])
            else:
                buv.append([planar(bv[v][0], bv[v][1], k_bed) for v in f])
        parts.append(dict(name='gravel_bedding', role='bed', tone=0, limit=40.0,
                          verts=[(x + cx, y + cy, z) for x, y, z in bv], faces=bf, uv=buv))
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
    """Fine gravel (3-8 mm rounded pebbles) and grit in a sand matrix."""
    import numpy as np
    rng = np.random.default_rng(seed)
    p1, _, idp = _voronoi(rng, 40, .32, 6.0)
    rad = .40 + .16 * rng.random(1600)[idp]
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

    vb, hb_ = tint(idp, 1600)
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
