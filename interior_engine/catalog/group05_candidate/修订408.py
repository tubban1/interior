"""成卷墙纸（立放）：牛皮纸卷芯、连续缠绕的卷体（端面为细密螺旋层线）、自然卷曲的纸头。

A roll of wallpaper standing on its end, W x D x H (default 18 x 18 x 53 cm): the roll width is
the 53 cm wallpaper width (height_cm), and the plan box holds the roll plus its loose outer layer.
Front = local -Y; the roll stands on the floor at z = 0 and the contract box is
[-W/2, -D/2, 0] .. [W/2, D/2, H].

Construction, as a wound roll actually is:
* Kraft core: a 5 cm spiral-wound cardboard tube (the contract's 内卷芯直径 detail), 3 mm wall,
  its ends set 1 mm back from the paper ends with 0.4 mm rounded arrises.
* Wound body: one closed lathe solid from the core (0.2 mm clearance) to the roll radius,
  0.35 x the smaller plan side: a 12.6 cm double roll in the default 18 cm box (a single 10 m
  roll is 10-12 cm; the box cannot hold a thinner roll without the tail springing out more than
  6 cm). It is larger in an elongated box, so the loose tail never has to stand more than about
  6.5 cm off the roll, and always 5 mm inside the short side. Its two end faces are flat and flush (no terraces); they carry a
  separate "wound edge" finish whose texture coordinates are polar, so the layer lines are a true
  continuous Archimedean spiral of 0.6 mm pitch (radius grows one layer per turn) with slightly
  darker hairline gaps, the sage printed face as a line on the outer side of every layer and
  crisp-edged winding-tension bands of 3-10 layers (2-6 mm), alternately a shade tighter and
  looser, strong enough to read as rings under the top light of a catalogue shot. The
  outer arrises of the ends are rounded 0.6 mm, the bore arrises 0.3 mm.
* Outer layer and tail (纸头): one continuous 0.35 mm sheet of the same paper. It starts with its
  cut end lying on the body at the lift-off line (front right), makes one full turn round the roll
  0.15 mm above the body, climbs over its own cut end and then springs away from the roll as a
  loose tail that springs up to about 6 cm off the roll and curls in the winding direction (the set of a wound sheet), so it stays within a
  few centimetres of the roll. It is a ruled surface that flares slightly more at the top than at
  the bottom edge, so it is neither planar nor rigid. The free end and the sheet edges are its
  real 0.35 mm thickness. The tail's sweep is solved so the outermost points of the roll and the
  sheet touch the contract box on all four sides (the roll body touches -X and -Y, the curl +X
  and +Y); the lift-off line is -60 degrees (front right) unless an unusual plan ratio needs
  another line to reach both sides; a last per-axis correction is below 0.1 %.
* Every part is a closed solid; parts never share or cross a face (sheet 0.15 mm off the body,
  0.25 mm clearance where the tail passes over the cut end, core 0.2 mm inside the bore).

Finishes (all generated here as periodic 512 px blocks laid 2 x 2 into the 1024 px export tile,
so the export's half-tile seamless pass leaves them unchanged, each with a matching relief normal
map; nothing is downloaded):
* printed face: warm-white non-woven ground with a fine fibre mottle and a bold sage seigaiha
  (wave-fan) print of 5.3 cm fans (filled centre, four rings, ink and ground in about equal
  measure, so it reads as a printed wallpaper at catalogue and Viewer distance), slightly
  embossed; 16 cm per block (32 px per cm). The sheet's face
  coordinates run along its length (arc length), so the print follows the curl without seams.
* backing (inside of the sheet, its cut edges, the bore): plain warm-white non-woven fibre.
* wound edge (roll ends): the spiral layer lines described above.
* kraft core: mottled brown kraft board with a whole number of blocks round the tube.

All lengths are centimetres in the finished frame and are mapped back through the contract
calibration, so the default fit and the calibrated fit used for edited parameters both land
exactly on the contract box. width/depth set the roll diameter and the tail's spring, height the
roll (paper) width; thicknesses, gaps and roundings stay real-scale.
"""
import json
import math
from pathlib import Path

