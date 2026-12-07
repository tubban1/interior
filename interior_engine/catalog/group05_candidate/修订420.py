"""INT-B-420 厚板花园台阶：三级天然花岗岩厚踏板（前缘出挑、防滑锯槽），坐在一体浇筑的阶梯形浅暖灰混凝土基座上。

Thick-slab garden steps, W (X) x D (Y) x H (Z), front = local -Y, standing on the ground; the
contract box is [-W/2, -D/2, 0] .. [W/2, D/2, H].  This revision replaces the shared recipe (three
separate concrete boxes with gaps between them, slabs with a chevron print) with the way such steps
are built:

* Base: ONE stepped cast-concrete mass (a closed prism of the stepped section, extruded across the
  width), so the supports read as a single stepped plinth with no slits between blocks.  Its sides
  are flush with the slab ends and its back is flush with the top slab (c11: the 6 mm set-back
  read as slabs sticking out sideways in the rear view).  Slab ends and base sides only meet
  along the bevelled arrises, so the joint is a small V line and no faces overlap.
* Treads: three natural granite slabs of thickness_cm, each bedded on its seat of the base.  Every
  slab has a deliberate 2.5 cm front nosing over the riser below and runs back to the next riser
  (the slab back meets the riser face, the slab underside meets the seat: opposite-facing contact,
  no overlap); the top slab runs to the back of the box.  Rise = H / 3, going = D / 3.
* Anti-slip: two sawn grooves (7 mm wide, 4 mm deep) cut into each slab top behind the nosing,
  running the full width, in the stone itself (no inset strips).
* Real-scale eased arrises: 4 mm on the slab edges, 1 mm on the groove lips, 6 mm on the convex
  edges of the cast base (2 mm on its ground edges); concave edges are not bevelled (bevel
  weights), so nothing grows into a neighbouring part.  Shading is flat; n-gon caps are triangulated by Blender's polyfill; the bevel is
  frozen in this module so UVs can be authored on the final faces.

Finishes (generated here from seeded numpy noise; nothing downloaded):
* Stone (primary_material_ref): a flamed granite (c11 rewrite; the c10 warped-cell mosaic read
  as blurry camouflage at 45 cm).  Crystals are a two-size periodic Voronoi mosaic (4.4 and
  2.2 mm) of white and grey feldspar and translucent grey quartz with anti-aliased, straight-ish
  walls and a thin darker seam, overlaid with small black biotite flakes (1.3-1.6 mm, mildly
  clustered) and a few hornblende grains.  The normal map gives every crystal its own facet tilt
  (flamed faces catch the light crystal by crystal), quartz sits lower and mica is a pit.
  gray_stone is a light grey granite, warm_stone a buff granite.  One period is 16 cm over
  512 px (32 px/cm), laid 2 x 2 in the exporter's 1024 px tile so its half-tile cross-fade
  changes nothing.  UVs are authored per face in physical
  units (layer AUTHORED_UV) on the final, bevelled faces, the same scale on every face; every slab
  gets its own rotation and offset.  Roughness 0.78.
* Base: a light warm-grey fine cast concrete / floated render (c11: stronger, visible cement
  clouds and mottle, sand grain, pale and dark aggregate specks, sparse blow holes) with relief,
  one period 32 cm over 512 px (16 px/cm).  Roughness 0.86.

All lengths are centimetres in the finished frame and are mapped back through the stored contract
calibration, so the default fit and the calibrated fit used for edited parameters both land exactly
on the contract box.  width/depth/height set the outline, rise and going; thickness_cm sets the slab
thickness; nosing, grooves, joints and bevels keep their real size.
"""
import hashlib
import json
import math
from pathlib import Path

STEPS = 3
NOSE = 2.5            # front overhang of each slab over the riser below
SIDE_SET = 0.0        # base sides flush with the slab ends (one clean side plane, joint = arris V)
REAR_SET = 0.0        # base back flush with the top slab back (sits tight against a terrace)
GROOVES = ((3.5, 0.7), (6.0, 0.7))   # (distance of the groove front from the slab front, width)
GROOVE_DEPTH = 0.4
TREAD_EASE = 0.40
GROOVE_WEIGHT = 0.25  # groove lips get 1 mm
BASE_EASE = 0.60      # 6 mm arris on the cast base
FOOT_WEIGHT = 0.35    # ground edges of the base only 2 mm
SEGMENTS = 3

