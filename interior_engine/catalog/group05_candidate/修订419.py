"""INT-B-419 汀步小径（踏石）：四块独立的天然劈面石板，每块坐在自己的压实砂砾垫层上，沿步行方向左右错落。

A stepping-stone garden path, 120 x 235 x 6 cm by default. Front = local -Y; the path is laid on a
host path bed (pave mount), the bedding bottoms sit at z = 0 and the contract box is
[-W/2, -D/2, 0] .. [W/2, D/2, H].

Construction, as such paths are laid:
* Four natural cleft stepping stones, each set on its own pad of compacted sand/fine gravel bedding,
  so every stone is an independent landing point and stone and foundation read as two materials.
  thickness_cm is the stone thickness at its highest point; the bedding takes the rest of the height
  (height_cm - thickness_cm), so both parameters keep their effect.
* Walking line: the stones (about 73-83 cm across, 44-50 cm along the path) alternate left and right
  of the centre line at a pitch of about 60 cm along the path; they overlap across the centre by
  about 40 cm, so a straight walking line lands on every stone at a normal stride, and clear gaps of
  about 14-20 cm separate them, which reads as separate stepping points rather than a paving run.
  The width and depth parameters stretch the stone outlines a little and move the stones so the
  outer bedding edges land exactly on the contract box; rounding radii, bedding fillets and relief
  keep their real size.
* Outlines are natural cleft flagstone shapes: an irregular 6-8 sided polygon per stone (each stone
  different in size, proportion and plan rotation) whose corners are rounded over 4-7 cm and whose
  edges carry a few mm of waviness, sampled densely (more densely in the corners), so there are no
  long straight facets or sharp corners.
* Each stone is ONE closed solid: a small 3 mm chamfer at the foot, a slightly battered side, an
  8 mm rounded top arris and a gently crowned, slightly undulating cleft top (about 3 mm of relief).
  The top is built from nested rings that close on a smooth crown, so there are no flat triangle-fan
  caps; edges are marked sharp only where the surface really creases (foot chamfer, bedding toe).
* Each bedding pad is ONE closed solid: a flat bottom on the host and a narrow rounded fillet of
  compacted bedding showing 1-2 cm round the stone's foot. The stone's flat underside rests on the
  bedding's top face (opposite-facing contact, no overlap, nothing floats).

Finishes (generated here as periodic images with matching normal maps; nothing is downloaded):
* Stone: the primary_material_ref colour (gray_stone = mid grey, warm_stone = warm buff) with a
  fine-grained natural stone texture: soft tonal clouds, a fine mottle, sandy grain, sparse dark and
  light mineral specks and faint iron-warm patches, plus a micro-relief normal map (grain, sparse
  pits and a slight undulation). The colours are darker than the palette swatches, which rendered
  almost white under the catalogue lighting. No stripes or other regular motif. One period is 18 cm over 512 px (about
  28 px/cm), laid 2 x 2 in the exporter's 1024 px tile so its half-tile cross-fade changes nothing;
  every stone gets its own UV rotation and offset so the period never lines up between stones.
* Bedding: a darker, warmer compacted sand-and-grit with a grain relief normal map.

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
N = 120                              # outline points per ring

# ------------------------------------------------------------------ real-scale details (cm)
EDGE_R = 0.8         # rounded top arris of the stones
EDGE_STEPS = 5
FOOT_CHAMFER = 0.3   # chamfer at the stone foot
BATTER = 0.45        # side inset at the foot (the cleft sides lean in slightly)
CROWN = 0.25         # crown of the top surface
UNDULATION = 0.13    # amplitude of each of three gentle waves in the top
TOP_RINGS = (0.88, 0.73, 0.56, 0.38, 0.19)
LEDGE = 0.2          # flat bedding ledge beyond the stone's top outline
TOE = 0.9            # bedding toe run per cm of bedding height
UNDER = 1.5          # bedding top ring this far under the stone

# ------------------------------------------------------------------ finishes
STONE_ROUGH = 0.80
BED_NAME = 'compacted_sand_grit_bedding'
BED_SRGB = '544c41'
BED_ROUGH = 0.93
STONE_PERIOD = 0.18  # m per 512 px period (about 28 px/cm)
BED_PERIOD = 0.20
HALF = 512
# Stone colours chosen so the stones read mid grey / warm buff under the catalogue lighting (the
# palette swatches 95938a / bba988 rendered almost white); the enum keeps its grey / warm meaning.
STONE_SRGB = {'gray_stone': '605f59', 'warm_stone': '7b6d55'}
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
    return [(x + inset * nx, y + inset * ny) for (x, y), (nx, ny) in zip(pts, nrm)]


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


def _cum(pts):
    s = [0.0]
    for j in range(len(pts)):
        p, q = pts[j], pts[(j + 1) % len(pts)]
        s.append(s[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    return s


# ------------------------------------------------------------------ parts
def stone_geometry(o, h, t, seed):
    """One stepping stone about (0, 0): verts, faces, meta and ring data for UVs."""
    rng = Random(seed * 7 + 3)
    waves = []
    for _ in range(3):
        ang = rng.uniform(0, TAU)
        lam = rng.uniform(18.0, 38.0)
        waves.append((math.cos(ang) * TAU / lam, math.sin(ang) * TAU / lam, rng.uniform(0, TAU)))

    def relief(x, y, s):
        und = sum(UNDULATION * math.sin(kx * x + ky * y + ph) for kx, ky, ph in waves)
        return CROWN * (1 - s * s) + und * min(1.0, (1 - s) / .3)

    nrm = inward_normals(o)
    edge = offset(o, nrm, EDGE_R)
    tops = [([(x * s, y * s) for x, y in edge], [relief(x * s, y * s, s) for x, y in edge]) for s in TOP_RINGS]
    peak = max(max(max(zs) for _, zs in tops), relief(0.0, 0.0, 0.0), 0.0)
    zt = h - peak                 # top arris height; the highest point of the crown is at h
    zb = h - t                    # stone underside (= bedding top)
    side_top = zt - EDGE_R
    prof = [(BATTER + FOOT_CHAMFER, zb), (BATTER, zb + FOOT_CHAMFER),
            (.45 * BATTER, zb + FOOT_CHAMFER + .5 * (side_top - zb - FOOT_CHAMFER)), (0.0, side_top)]
    for k in range(1, EDGE_STEPS + 1):
        ang = math.pi / 2 * k / EDGE_STEPS
        prof.append((EDGE_R * (1 - math.cos(ang)), side_top + EDGE_R * math.sin(ang)))
    rings = [([(0.0, 0.0)], zb)]
    for ins, z in prof:
        rings.append((offset(o, nrm, ins), z))
    for pts, zs in tops:
        rings.append((pts, [zt + z for z in zs]))
    rings.append(([(0.0, 0.0)], zt + relief(0.0, 0.0, 0.0)))
    verts, faces, meta = sweep(rings)
    # Profile arc length per ring (for the side UV v coordinate).
    plen = [0.0, 0.0]
    for (i0, z0), (i1, z1) in zip(prof, prof[1:]):
        plen.append(plen[-1] + math.hypot(i1 - i0, z1 - z0))
    plen += [plen[-1]] * (len(rings) - len(plen))
    return verts, faces, meta, plen, _cum(o)


def bed_geometry(o, hb):
    nrm = inward_normals(o)
    prof = [(-(LEDGE + TOE * hb), 0.0), (-(LEDGE + .62 * TOE * hb), .24 * hb), (-(LEDGE + .30 * TOE * hb), .62 * hb),
            (-(LEDGE + .09 * TOE * hb), .91 * hb), (-LEDGE, hb), (UNDER, hb)]
    rings = [([(0.0, 0.0)], 0.0)]
    for ins, z in prof:
        rings.append((offset(o, nrm, ins), z))
    rings.append(([(0.0, 0.0)], hb))
    verts, faces, meta = sweep(rings)
    return verts, faces, meta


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


def layout(w, d, h, t):
    """Parts in finished cm: list of dicts (name, verts, faces, role, uv per face corner)."""
    sx, sy = w / DESIGN_W, d / DESIGN_D
    hb = h - t
    shapes = [outline(spec, sx, sy) for spec in STONES]
    beds_local = [bed_geometry(o, hb) for o in shapes]
    toe = []
    for o in shapes:
        nrm = inward_normals(o)
        toe.append(_extent(offset(o, nrm, -(LEDGE + TOE * hb))))
    xs = _fit_centres([spec[5] * sx for spec in STONES], [e[0] for e in toe], [e[1] for e in toe], -w / 2, w / 2)
    # Even pitch along the path, front stone on the front edge and rear stone on the rear edge.
    y0 = -d / 2 - toe[0][2]
    y3 = d / 2 - toe[-1][3]
    ys = [y0 + (y3 - y0) * k / (len(STONES) - 1) + Y_JITTER[k] * sy for k in range(len(STONES))]
    parts = []
    for k, (spec, o, (bv, bf, bm)) in enumerate(zip(STONES, shapes, beds_local)):
        cx, cy = xs[k], ys[k]
        seed = spec[4]
        rng = Random(seed + 11)
        phi = rng.uniform(0, TAU)
        ou, ov = rng.uniform(0, 1), rng.uniform(0, 1)
        sv, sf, sm, plen, arc = stone_geometry(o, h, t, seed)
        cphi, sphi = math.cos(phi), math.sin(phi)
        k_stone = EXPORT_TILE / (2 * STONE_PERIOD)

        def planar(x, y, kk):
            return ((x * cphi + y * sphi) / 100 * kk + ou, (-x * sphi + y * cphi) / 100 * kk + ov)

        uv = []
        for f, info in zip(sf, sm):
            nz = face_normal(sv, f)[2]
            if abs(nz) > .55:
                uv.append([planar(sv[v][0], sv[v][1], k_stone) for v in f])
            else:
                uv.append([(arc[step] / 100 * k_stone + ou, plen[ring] / 100 * k_stone + ov) for ring, step in info])
        parts.append(dict(name='individual_stepping_stone', role='stone',
                          verts=[(x + cx, y + cy, z) for x, y, z in sv], faces=sf, uv=uv))
        k_bed = EXPORT_TILE / (2 * BED_PERIOD)
        buv = [[planar(bv[v][0], bv[v][1], k_bed) for v in f] for f in bf]
        parts.append(dict(name='compacted_bedding', role='bed',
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


def stone_maps(seed):
    """Fine-grained natural stone: rgb multipliers (mean 1) and slopes (sx, sy)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    broad = _noise(rng, 70)
    cloud = _noise(rng, 20)
    mottle = _noise(rng, 4.5)
    grain = _noise(rng, .9)
    dark = _ramp(_noise(rng, 1.3), 2.0, 2.7)
    light = _ramp(_noise(rng, 1.0), 2.2, 2.8)
    warm = _noise(rng, 30)
    shade = 1 + .010 * broad + .014 * cloud + .028 * mottle + .065 * grain - .30 * dark + .16 * light
    shade = shade / shade.mean()
    hue = np.array([1.0, .45, -.35])
    rgb = shade[:, :, None] * (1 + .006 * np.clip(warm, 0, None)[:, :, None] * hue[None, None, :])
    gx1, gy1 = _grad(grain)
    gx2, gy2 = _grad(mottle)
    gx3, gy3 = _grad(cloud)
    pits = _ramp(_noise(rng, 1.4), 2.25, 2.9)
    gx4, gy4 = _grad(-pits)
    sx = .035 * gx1 + .09 * gx2 + .03 * gx3 + .03 * gx4
    sy = .035 * gy1 + .09 * gy2 + .03 * gy3 + .03 * gy4
    return np.clip(rgb, .55, 1.35), sx, sy