TAU = 2 * math.pi
AUTHORED_UV = 'authored_m'

# ------------------------------------------------------------------ real-scale sizes (cm)
CORE_OD_DEFAULT = 5.0
CORE_WALL = 0.30
CORE_RECESS = 0.10
CORE_ROUND = 0.04
CORE_GAP = 0.02
ROLL_FRAC = 0.35          # roll outside radius / smaller plan side (12.6 cm roll in an 18 cm box)
SHEET_T = 0.035           # wallpaper thickness
SHEET_GAP = 0.015         # outer layer above the wound body
END_ROUND_OUT = 0.06
END_ROUND_IN = 0.03
LIFT_CHOICES = (-60, -50, -70, -40, -80, -30, -90, -20, -100, -10, 0, 10, 20, 30)   # lift-off line, preferred first
MAX_SPRING = 6.5          # most the loose tail has to stand off the roll at its widest
RAMP_DEG = 25.0           # the sheet starts to rise this far before its own cut end
FLARE = 0.12              # tail springs 12 % further at the top edge than at the bottom edge
BODY_SEGS = 144
CORE_SEGS = 96
SHEET_STEP_DEG = 2.5
SHEET_ROWS = 6
LAYER_PITCH = 0.06        # wound layer pitch shown on the roll ends
LAYERS_PER_BLOCK = 80

# ------------------------------------------------------------------ finishes
PRINT = 'wallpaper408_seigaiha_print'
PRINT_SRGB = 'eee8dc'
PRINT_INK = '7a9283'
PRINT_ROUGH = 0.72
PRINT_BLOCK = 16.0        # cm per 512 px block
BACK = 'wallpaper408_nonwoven_backing'
BACK_SRGB = 'efebe1'
BACK_ROUGH = 0.82
BACK_BLOCK = 10.0
EDGE = 'wallpaper408_wound_edge'
EDGE_SRGB = 'd3c9b7'
EDGE_ROUGH = 0.86
KRAFT = 'wallpaper408_kraft_core'
KRAFT_SRGB = 'a08059'
KRAFT_ROUGH = 0.80
KRAFT_BLOCK = 10.0
TILE_DEFAULT = 0.25
TEX_HALF = 512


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


# ------------------------------------------------------------------ helpers
def _arc(cr, cz, rad, a0, a1, steps):
    """Points of an arc in the (r, z) plane, a0 -> a1 degrees, excluding the start point."""
    out = []
    for k in range(1, steps + 1):
        a = math.radians(a0 + (a1 - a0) * k / steps)
        out.append((cr + rad * math.cos(a), cz + rad * math.sin(a)))
    return out


def _smooth(s):
    s = min(1.0, max(0.0, s))
    return s * s * (3 - 2 * s)


def _curl(s):
    """Lift profile of the free tail: starts tangent to the roll, keeps opening towards the end."""
    s = min(1.0, max(0.0, s))
    return s * s * (1.5 - 0.5 * s)


def volume(verts, faces):
    v = 0.0
    for f in faces:
        a = verts[f[0]]
        for i in range(1, len(f) - 1):
            b, c = verts[f[i]], verts[f[i + 1]]
            v += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                  + a[2] * (b[0] * c[1] - b[1] * c[0]))
    return v / 6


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