AUTHORED_UV = 'authored_m'
TEX_PX = 1024
STONE_IMG_M = 0.32    # one 1024 px image = 2 x 2 periods of 16 cm: 32 px/cm
BASE_IMG_M = 0.64     # one 1024 px image = 2 x 2 periods of 32 cm: 16 px/cm
VERSION = 'int-b-420-c11'

STONE_ROUGH = .78
BASE_NAME = 'stepped_base_cast_concrete'
BASE_SRGB = 'bcb9b1'
BASE_ROUGH = .86
STONE_TINT = {'gray_stone': '7f7c75', 'warm_stone': 'a08e71'}


# ------------------------------------------------------------------------------ calibration
def fit_of(n, dims):
    """Scale and shift (metres) the runtime applies when a parameter is edited."""
    scale, shift = [1., 1., 1.], [0., 0., 0.]
    try:
        ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
        scale = [float(s) for s in ref['fit_scale']]
        shift = [float(o) * float(d) / 100 for o, d in zip(ref['fit_offset_relative'], dims)]
    except (OSError, KeyError, ValueError):
        pass
    return scale, shift


def _hash01(*key):
    h = hashlib.sha256(':'.join(str(k) for k in key).encode()).digest()
    return [b / 255.0 for b in h[:6]]


# ------------------------------------------------------------------------------ layout (cm)
def prism_x(profile, x0, x1):
    """Closed prism: a (y, z) section extruded along X. verts, faces."""
    n = len(profile)
    verts = [(x, y, z) for x in (x0, x1) for y, z in profile]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return verts, faces


def tread_profile(yf, yb, zb, zt):
    """Slab section (y, z), counter-clockwise seen from +X, with the two sawn grooves in the top."""
    pts = [(yf, zb), (yb, zb), (yb, zt)]
    for off, gw in sorted(GROOVES, reverse=True):
        g0, g1 = yf + off, yf + off + gw
        pts += [(g1, zt), (g1, zt - GROOVE_DEPTH), (g0, zt - GROOVE_DEPTH), (g0, zt)]
    pts.append((yf, zt))
    return pts


def layout(w, d, h, t):
    """Parts in finished cm: dicts(name, verts, faces, role, zone)."""
    rise = h / STEPS
    going = d / STEPS
    t = max(1.0, min(float(t), rise - 1.0))
    yr = [-d / 2 + NOSE + j * going for j in range(STEPS)]          # riser faces of the base
    parts = []
    for j in range(STEPS):
        zt = (j + 1) * rise
        zb = zt - t
        yf = yr[j] - NOSE
        yb = yr[j + 1] if j + 1 < STEPS else d / 2
        assert yb - yf > GROOVES[-1][0] + GROOVES[-1][1] + 2, 'slab too shallow'
        v, f = prism_x(tread_profile(yf, yb, zb, zt), -w / 2, w / 2)
        zone = [(yf + off, yf + off + gw, zt - GROOVE_DEPTH) for off, gw in GROOVES]
        parts.append(dict(name=f'granite_tread_slab.{j}', verts=v, faces=f, role='stone', zone=zone,
                          ease=TREAD_EASE))
    yB = d / 2 - REAR_SET
    sec = [(yr[0], 0.0), (yB, 0.0), (yB, h - t)]
    for j in range(STEPS - 1, 0, -1):
        seat = (j + 1) * rise - t
        below = j * rise - t
        sec += [(yr[j], seat), (yr[j], below)]
    sec.append((yr[0], rise - t))
    v, f = prism_x(sec, -(w / 2 - SIDE_SET), w / 2 - SIDE_SET)
    parts.append(dict(name='stepped_concrete_base', verts=v, faces=f, role='base', zone=[], ease=BASE_EASE))
    return parts