def bed_maps(seed):
    """Compacted sand and fine grit: grains of a few mm in a finer matrix."""
    import numpy as np
    rng = np.random.default_rng(seed)
    g = _noise(rng, 1.7)
    grains = _ramp(g, .2, 1.0)
    tone = _noise(rng, 2.2)
    fine = _noise(rng, .8)
    broad = _noise(rng, 40)
    shade = .90 + .10 * grains * (1 + .35 * tone) + .09 * fine + .03 * broad
    shade = shade / shade.mean()
    warm = _noise(rng, 3.5)
    hue = np.array([1.0, .25, -.6])
    rgb = shade[:, :, None] * (1 + .04 * (warm * grains)[:, :, None] * hue[None, None, :])
    gx1, gy1 = _grad(grains + .15 * tone)
    gx2, gy2 = _grad(fine)
    sx = .20 * gx1 + .08 * gx2
    sy = .20 * gy1 + .08 * gy2
    return np.clip(rgb, .5, 1.4), sx, sy


def _lin(hexcode):
    out = []
    for i in (0, 2, 4):
        c = int(hexcode[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return out


def _principled(mat):
    return next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')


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
    rgb, sx, sy = maps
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
    srgb = STONE_SRGB.get(key, STONE_SRGB['gray_stone'])
    scale, shift = calibration(n, (w, d, h))
    to_m = lambda q: tuple((q[k] / 100 - shift[k]) / scale[k] for k in range(3))
    mats = {'stone': material(key, srgb, STONE_ROUGH, stone_maps(4190 + (0 if key == 'gray_stone' else 7))),
            'bed': material(BED_NAME, BED_SRGB, BED_ROUGH, bed_maps(4199))}
    for part in layout(w, d, h, t):
        verts, faces = part['verts'], part['faces']
        ob = b.create(part['name'], [to_m(v) for v in verts], faces, mats[part['role']].name, smooth=True)
        me = ob.data
        sharp = sharp_edges(verts, faces)
        _edge_attr(me, 'sharp_edge', [frozenset((e.vertices[0], e.vertices[1])) in sharp for e in me.edges])
        layer = me.uv_layers.new(name=AUTHORED_UV)
        k = 0
        for corners in part['uv']:
            for u, v in corners:
                layer.data[k].uv = (u, v)
                k += 1
        me.update()