# ------------------------------------------------------------------ layout
class Roll:
    def __init__(self, w, d, h, core_od=CORE_OD_DEFAULT):
        self.w, self.d, self.h = float(w), float(d), float(h)
        short, long_ = min(self.w, self.d), max(self.w, self.d)
        # Outside radius of the roll: 0.35 of the short side (a 12.6 cm double roll in the default
        # 18 cm box), larger in a long box so the loose tail never has to spring more than about
        # 6 cm, and always 5 mm inside the short side.
        self.rs = min(.5 * short - .5, max(ROLL_FRAC * short, (long_ - MAX_SPRING) / 2))
        self.rb = self.rs - SHEET_GAP - SHEET_T                # wound body radius
        self.rco = min(core_od / 2, .46 * self.rb)
        self.ri = self.rco + CORE_GAP
        self.cx = -self.w / 2 + self.rs
        self.cy = -self.d / 2 + self.rs
        self.c0 = SHEET_T + 2.5 * SHEET_GAP
        best = None
        for deg in LIFT_CHOICES:
            self.setup(deg)
            amp, end = self.solve()
            xm, ym = self.extent(amp, end)
            miss = max(abs(xm - self.w / 2), abs(ym - self.d / 2))
            if best is None or miss < best[0] - 1e-9:
                best = (miss, deg, amp, end)
            if miss < .01:
                break
        self.miss, deg, self.amp, self.psi_end = best
        self.setup(deg)

    def setup(self, lift_deg):
        self.lift_deg = lift_deg
        self.psi0 = math.radians(lift_deg)
        self.psi_cut = self.psi0 + TAU
        self.psi1 = self.psi_cut - math.radians(RAMP_DEG)

    # loose layer ---------------------------------------------------------
    def lift(self, psi, z, amp, psi_end):
        ramp = self.c0 * _smooth((psi - self.psi1) / (self.psi_cut - self.psi1))
        s = (psi - self.psi1) / (psi_end - self.psi1)
        return ramp + amp * (1 + FLARE * (z / self.h - .5)) * _curl(s)

    def columns(self, psi_end):
        n = max(8, int(math.ceil((psi_end - self.psi0) / math.radians(SHEET_STEP_DEG))))
        return [self.psi0 + (psi_end - self.psi0) * k / n for k in range(n + 1)]

    def curve(self, z, amp, psi_end, cols=None, inner_too=True):
        """Inner and outer plan points of the sheet at height z."""
        cols = cols or self.columns(psi_end)
        inner, outer = [], []
        hstep = 1e-4
        for psi in cols:
            rho = self.rb + SHEET_GAP + self.lift(psi, z, amp, psi_end)
            drho = (self.lift(psi + hstep, z, amp, psi_end) - self.lift(psi - hstep, z, amp, psi_end)) / (2 * hstep)
            c, s = math.cos(psi), math.sin(psi)
            px, py = self.cx + rho * c, self.cy + rho * s
            tx, ty = drho * c - rho * s, drho * s + rho * c
            m = math.hypot(tx, ty)
            nx, ny = ty / m, -tx / m
            if inner_too:
                inner.append((px, py))
            outer.append((px + nx * SHEET_T, py + ny * SHEET_T))
        return inner, outer

    def extent(self, amp, psi_end):
        """Largest x and y of the sheet (the top edge springs furthest; outer face outermost)."""
        _, outer = self.curve(self.h, amp, psi_end, inner_too=False)
        return max(p[0] for p in outer), max(p[1] for p in outer)

    def solve(self):
        def amp_for(psi_end):
            lo, hi = 0.0, 30.0
            if self.extent(hi, psi_end)[0] < self.w / 2:
                return hi
            for _ in range(32):
                mid = (lo + hi) / 2
                if self.extent(mid, psi_end)[0] > self.w / 2:
                    hi = mid
                else:
                    lo = mid
            return (lo + hi) / 2

        def miss(psi_end):
            a = amp_for(psi_end)
            return self.extent(a, psi_end)[1] - self.d / 2, a

        lo, hi = self.psi_cut + math.radians(60), self.psi_cut + math.radians(238)
        mlo, alo = miss(lo)
        if mlo >= 0:
            return alo, lo
        mhi, ahi = miss(hi)
        if mhi <= 0:
            return ahi, hi
        for _ in range(24):
            mid = (lo + hi) / 2
            m, a = miss(mid)
            if m > 0:
                hi = mid
            else:
                lo = mid
        return amp_for(lo), lo