def edge_weights(verts, faces, zone):
    """Bevel weight per undirected edge: 1 convex, GROOVE_WEIGHT on groove lips, FOOT_WEIGHT on the
    ground edges, 0 concave."""
    def normal(f):
        p = [verts[i] for i in f]
        nx = ny = nz = 0.0
        for a, b in zip(p, p[1:] + p[:1]):
            nx += (a[1] - b[1]) * (a[2] + b[2])
            ny += (a[2] - b[2]) * (a[0] + b[0])
            nz += (a[0] - b[0]) * (a[1] + b[1])
        L = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        return (nx / L, ny / L, nz / L)

    def centre(f):
        return tuple(sum(verts[i][k] for i in f) / len(f) for k in range(3))
    # orient faces outward using the solid's centroid is unsafe for stepped sections; use winding:
    # prism_x builds caps and sides with a consistent winding, which recalc may flip globally only.
    info = [(normal(f), centre(f)) for f in faces]
    vol = 0.0
    for f in faces:
        p0 = verts[f[0]]
        for a, b in zip(f[1:-1], f[2:]):
            p1, p2 = verts[a], verts[b]
            vol += (p0[0] * (p1[1] * p2[2] - p1[2] * p2[1]) - p0[1] * (p1[0] * p2[2] - p1[2] * p2[0])
                    + p0[2] * (p1[0] * p2[1] - p1[1] * p2[0]))
    sign = 1.0 if vol > 0 else -1.0
    adj = {}
    for fi, f in enumerate(faces):
        for a, b in zip(f, f[1:] + f[:1]):
            adj.setdefault(frozenset((a, b)), []).append(fi)
    out = {}
    for key, fs in adj.items():
        assert len(fs) == 2, 'open edge'
        (n1, c1), (_, c2) = info[fs[0]], info[fs[1]]
        dot = sign * sum(n1[k] * (c2[k] - c1[k]) for k in range(3))
        if dot >= -1e-9:
            out[key] = 0.0
            continue
        a, b = (verts[i] for i in key)
        lip = any(all(g0 - 1e-6 <= p[1] <= g1 + 1e-6 and p[2] >= zl - 1e-6 for p in (a, b)) for g0, g1, zl in zone)
        foot = all(abs(p[2]) < 1e-6 for p in (a, b))
        out[key] = GROOVE_WEIGHT if lip else FOOT_WEIGHT if foot else 1.0
    return out


def face_uv(verts, f, nrm, rot, off, img_cm):
    """Per-face box projection in cm, rotated/offset per part, in units of one texture image."""
    ax = max(range(3), key=lambda k: abs(nrm[k]))
    ua, va = ((1, 2), (0, 2), (0, 1))[ax]
    c, s = math.cos(rot), math.sin(rot)
    out = []
    for i in f:
        u, v = verts[i][ua], verts[i][va]
        out.append(((c * u - s * v) / img_cm + off[0], (s * u + c * v) / img_cm + off[1]))
    return out


# ------------------------------------------------------------------------------ textures (numpy)
def _lin(hexcode):
    out = []
    for i in (0, 2, 4):
        c = int(hexcode[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return out


def _to_srgb(a):
    import numpy as np
    a = np.clip(a, 0, 1)
    return np.where(a <= .0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - .055)


def _noise(rng, c, n):
    """Periodic smooth isotropic noise, unit std, correlation length c px."""
    import numpy as np
    k = np.fft.fftfreq(n)
    filt = np.exp(-.5 * ((2 * math.pi * k[None, :] * c) ** 2 + (2 * math.pi * k[:, None] * c) ** 2))
    f = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * filt).real
    return (f - f.mean()) / (f.std() + 1e-12)


def _blur(a, sigma):
    import numpy as np
    n = a.shape[0]
    k = np.fft.fftfreq(n)
    g = np.exp(-2 * (math.pi * sigma) ** 2 * (k[None, :] ** 2 + k[:, None] ** 2))
    return np.fft.ifft2(np.fft.fft2(a) * g).real


def _voronoi(rng, n, m, warp=0.0, warp_c=5.0):
    """Periodic jittered-grid Voronoi with m x m cells over n px.

    Returns (nearest id, second id, F1, F2) per pixel.  A smooth low-amplitude warp (correlation
    warp_c px) bends the cell walls slightly so the crystals are irregular polygons with clean,
    straight-ish edges (no pixel-scale raggedness)."""
    import numpy as np
    cell = n / m
    jit = rng.uniform(.10, .90, (m, m, 2))
    y, x = np.mgrid[:n, :n].astype(np.float64) + .5
    if warp:
        y = y + warp * cell * _noise(rng, warp_c, n)
        x = x + warp * cell * _noise(rng, warp_c, n)
    ci, cj = np.floor(y / cell).astype(int), np.floor(x / cell).astype(int)
    f1 = np.full((n, n), np.inf)
    f2 = np.full((n, n), np.inf)
    id1 = np.zeros((n, n), int)
    id2 = np.zeros((n, n), int)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            ii, jj = ci + di, cj + dj
            wi, wj = ii % m, jj % m
            dist = np.hypot(y - (ii + jit[wi, wj, 0]) * cell, x - (jj + jit[wi, wj, 1]) * cell)
            ident = wi * m + wj
            c1 = dist < f1
            c2 = ~c1 & (dist < f2)
            f2 = np.where(c1, f1, np.where(c2, dist, f2))
            id2 = np.where(c1, id1, np.where(c2, ident, id2))
            f1 = np.where(c1, dist, f1)
            id1 = np.where(c1, ident, id1)
    return id1, id2, f1, f2


def _edge_mix(v, id1, id2, f1, f2, width=.7):
    """Per-cell value v[id] with anti-aliased walls (half-and-half exactly on a wall)."""
    import numpy as np
    t = np.clip((f2 - f1) / width, 0, 1)
    wgt = .5 + .5 * t
    if v.ndim == 1:
        return wgt * v[id1] + (1 - wgt) * v[id2]
    return wgt[..., None] * v[id1] + (1 - wgt[..., None]) * v[id2]


GRANITE = {
    # mineral: (fraction, linear lightness, spread, rgb hue)
    'gray_stone': {'feldspar': (.64, 1.26, .045, (1.008, 1.0, .985)),
                   'feldspar_grey': (.15, 1.10, .045, (1.0, 1.0, .995)),
                   'quartz': (.21, .60, .08, (.985, 1.0, 1.025)),
                   'mica': (.075, .085, .25, (1.0, 1.0, 1.04)),
                   'hornblende': (.025, .30, .12, (.99, 1.0, 1.0))},
    'warm_stone': {'feldspar': (.62, 1.22, .05, (1.05, .995, .90)),
                   'feldspar_grey': (.16, 1.08, .06, (1.10, .97, .86)),
                   'quartz': (.22, .70, .08, (1.0, 1.0, 1.0)),
                   'mica': (.06, .12, .25, (1.04, 1.0, .95)),
                   'hornblende': (.02, .34, .12, (1.02, 1.0, .96))},
}


def granite_maps(key, seed, n=TEX_PX // 2):
    """Flamed granite, one periodic n x n block: linear rgb multiplier (mean 1) and slopes (sx, sy).

    Crystals are a two-size Voronoi mosaic (about 4.4 mm and 2.2 mm at 32 px/cm) of white and
    grey feldspar and translucent grey quartz, with anti-aliased walls and a thin darker seam
    between crystals; small black biotite flakes (about 1.3 mm) and a few hornblende grains are
    laid over it.  The relief is that of a flamed face: every crystal is a small facet with its own
    tilt (crystal faces catch the light one by one), quartz sits slightly lower, mica is a pit."""
    import numpy as np
    rng = np.random.default_rng(seed)
    mins = GRANITE.get(key, GRANITE['gray_stone'])

    def crystals(m, kinds):
        id1, id2, f1, f2 = _voronoi(rng, n, m, .16, 6.0)
        count = m * m
        p = np.array([mins[k][0] for k in kinds])
        cls = rng.choice(len(kinds), size=count, p=p / p.sum())
        lum = np.array([mins[kinds[c]][1] for c in cls]) * (1 + rng.standard_normal(count) * np.array([mins[kinds[c]][2] for c in cls]))
        hue = np.array([mins[kinds[c]][3] for c in cls])
        quartz = np.array([kinds[c] == 'quartz' for c in cls], float)
        tilt = rng.standard_normal((count, 2)) * .10
        return dict(lum=_edge_mix(lum, id1, id2, f1, f2), hue=_edge_mix(hue, id1, id2, f1, f2),
                    quartz=_edge_mix(quartz, id1, id2, f1, f2),
                    sx=tilt[id1, 0], sy=tilt[id1, 1], seam=np.exp(-((f2 - f1) / .8) ** 2), id=id1)
    kinds = ('feldspar', 'feldspar_grey', 'quartz')
    coarse = crystals(36, kinds)                     # ~14 px = 4.4 mm
    fine = crystals(72, kinds)                       # ~7 px = 2.2 mm
    patch = _noise(rng, 22, n) + .9 * rng.standard_normal(36 * 36)[coarse['id']]
    mask = (patch > .55).astype(float)               # ~30 % of the area in finer grains
    mask = _blur(mask, .5)

    def mix(k):
        a, b = coarse[k], fine[k]
        if a.ndim == 3:
            return a * (1 - mask[..., None]) + b * mask[..., None]
        return a * (1 - mask) + b * mask
    lum, hue, quartz = mix('lum'), mix('hue'), mix('quartz')
    sx, sy, seam = mix('sx'), mix('sy'), mix('seam')
    # inside the crystals: milky cleavage in feldspar, a soft translucent gradient in quartz
    fine_n = _noise(rng, .9, n)
    soft_n = _noise(rng, 3.5, n)
    lum = lum * (1 + (1 - quartz) * (.030 * fine_n + .025 * soft_n) + quartz * (.07 * soft_n + .015 * fine_n))
    lum = lum * (1 - .085 * seam)
    # dark minerals: biotite flakes (anti-aliased Voronoi cells, slightly clustered) and hornblende
    id1, id2, f1, f2 = _voronoi(rng, n, 100, .22, 3.0)   # ~5 px = 1.6 mm cells
    cnt = 100 * 100
    cluster = _noise(rng, 18, n)
    cl_cell = np.zeros(cnt)
    np.add.at(cl_cell, id1.ravel(), cluster.ravel())
    cl_cell /= np.maximum(np.bincount(id1.ravel(), minlength=cnt), 1)
    u = rng.random(cnt)
    pm, ph = mins['mica'][0], mins['hornblende'][0]
    thr = 1 / (1 + np.exp(-1.4 * cl_cell))            # mild clustering, same overall fraction
    thr = thr / thr.mean()
    is_mica = (u < pm * thr).astype(float)
    is_horn = ((u >= pm * thr) & (u < (pm + ph) * thr)).astype(float)
    # flakes are a little smaller than their cells: shrink by an inner distance threshold
    shrink = np.clip((f2 - f1 - .6) / .9, 0, 1)
    a_m = _edge_mix(is_mica, id1, id2, f1, f2) * (.35 + .65 * shrink)
    a_h = _edge_mix(is_horn, id1, id2, f1, f2) * (.35 + .65 * shrink)
    dm = mins['mica'][1] * (1 + mins['mica'][2] * _noise(rng, 1.2, n))
    dh = mins['hornblende'][1] * (1 + mins['hornblende'][2] * _noise(rng, 2.0, n))
    lum = lum * (1 - a_m - a_h) + dm * a_m + dh * a_h
    hue = hue * (1 - (a_m + a_h)[..., None]) + np.array(mins['mica'][3])[None, None, :] * (a_m + a_h)[..., None]
    # flamed face: the flame spalls tiny flakes off the crystals, leaving 0.2-0.4 mm pits whose
    # little shadows give the top its matt, gritty read at arm's length
    pit = np.zeros((n, n))
    idx = rng.integers(0, n, (int(n * n * .045), 2))
    np.add.at(pit, (idx[:, 0], idx[:, 1]), rng.uniform(.5, 1.0, len(idx)))
    pit = np.clip(_blur(pit, .55) * 2 * math.pi * .55 ** 2, 0, 1)
    lum = lum * (1 - .36 * pit * (1 - a_m))
    # a whisper of large-scale tone, periodic with the block so the wrap stays seamless
    lum = lum * (1 + .018 * _noise(rng, 60, n))
    lum = _blur(lum, .32)
    lum = lum / lum.mean()
    rgb = lum[..., None] * hue
    rgb = rgb / rgb.reshape(-1, 3).mean(0)[None, None, :]
    # relief: per-crystal facets, quartz lower, mica pits, seams as fine grooves, plus grit
    height = -.9 * quartz - 1.4 * (a_m + .5 * a_h) - .8 * seam + .35 * fine_n - 1.2 * pit
    gx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * .5
    gy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * .5
    k = math.sqrt(float((gx ** 2 + gy ** 2).mean())) or 1.0
    facet = 1 - .7 * (a_m + a_h)
    sxx = .11 * gx / k + sx * facet
    syy = .11 * gy / k + sy * facet
    return np.clip(rgb, .03, 2.2), sxx, syy


def concrete_maps(seed, n=TEX_PX // 2, period_cm=BASE_IMG_M * 50):
    """Fine cast concrete / floated render: linear rgb multiplier (mean 1) and slopes (sx, sy).

    Soft cloudy mottle of the cement (a few cm), a finer patchiness, visible sand grain and small
    pale and dark aggregate specks (0.5-2 mm), and sparse pinholes (blow holes, 1-3 mm)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    f = np.fft.fftfreq(n)
    kx, ky = np.meshgrid(f, f)
    kk = np.hypot(kx, ky) * n

    def field(k0, k1=None):
        spec = np.fft.fft2(rng.standard_normal((n, n)))
        filt = np.exp(-(kk / k0) ** 2)
        if k1:
            filt = filt * (1 - np.exp(-(kk / k1) ** 2))
        out = np.real(np.fft.ifft2(spec * filt))
        out -= out.mean()
        return out / (out.std() + 1e-9)

    def spots(per_cm2, sigma_px, signed):
        count = max(1, int(per_cm2 * period_cm * period_cm))
        img = np.zeros((n, n))
        idx = rng.integers(0, n, (count, 2))
        amp = rng.uniform(.45, 1.0, count)
        if signed:
            amp = amp * np.where(rng.uniform(0, 1, count) < .55, -1.0, 1.0)
        np.add.at(img, (idx[:, 0], idx[:, 1]), amp)
        g = np.exp(-2 * (math.pi * sigma_px) ** 2 * (kx ** 2 + ky ** 2))
        return np.real(np.fft.ifft2(np.fft.fft2(img) * g)) * (2 * math.pi * sigma_px ** 2)

    px_cm = n / period_cm
    cloud = field(period_cm / 5.0)            # ~5 cm clouds of cement tone
    mottle = field(period_cm / 1.6, period_cm / 4.0)
    grain = field(n / 2.2)
    sand = spots(9.0, .035 * px_cm, True) + .7 * spots(3.0, .07 * px_cm, True)
    pale = np.clip(spots(.9, .06 * px_cm, False), 0, 1)
    pits = np.clip(spots(.16, .055 * px_cm, False) + .8 * spots(.05, .10 * px_cm, False), 0, 1)
    hue = field(period_cm / 4.0)
    shade = 1 + .060 * cloud + .034 * mottle + .040 * grain + .085 * sand + .10 * pale - .34 * pits
    shade = np.clip(shade / shade.mean(), .45, 1.35)
    rgb = shade[:, :, None] * (1 + .008 * hue[:, :, None] * np.array([1.0, 0.0, -1.0])[None, None, :])
    height = .25 * mottle + .30 * grain + .35 * sand + .2 * pale - 1.1 * pits
    gx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * .5
    gy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * .5
    k = math.sqrt(float((gx ** 2 + gy ** 2).mean())) or 1.0
    return rgb, .13 * gx / k, .13 * gy / k


def texture_arrays(srgb, maps):
    """1024 px base colour (sRGB values) and normal (encoded) arrays, 2 x 2 periods."""
    import numpy as np
    rgb, sx, sy = maps
    tint = np.array(_lin(srgb))
    col = _to_srgb(tint[None, None, :] * rgb)
    nrm = np.stack([-sx, -sy, np.ones_like(sx)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    return np.tile(col, (2, 2, 1)), np.tile(nrm * .5 + .5, (2, 2, 1))


def material(name, srgb, rough, maps):
    import bpy
    import numpy as np
    old = bpy.data.materials.get(name)
    if old is not None:
        if old.get('int_b_420') == VERSION + srgb:
            return old
        old.name = name + '.superseded'
    mat = bpy.data.materials.new(name)
    mat['int_b_420'] = VERSION + srgb
    mat.use_nodes = True
    nt = mat.node_tree
    p = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED')
    col, nrm = texture_arrays(srgb, maps)
    s = col.shape[0]
    tex = np.ones((s, s, 4), np.float32)
    tex[:, :, :3] = col
    img = bpy.data.images.new('Texture_' + name + '_420', width=s, height=s, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = img
    node.extension = 'REPEAT'
    nt.links.new(node.outputs['Color'], p.inputs['Base Color'])
    tex[:, :, :3] = nrm
    nimg = bpy.data.images.new('Relief_' + name + '_420', width=s, height=s, alpha=False, is_data=True)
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
    for key, value in (('Coat Weight', 0.0), ('Sheen Weight', 0.0), ('Transmission Weight', 0.0),
                       ('Emission Strength', 0.0), ('Specular IOR Level', .4)):
        if key in p.inputs:
            p.inputs[key].default_value = value
    mat.diffuse_color = (*_lin(srgb), 1)
    mat.roughness = rough
    return mat


def export_tile(mat):
    """Tile (m) the glTF step divides AUTHORED_UV by for this material."""
    try:
        from interior_engine.export import gltf_materials
        return float(gltf_materials.tile_size_m(mat))
    except Exception:
        return .25


# ------------------------------------------------------------------------------ build
def build(n, b):
    import bpy
    w, d, h = [float(v) for v in b.dims]
    t = float(b.params.get('thickness_cm', 8.0))
    key = str(b.params.get('primary_material_ref', 'gray_stone'))
    srgb = STONE_TINT.get(key)
    if srgb is None:
        from .geometry import PALETTE
        srgb = PALETTE.get(key, '95938a')
    scale, shift = fit_of(n, b.dims)
    to_m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    to_cm = lambda co: tuple((co[k] * scale[k] + shift[k]) * 100 for k in range(3))
    seed = 4200 + (0 if key == 'gray_stone' else 17)
    mats = {'stone': material(key, srgb, STONE_ROUGH, granite_maps(key, seed)),
            'base': material(BASE_NAME, BASE_SRGB, BASE_ROUGH, concrete_maps(4231))}
    img_cm = {'stone': STONE_IMG_M * 100, 'base': BASE_IMG_M * 100}
    for part in layout(w, d, h, t):
        verts, faces, role = part['verts'], part['faces'], part['role']
        mat = mats[role]
        ob = b.create(part['name'], [to_m(v) for v in verts], faces, mat.name, recalc=True)
        me = ob.data
        weights = edge_weights(verts, faces, part['zone'])
        attr = me.attributes.get('bevel_weight_edge') or me.attributes.new('bevel_weight_edge', 'FLOAT', 'EDGE')
        attr.data.foreach_set('value', [weights[frozenset(e.vertices)] for e in me.edges])
        me.update()
        mod = ob.modifiers.new('eased_arris', 'BEVEL')
        mod.width = part['ease'] / 100 / max(scale)
        mod.segments = SEGMENTS
        mod.profile = .5
        mod.limit_method = 'WEIGHT'
        if hasattr(mod, 'edge_weight'):
            mod.edge_weight = 'bevel_weight_edge'
        mod.use_clamp_overlap = True
        mod.harden_normals = False
        tri = ob.modifiers.new('ngon_triangles', 'TRIANGULATE')
        tri.min_vertices = 5
        for attr_name, value in (('quad_method', 'BEAUTY'), ('ngon_method', 'BEAUTY')):
            if hasattr(tri, attr_name):
                setattr(tri, attr_name, value)
        # Freeze the bevel here so the UVs are authored on the final faces: every face, bevel
        # facets included, gets its own projection at the true physical scale (no UV stretched
        # across a 1-4 mm arris between two different projections).
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(graph), depsgraph=graph,
                                               preserve_all_data_layers=True)
        ob.modifiers.clear()
        old = ob.data
        ob.data = mesh
        bpy.data.meshes.remove(old)
        bw = mesh.attributes.get('bevel_weight_edge')
        if bw is not None:
            mesh.attributes.remove(bw)
        r = _hash01('420', part['name'])
        rot, off = r[0] * 2 * math.pi, (r[1], r[2])
        k = export_tile(mat)           # the exporter divides by its tile: final UV = image units
        cms = [to_cm(v.co) for v in mesh.vertices]
        layer = mesh.uv_layers.get(AUTHORED_UV) or mesh.uv_layers.new(name=AUTHORED_UV)
        for poly in mesh.polygons:
            vids = [mesh.loops[li].vertex_index for li in poly.loop_indices]
            uvs = face_uv(cms, vids, tuple(poly.normal), rot, off, img_cm[role])
            for li, (u, v) in zip(poly.loop_indices, uvs):
                layer.data[li].uv = (u * k, v * k)
        mesh.update()