def body_part(roll):
    ro, ri, h = roll.rb, roll.ri, roll.h
    eo, ei = END_ROUND_OUT, END_ROUND_IN
    prof = [(ri + ei, 0.0), (ro - eo, 0.0)]
    prof += _arc(ro - eo, eo, eo, -90, 0, 3)
    prof += [(ro, h - eo)]
    prof += _arc(ro - eo, h - eo, eo, 0, 90, 3)
    prof += [(ri + ei, h)]
    prof += _arc(ri + ei, h - ei, ei, 90, 180, 3)
    prof += [(ri, ei)]
    prof += _arc(ri + ei, ei, ei, 180, 270, 3)[:-1]
    kinds = []
    for i in range(len(prof)):
        (r0, _), (r1, _) = prof[i], prof[(i + 1) % len(prof)]
        if abs(r0 - ro) < 1e-9 and abs(r1 - ro) < 1e-9:
            kinds.append('wall')
        elif abs(r0 - ri) < 1e-9 and abs(r1 - ri) < 1e-9:
            kinds.append('bore')
        else:
            kinds.append('end')
    n, P = BODY_SEGS, len(prof)
    verts = []
    for j in range(n):
        a = roll.psi0 + TAU * j / n
        c, s = math.cos(a), math.sin(a)
        for r, z in prof:
            verts.append((roll.cx + r * c, roll.cy + r * s, z))
    faces, corners, mats = [], [], []
    for j in range(n):
        for i in range(P):
            i2 = (i + 1) % P
            cs = [(i, j), (i, j + 1), (i2, j + 1), (i2, j)]
            faces.append(tuple(cc[1] % n * P + cc[0] for cc in cs))
            corners.append(cs)
            mats.append(kinds[i])
    if volume(verts, faces) < 0:
        faces = [tuple(reversed(f)) for f in faces]
        corners = [list(reversed(c)) for c in corners]
    return dict(name='wound_wallpaper_body', verts=verts, faces=faces, corners=corners, kinds=mats, prof=prof)


def core_part(roll):
    ro, ri = roll.rco, roll.rco - CORE_WALL
    z0, z1, e = CORE_RECESS, roll.h - CORE_RECESS, CORE_ROUND
    prof = [(ri + e, z0), (ro - e, z0)]
    prof += _arc(ro - e, z0 + e, e, -90, 0, 3)
    prof += [(ro, z1 - e)]
    prof += _arc(ro - e, z1 - e, e, 0, 90, 3)
    prof += [(ri + e, z1)]
    prof += _arc(ri + e, z1 - e, e, 90, 180, 3)
    prof += [(ri, z0 + e)]
    prof += _arc(ri + e, z0 + e, e, 180, 270, 3)[:-1]
    n, P = CORE_SEGS, len(prof)
    verts = []
    for j in range(n):
        a = roll.psi0 + math.pi + TAU * j / n
        c, s = math.cos(a), math.sin(a)
        for r, z in prof:
            verts.append((roll.cx + r * c, roll.cy + r * s, z))
    faces, corners = [], []
    for j in range(n):
        for i in range(P):
            cs = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]      # i + 1 == P: unwrapped arc end
            faces.append(tuple(cc[1] % n * P + cc[0] % P for cc in cs))
            corners.append(cs)
    if volume(verts, faces) < 0:
        faces = [tuple(reversed(f)) for f in faces]
        corners = [list(reversed(c)) for c in corners]
    arc = [0.0]
    for k in range(1, P + 1):
        (r0, za), (r1, zb) = prof[k - 1], prof[k % P]
        arc.append(arc[-1] + math.hypot(r1 - r0, zb - za))
    return dict(name='kraft_core', verts=verts, faces=faces, corners=corners, prof=prof, arc=arc, r=ro)


def sheet_part(roll):
    cols = roll.columns(roll.psi_end)
    zs = [roll.h * k / SHEET_ROWS for k in range(SHEET_ROWS + 1)]
    C, K = len(cols) - 1, SHEET_ROWS
    verts, arcs = [], []
    for z in zs:
        inner, outer = roll.curve(z, roll.amp, roll.psi_end, cols)
        for side, pts in ((0, inner), (1, outer)):
            s = [0.0]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                s.append(s[-1] + math.hypot(x1 - x0, y1 - y0))
            arcs.append(s)
        for c in range(C + 1):
            verts.append((inner[c][0], inner[c][1], z))
            verts.append((outer[c][0], outer[c][1], z))

    def V(c, k, side):
        return (k * (C + 1) + c) * 2 + side

    faces, corners, kinds = [], [], []

    def add(cs, kind):
        faces.append(tuple(V(*q) for q in cs))
        corners.append(cs)
        kinds.append(kind)
    for k in range(K):
        for c in range(C):
            add([(c, k, 1), (c + 1, k, 1), (c + 1, k + 1, 1), (c, k + 1, 1)], 'face')
            add([(c, k, 0), (c, k + 1, 0), (c + 1, k + 1, 0), (c + 1, k, 0)], 'back')
    for c in range(C):
        add([(c, 0, 0), (c + 1, 0, 0), (c + 1, 0, 1), (c, 0, 1)], 'edge_b')
        add([(c, K, 0), (c, K, 1), (c + 1, K, 1), (c + 1, K, 0)], 'edge_t')
    for k in range(K):
        add([(0, k, 0), (0, k, 1), (0, k + 1, 1), (0, k + 1, 0)], 'cut0')
        add([(C, k, 0), (C, k + 1, 0), (C, k + 1, 1), (C, k, 1)], 'cut1')
    return dict(name='loose_outer_layer', verts=verts, faces=faces, corners=corners, kinds=kinds,
                arcs=arcs, zs=zs, C=C)


def parts(w, d, h, core_od=CORE_OD_DEFAULT):
    roll = Roll(w, d, h, core_od)
    out = [body_part(roll), sheet_part(roll), core_part(roll)]
    # Last per-axis correction so the outermost points sit exactly on the contract box.
    xs = [v[0] for p in out for v in p['verts']]
    ys = [v[1] for p in out for v in p['verts']]
    lo, hi = (min(xs), min(ys)), (max(xs), max(ys))
    target = ((-w / 2, w / 2), (-d / 2, d / 2))
    k = [(target[a][1] - target[a][0]) / (hi[a] - lo[a]) for a in (0, 1)]
    for p in out:
        p['verts'] = [(target[0][0] + (x - lo[0]) * k[0], target[1][0] + (y - lo[1]) * k[1], z) for x, y, z in p['verts']]
    return roll, out, k


# ------------------------------------------------------------------ UVs (authored metres)
def _auth(u_cm, v_cm, block_cm, tile):
    return (u_cm / block_cm * tile / 2, v_cm / block_cm * tile / 2)


def body_uv(part, roll, tiles):
    prof, n = part['prof'], BODY_SEGS
    out = []
    for cs, kind in zip(part['corners'], part['kinds']):
        uv = []
        for i, jj in cs:
            r, z = prof[i]
            frac = jj / n
            if kind == 'wall':
                uv.append(_auth(TAU * roll.rb * frac, z, PRINT_BLOCK, tiles[PRINT]))
            elif kind == 'bore':
                uv.append(_auth(TAU * roll.ri * frac, z, BACK_BLOCK, tiles[BACK]))
            else:
                a = r / (LAYERS_PER_BLOCK * LAYER_PITCH)
                uv.append((a * tiles[EDGE] / 2, frac * tiles[EDGE] / 2))
        out.append(uv)
    return out


def core_uv(part, tiles):
    reps = max(1, round(TAU * part['r'] / KRAFT_BLOCK))
    out = []
    for cs in part['corners']:
        uv = []
        for i, jj in cs:
            u = jj / CORE_SEGS * reps * KRAFT_BLOCK
            uv.append(_auth(u, part['arc'][i], KRAFT_BLOCK, tiles[KRAFT]))
        out.append(uv)
    return out


def sheet_uv(part, tiles):
    arcs, zs, C = part['arcs'], part['zs'], part['C']
    out = []
    for cs, kind in zip(part['corners'], part['kinds']):
        uv = []
        for c, k, side in cs:
            s = arcs[k * 2 + side][c]
            z = zs[k]
            if kind == 'face':
                uv.append(_auth(s, z, PRINT_BLOCK, tiles[PRINT]))
            elif kind in ('edge_b', 'edge_t'):
                uv.append(_auth(s, side * SHEET_T, BACK_BLOCK, tiles[BACK]))
            elif kind in ('cut0', 'cut1'):
                uv.append(_auth(side * SHEET_T, z, BACK_BLOCK, tiles[BACK]))
            else:
                uv.append(_auth(s, z, BACK_BLOCK, tiles[BACK]))
        out.append(uv)
    return out


# ------------------------------------------------------------------ textures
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


def _band(rng, n, px, lam, bw=.45):
    """Periodic band-pass noise around wavelength lam (same unit as px), unit std."""
    import numpy as np
    f = np.fft.fftfreq(n)
    fx, fy = np.meshgrid(f, f)
    fr = np.hypot(fx, fy)
    f0 = px / lam
    spec = np.fft.fft2(rng.standard_normal((n, n))) * np.exp(-((fr - f0) / (bw * f0)) ** 2)
    out = np.real(np.fft.ifft2(spec))
    return out / (out.std() or 1.0)


def _normal_from_height(hgt, px_x, px_y):
    import numpy as np
    sx = (np.roll(hgt, -1, axis=1) - np.roll(hgt, 1, axis=1)) / (2 * px_x)
    sy = (np.roll(hgt, -1, axis=0) - np.roll(hgt, 1, axis=0)) / (2 * px_y)
    nrm = np.stack([-sx, -sy, np.ones_like(sx)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    return nrm * .5 + .5


def print_maps(n=TEX_HALF, seed=408):
    """Seigaiha wave-fan print on a warm-white non-woven ground. Rows: up (v = z), columns: u."""
    import numpy as np
    rng = np.random.default_rng(seed)
    P = PRINT_BLOCK
    px = P / n
    yy, xx = (np.mgrid[:n, :n].astype(np.float64) + .5) * px
    # Fans of 5.3 cm (three across and twelve rows per block, alternate rows offset half a fan):
    # a filled centre and four bold concentric rings, ink and ground in about equal measure, so
    # the print still reads as a pattern at catalogue and Viewer distance.
    rf = P / 6.0
    rows = int(round(2 * P / rf))
    cols = int(round(P / (2 * rf)))
    best = np.full((n, n), np.inf)
    dist = np.zeros((n, n))
    for j in range(-3, rows + 4):
        cy = j * rf / 2
        off = (j % 2) * rf
        for i in range(-1, cols + 2):
            cx = i * 2 * rf + off
            d = np.hypot(xx - cx, yy - cy)
            take = (d < rf) & (cy < best)
            best = np.where(take, cy, best)
            dist = np.where(take, d, dist)
    t = dist / rf
    hw = .052                               # ring half width, fraction of the fan radius
    ink = np.clip(1 - (t - .13) * rf / px, 0, 1)          # filled centre
    for k in (.31, .50, .69, .875):
        ink = np.maximum(ink, np.clip(1 - (np.abs(t - k) - hw) * rf / px, 0, 1))
    rim = np.clip(1 - (np.abs(t - .975) - .012) * rf / px, 0, 1)   # fine outline of each fan
    cover = np.clip(.92 * ink + .55 * rim, 0, 1)
    mottle = 1 + .012 * _band(rng, n, px, .05) + .010 * _band(rng, n, px, .35) + .006 * _band(rng, n, px, 1.6)
    ground = np.array(_lin(PRINT_SRGB))[None, None, :] * mottle[:, :, None]
    inkc = np.array(_lin(PRINT_INK))[None, None, :] * (1 + .03 * _band(rng, n, px, .08))[:, :, None]
    col = ground * (1 - cover[:, :, None]) + inkc * cover[:, :, None]
    hgt = .0012 * ink + .0006 * _band(rng, n, px, .045) + .0004 * _band(rng, n, px, .2)
    return np.clip(col, 0, 1), _normal_from_height(hgt, px, px)


def back_maps(n=TEX_HALF, seed=1408):
    import numpy as np
    rng = np.random.default_rng(seed)
    px = BACK_BLOCK / n
    shade = 1 + .018 * _band(rng, n, px, .035) + .014 * _band(rng, n, px, .25) + .008 * _band(rng, n, px, 1.2)
    col = np.array(_lin(BACK_SRGB))[None, None, :] * shade[:, :, None]
    hgt = .0007 * _band(rng, n, px, .03) + .0005 * _band(rng, n, px, .15)
    return np.clip(col, 0, 1), _normal_from_height(hgt, px, px)


def edge_maps(n=TEX_HALF, seed=2408):
    """Wound roll end: columns = radius (LAYERS_PER_BLOCK layers per block), rows = one turn.

    phase = layers * x - y, so iso-phase lines are an Archimedean spiral on the polar UVs."""
    import numpy as np
    rng = np.random.default_rng(seed)
    m = LAYERS_PER_BLOCK
    Y, X = (np.mgrid[:n, :n].astype(np.float64) + .5) / n
    phase = m * X - Y
    frac = phase - np.floor(phase)
    lay_px = n / m
    dgap = np.minimum(frac, 1 - frac) * lay_px
    gap = np.clip(1 - (dgap - .45) / .9, 0, 1)
    # printed face of every wrap: a sage line about a fifth of the layer thick on its outer side
    inkline = np.clip(1 - (np.abs(frac - .82) * lay_px - .70) / .8, 0, 1)
    # winding-tension bands: groups of 3-10 layers wound alternately a shade tighter and looser read as
    # concentric rings with crisp edges (a function of radius only, so the turn wraps seamlessly)
    edges, pos = [], 0
    while pos < m:
        edges.append(pos)
        pos += int(rng.integers(3, 11))
    edges = np.array(edges + [m], dtype=np.float64)
    nb = len(edges) - 1
    tones = np.where(np.arange(nb) % 2 == 0, 1.0, -1.0) * (.55 + .9 * rng.random(nb))
    tones[-1] = tones[0] = .5 * (tones[0] + tones[-1])
    tones /= tones.std() or 1
    L = X * m
    idx = np.clip(np.searchsorted(edges, L, side='right') - 1, 0, len(tones) - 1)
    ring = tones[idx]
    soft = np.zeros_like(X)
    for f in range(2, 9):
        soft += rng.normal(0, 1) / f * np.sin(TAU * (f * X + rng.random()))
    soft /= soft.std() or 1
    turn = .5 * np.sin(TAU * (Y + rng.random())) + .3 * np.sin(TAU * (2 * Y + rng.random()))
    ring = np.clip(ring, -2.2, 2.2)
    shade = (1 + .19 * ring + .03 * soft + .012 * turn) * (1 - .52 * gap)
    base = np.array(_lin(EDGE_SRGB))[None, None, :]
    ink = np.array(_lin(PRINT_INK))[None, None, :]
    col = base * shade[:, :, None]
    col = col * (1 - .72 * inkline[:, :, None]) + ink * shade[:, :, None] * (.72 * inkline[:, :, None])
    hgt = -.0014 * gap + .0003 * np.sin(math.pi * frac) + .00025 * ring
    px_r = m * LAYER_PITCH / n
    return np.clip(col, 0, 1), _normal_from_height(hgt, px_r, 60 * px_r)


def kraft_maps(n=TEX_HALF, seed=3408):
    import numpy as np
    rng = np.random.default_rng(seed)
    px = KRAFT_BLOCK / n
    shade = 1 + .035 * _band(rng, n, px, .25) + .030 * _band(rng, n, px, .9) + .020 * _band(rng, n, px, .05)
    col = np.array(_lin(KRAFT_SRGB))[None, None, :] * shade[:, :, None]
    hgt = .0010 * _band(rng, n, px, .04) + .0008 * _band(rng, n, px, .2)
    return np.clip(col, 0, 1), _normal_from_height(hgt, px, px)


# ------------------------------------------------------------------ materials
def export_tile(mat):
    try:
        from interior_engine.export import gltf_materials
        return float(gltf_materials.tile_size_m(mat))
    except Exception:
        return TILE_DEFAULT


def _principled(mat):
    return next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')


def textured(name, srgb, rough, maps):
    import bpy
    import numpy as np
    mat = bpy.data.materials.get(name)
    if mat is not None and mat.use_nodes and any(nd.type == 'TEX_IMAGE' for nd in mat.node_tree.nodes):
        return export_tile(mat)
    mat = mat or bpy.data.materials.new(name)
    mat.use_nodes = True
    p = _principled(mat)
    p.inputs['Metallic'].default_value = 0.0
    p.inputs['Roughness'].default_value = rough
    for key, value in (('Coat Weight', 0.0), ('Sheen Weight', 0.0), ('Transmission Weight', 0.0),
                       ('Emission Strength', 0.0)):
        if key in p.inputs:
            p.inputs[key].default_value = value
    col, normal = maps()
    n = col.shape[0] * 2
    tex = np.ones((n, n, 4), np.float32)
    tex[:, :, :3] = np.tile(_to_srgb(col), (2, 2, 1))
    img = bpy.data.images.new('Texture_' + name, width=n, height=n, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    tree = mat.node_tree
    node = tree.nodes.new('ShaderNodeTexImage')
    node.image = img
    node.extension = 'REPEAT'
    tree.links.new(node.outputs['Color'], p.inputs['Base Color'])
    tex[:, :, :3] = np.tile(normal, (2, 2, 1))
    nimg = bpy.data.images.new('Normal_' + name, width=n, height=n, alpha=False, is_data=True)
    nimg.colorspace_settings.name = 'Non-Color'
    nimg.pixels.foreach_set(tex.ravel())
    nimg.pack()
    nnode = tree.nodes.new('ShaderNodeTexImage')
    nnode.image = nimg
    nnode.extension = 'REPEAT'
    nm = tree.nodes.new('ShaderNodeNormalMap')
    tree.links.new(nnode.outputs['Color'], nm.inputs['Color'])
    tree.links.new(nm.outputs['Normal'], p.inputs['Normal'])
    mean = [float(c) for c in col.reshape(-1, 3).mean(0)]
    mat.diffuse_color = (*mean, 1)
    return export_tile(mat)


# ------------------------------------------------------------------ build
def _edge_attr(me, name, values):
    attr = me.attributes.get(name) or me.attributes.new(name, 'BOOLEAN', 'EDGE')
    attr.data.foreach_set('value', values)
    me.update()


def core_diameter(layout):
    try:
        return float(layout['detail']['default'])
    except Exception:
        return CORE_OD_DEFAULT


def build(n, b):
    import bpy
    w, d, h = [float(v) for v in b.dims]
    scale, shift = calibration(n, (w, d, h))
    to_m = lambda q: tuple((q[k] / 100 - shift[k]) / scale[k] for k in range(3))
    tiles = {PRINT: textured(PRINT, PRINT_SRGB, PRINT_ROUGH, print_maps),
             BACK: textured(BACK, BACK_SRGB, BACK_ROUGH, back_maps),
             EDGE: textured(EDGE, EDGE_SRGB, EDGE_ROUGH, edge_maps),
             KRAFT: textured(KRAFT, KRAFT_SRGB, KRAFT_ROUGH, kraft_maps)}
    roll, plist, _ = parts(w, d, h, core_diameter(getattr(b, 'layout', None) or {}))
    body, sheet, core = plist
    specs = [
        (body, [PRINT, EDGE, BACK], {'wall': 0, 'end': 1, 'bore': 2}, body_uv(body, roll, tiles)),
        (sheet, [PRINT, BACK], {'face': 0}, sheet_uv(sheet, tiles)),
        (core, [KRAFT], {}, core_uv(core, tiles)),
    ]
    for part, mats, slot, uvs in specs:
        verts, faces = part['verts'], part['faces']
        ob = b.create(part['name'], [to_m(v) for v in verts], faces, mats[0], smooth=True)
        me = ob.data
        for extra in mats[1:]:
            me.materials.append(bpy.data.materials[extra])
        kinds = part.get('kinds')
        if kinds:
            default = 1 if len(mats) > 1 else 0
            me.polygons.foreach_set('material_index', [slot.get(k, default) for k in kinds])
        sharp = sharp_edges(verts, faces)
        _edge_attr(me, 'sharp_edge', [frozenset((e.vertices[0], e.vertices[1])) in sharp for e in me.edges])
        layer = me.uv_layers.new(name=AUTHORED_UV)
        k = 0
        for corners in uvs:
            for u, v in corners:
                layer.data[k].uv = (u, v)
                k += 1
        me.update()
