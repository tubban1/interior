"""INT-B-382 open gazebo: four timber posts on stone footings, a post-and-beam ring with knee braces,
and a framed hip roof with a real covering.

Construction (plan square, centred on the origin; the gazebo stands on the floor at z = 0):
* Stone footings carry square posts. Each post stops at the top of the ring beam: nothing from
  the posts reaches the roof. Four beams frame between the posts (their ends bear on the post
  faces, their tops are flush with the post tops) and a 45-degree knee brace joins every post
  to each of its two beams.
* Roof frame: four hip rafters run from the post tops up to a short hanging king post under the
  apex, one common rafter per roof face runs from the beam to the king post and two jack rafters
  per face run from the beam to the hip rafters. Every rafter has a bird's-mouth seat on the beam
  or post top and a plumb-cut tail that ends against the fascia.
* A fascia ring (one mitred, closed solid) closes the rafter tails all round, so the eave shows a
  real edge thickness. Roof boarding of panel_thickness_cm lies on the rafters and is flush with
  the fascia face.
* The covering is a field of individual tapered wooden shingles in staggered courses with keyways
  between them, cut along the hips. Each hip is covered by a two-board hip cap whose ends are
  trimmed flush with the eave lines; the caps run into a square finial plinth with a small
  hipped cap at the apex. Nothing pierces the covering.

Materials: the contract's oiled_ash (frame, fascia, boarding and the shingles, i.e. the roof-panel
slot's default, keeping the light Nordic palette) and smoked_oak (hip caps and finial), plus a light cast-stone footing. All are generated here as periodic images (grain,
pores, mottle) with a matching relief that the export bakes into a normal map; nothing is
downloaded. Grain coordinates (metres) are written per face along each part's length.

All lengths are centimetres in the finished frame and are mapped back through the stored contract
calibration, so the default fit and the calibrated fit used for edited parameters both land
exactly on the contract box. Member sections keep their real sizes when the outline changes; the
roof pitch follows from height, post spacing and boarding thickness. A post spacing that would put
the posts outside the roof (spacing > width - 36 cm) is limited to width - 36 cm.
"""
import math
from random import Random

AUTHORED_UV = 'authored_m'   # exporter uses this layer (metres) instead of its own projection
R2 = math.sqrt(2.0)

# -- footings, posts, beams ---------------------------------------------------------------
PIER = 26.0          # footing plan size
PIER_H = 12.0        # footing height above the floor
POST = 14.0          # square post
BEAM_W = 12.0        # ring beam width (1 cm in from both post faces)
BEAM_D = 14.0        # ring beam depth
BEAM_UNDERSIDE = .68 # beam underside as a share of the overall height (headroom)
BRACE = 9.0          # knee brace section
BRACE_RUN = 48.0     # horizontal (= vertical) run of a knee brace
EMBED = .3           # tenon depth of braces into posts and beams
# -- roof frame ---------------------------------------------------------------------------
D_COM = 11.0         # common / jack rafter depth (vertical)
W_COM = 5.0          # common / jack rafter width
D_HIP = 14.0         # hip rafter depth (vertical)
HIP_HALF = 3.0       # hip rafter half width
KP_HALF = 8.0        # king post half width (room for four hips and four commons)
KP_DROP = 34.0       # king post shaft below the roof boarding
KP_POINT = 6.0       # pyramidal drop at its foot
OVH_MIN = 18.0       # least distance from post centre to roof edge
# -- eave -----------------------------------------------------------------------------------
DRIP = 1.5           # shingles project this far past the fascia face
FASCIA_T = 2.5       # fascia board thickness
FASCIA_BELOW = 1.0   # fascia runs this far below the (deeper) hip rafter tails
# -- covering ---------------------------------------------------------------------------
SH_EXP = 11.5        # shingle exposure along the slope
SH_TB = 1.5          # butt thickness
SH_TH = .45          # thickness at the top of the exposed part
SH_GAP = .25         # gap between courses (plan)
SH_KEY = .5          # keyway between shingles
SH_W = (10.5, 20.5)  # shingle width range
HIP_GAP = .3         # shingles stop this far from the hip line (under the hip cap)
CAP_HALF = 6.5       # hip cap half width (plan, across the hip)
CAP_T = 2.2          # hip cap board thickness (vertical)
CAP_LIFT = .1        # clearance above the shingle butts
# -- finial ---------------------------------------------------------------------------------
FIN_ABOVE = 15.0     # finial top above the boarding top at the apex
FIN_B = 10.5         # plinth half width (wider than where the four caps would meet)
CAP_END = .8         # caps end this far inside the plinth faces
PLINTH_UP = 5.5      # plinth top above the boarding top at the apex
HAT_HALF = 13.0      # finial cap half width
HAT_SKIRT = 2.0
HAT_TOP = 1.0        # half width of the small flat top

EASE = {'pier': (1.2, 1), 'post': (.6, 2), 'beam': (.5, 2), 'brace': (.4, 2), 'rafter': (.3, 2),
        'kingpost': (.4, 2), 'fascia': (.3, 2), 'boarding': (.2, 1), 'shingle': (.12, 1),
        'cap': (.25, 2), 'finial': (.3, 2)}


# ------------------------------------------------------------------------------ primitives
def _box(lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    fs = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return vs, fs


def _prism(cap_a, cap_b):
    """Closed solid between two polygons with the same vertex count (corresponding vertices)."""
    n = len(cap_a)
    vs = list(cap_a) + list(cap_b)
    fs = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    fs += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return vs, fs


def _layered(rows):
    """Closed solid from rows of cross-section polygons: rows[j][i] = vertex i of station j.
    Only the two end rows are capped (end polygons may be any simple polygon)."""
    n = len(rows[0])
    vs = [p for row in rows for p in row]
    fs = [tuple(reversed(range(n))), tuple((len(rows) - 1) * n + i for i in range(n))]
    for j in range(len(rows) - 1):
        a, b = j * n, (j + 1) * n
        fs += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
    return vs, fs


def _clip(poly, a, b, c):
    """Sutherland-Hodgman: keep the part of a convex polygon where a*s + b*r <= c."""
    out = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp <= 0:
            out.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def _tidy(poly, tol=.5):
    """Drop vertices closer than tol to their neighbour and vertices that are (nearly) in line with
    their neighbours. Clipping close to a corner otherwise leaves a sliver edge that the bevel turns
    into degenerate, inside-out corners. Every remaining point lies inside the clip region, so the
    polygon only shrinks."""
    pts = list(poly)
    changed = True
    while changed and len(pts) >= 3:
        changed = False
        for i in range(len(pts)):
            p, q, r = pts[i - 1], pts[i], pts[(i + 1) % len(pts)]
            near = math.hypot(q[0] - r[0], q[1] - r[1]) < tol
            ex, ey = r[0] - p[0], r[1] - p[1]
            span = math.hypot(ex, ey)
            off = abs(ex * (q[1] - p[1]) - ey * (q[0] - p[0])) / span if span > 1e-9 else 0.0
            if near or off < .05:
                del pts[i]
                changed = True
                break
    return pts


def _area(poly):
    return .5 * abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1])))


# ------------------------------------------------------------------------------ layout
class Roof:
    """Roof planes. r = max(|x|, |y|) is the distance from the centre measured square to the eaves."""

    def __init__(self, w, h, spacing, thickness):
        self.w, self.h, self.t = w, h, thickness
        self.S = min(spacing, w - 2 * OVH_MIN)
        S = self.S
        self.R_EAVE = w / 2
        self.R_FO = self.R_EAVE - DRIP
        self.R_FI = self.R_FO - FASCIA_T
        self.R_BI = S / 2 - BEAM_W / 2
        self.R_BO = S / 2 + BEAM_W / 2
        self.z_bt = BEAM_UNDERSIDE * h + BEAM_D
        self.z_s0 = h - FIN_ABOVE          # boarding top at the apex
        tan = .4
        for _ in range(8):
            cos = 1 / math.sqrt(1 + tan * tan)
            z_su0 = self.z_s0 - thickness / cos
            tan = (z_su0 - D_COM - self.z_bt) / self.R_BI
        tan = min(max(tan, .18), .70)
        cos = 1 / math.sqrt(1 + tan * tan)
        self.tan, self.cos = tan, cos
        self.tv = thickness / cos         # vertical boarding thickness
        self.z_su0 = self.z_s0 - self.tv
        # A clamped pitch keeps the rafters seated by moving the beam instead.
        self.z_bt = self.z_su0 - D_COM - self.R_BI * tan
        self.z_bu = self.z_bt - BEAM_D

    def su(self, r):
        """Underside of the boarding."""
        return self.z_su0 - r * self.tan

    def st(self, r):
        """Top of the boarding."""
        return self.z_su0 + self.tv - r * self.tan


FACES = [((0.0, -1.0), (1.0, 0.0)), ((1.0, 0.0), (0.0, 1.0)), ((0.0, 1.0), (-1.0, 0.0)), ((-1.0, 0.0), (0.0, -1.0))]


def _plan(face, r, s, z):
    (nx, ny), (tx, ty) = FACES[face]
    return (r * nx + s * tx, r * ny + s * ty, z)


def layout(w, d, h, spacing, thickness):
    """All parts in centimetres: (name, verts, faces, finish, ease key, grain vector or None)."""
    R = Roof(w, h, spacing, thickness)
    S = R.S
    parts = []

    def add(name, mesh, finish, ease, grain):
        parts.append((name, mesh[0], mesh[1], finish, ease, grain))

    corners = [(sx, sy) for sy in (-1, 1) for sx in (-1, 1)]
    # Footings and posts.
    for sx, sy in corners:
        cx, cy = sx * S / 2, sy * S / 2
        add('stone footing', _box((cx - PIER / 2, cy - PIER / 2, 0), (cx + PIER / 2, cy + PIER / 2, PIER_H)),
            'stone', 'pier', None)
        add('post', _box((cx - POST / 2, cy - POST / 2, PIER_H), (cx + POST / 2, cy + POST / 2, R.z_bt)),
            'ash', 'post', (0, 0, 1))
    # Ring beams framed between the posts; tops flush with the post tops.
    inner = S / 2 - POST / 2
    for face in range(4):
        a = _plan(face, R.R_BI, -inner, 0)
        b = _plan(face, R.R_BO, inner, 0)
        lo = (min(a[0], b[0]), min(a[1], b[1]), R.z_bu)
        hi = (max(a[0], b[0]), max(a[1], b[1]), R.z_bt)
        (nx, ny), (tx, ty) = FACES[face]
        add('ring beam', _box(lo, hi), 'ash', 'beam', (tx, ty, 0))
    # Knee braces: in the vertical plane of each beam, from the post face up to the beam underside.
    run = min(BRACE_RUN, .2 * S)
    diag = BRACE * R2
    for face in range(4):
        for end in (-1, 1):
            # local u: along the beam from the post face toward mid-span; lateral: across the beam.
            u0 = end * inner
            def P(u, z, lat):
                return _plan(face, S / 2 + lat, u0 - end * u, z)
            z0 = R.z_bu - run
            outline = [(-EMBED, z0 - EMBED), (run + EMBED, R.z_bu + EMBED), (run + EMBED - diag, R.z_bu + EMBED),
                       (-EMBED, z0 - EMBED + diag)]
            cap_a = [P(u, z, -BRACE / 2) for u, z in outline]
            cap_b = [P(u, z, BRACE / 2) for u, z in outline]
            (tx, ty) = FACES[face][1]
            g = (-end * tx / R2, -end * ty / R2, 1 / R2)
            add('knee brace', _prism(cap_a, cap_b), 'ash', 'brace', g)
    # Common and jack rafters (bird's mouth over the beam, plumb tail against the fascia).
    jack = round(.22 * S, 1)
    for face in range(4):
        (nx, ny) = FACES[face][0]
        for u, kind in ((0.0, 'common rafter'), (-jack, 'jack rafter'), (jack, 'jack rafter')):
            caps = []
            for s in (u - W_COM / 2, u + W_COM / 2):
                r_end = KP_HALF - EMBED if kind == 'common rafter' else abs(s) + HIP_HALF * R2 - EMBED
                zl = lambda r: R.su(r) - D_COM
                top = lambda r: R.su(r) + .03
                prof = [(R.R_FI, zl(R.R_FI)), (R.R_BO, zl(R.R_BO)), (R.R_BO, R.z_bt), (R.R_BI, R.z_bt),
                        (r_end, zl(r_end)), (r_end, top(r_end)), (R.R_FI, top(R.R_FI))]
                caps.append([_plan(face, r, s, z) for r, z in prof])
            add(kind, _prism(caps[0], caps[1]), 'ash', 'rafter', (nx, ny, -R.tan))
    # Hip rafters: three lateral rows (side, hip line, side), each an 8-point profile along the hip.
    # Seat from where the rafter first crosses the beams to the outer post corner.
    a1, a2 = R.R_BI - HIP_HALF / R2, S / 2 + POST / 2
    zb = lambda a: R.su(a) - D_HIP
    for sx, sy in corners:
        rows = []
        for l in (-HIP_HALF, 0.0, HIP_HALF):
            k = abs(l) / R2
            a_in, a_out = KP_HALF - EMBED - k, R.R_FI - k
            top = lambda a: R.su(a + k) + .05
            prof = [(a_out, zb(a_out)), (a2, zb(a2)), (a2, R.z_bt), (a1, R.z_bt), (a1, zb(a1)), (a_in, zb(a_in)),
                    (a_in, top(a_in)), (a_out, top(a_out))]
            rows.append([(sx * (a + l / R2), sy * (a - l / R2), z) for a, z in prof])
        add('hip rafter', _layered(rows), 'ash', 'rafter', (sx / R2, sy / R2, -R.tan / R2))
    # Hanging king post under the apex.
    zk = R.z_su0 - KP_DROP
    q = KP_HALF
    sq = [(-q, -q), (q, -q), (q, q), (-q, q)]
    vs = [(x, y, R.su(q) + .04) for x, y in sq] + [(0, 0, R.z_su0 + .04)] + [(x, y, zk) for x, y in sq] + [(0, 0, zk - KP_POINT)]
    fs = [(4, 0, 1), (4, 1, 2), (4, 2, 3), (4, 3, 0)] + [(i, 5 + i, 5 + (i + 1) % 4, (i + 1) % 4) for i in range(4)]
    fs += [(9, 5 + (i + 1) % 4, 5 + i) for i in range(4)]
    add('king post', (vs, fs), 'ash', 'kingpost', (0, 0, 1))
    # Fascia ring: one closed mitred solid, top cut to the roof pitch.
    z_fb = R.su(R.R_FI) - D_HIP - FASCIA_BELOW
    ring = lambda r: [(-r, -r), (r, -r), (r, r), (-r, r)]
    vs = ([(x, y, z_fb) for x, y in ring(R.R_FO)] + [(x, y, z_fb) for x, y in ring(R.R_FI)]
          + [(x, y, R.su(R.R_FO)) for x, y in ring(R.R_FO)] + [(x, y, R.su(R.R_FI)) for x, y in ring(R.R_FI)])
    fs = []
    for i in range(4):
        j = (i + 1) % 4
        fs += [(i, j, 8 + j, 8 + i), (4 + j, 4 + i, 12 + i, 12 + j), (4 + i, 4 + j, j, i), (8 + i, 8 + j, 12 + j, 12 + i)]
    add('fascia', (vs, fs), 'ash', 'fascia', None)
    # Roof boarding: a pyramid shell of panel_thickness_cm, flush with the fascia face.
    rf = R.R_FO
    vs = [(0, 0, R.su(0))] + [(x, y, R.su(rf)) for x, y in ring(rf)] + [(0, 0, R.st(0))] + [(x, y, R.st(rf)) for x, y in ring(rf)]
    fs = [(0, 1 + (i + 1) % 4, 1 + i) for i in range(4)] + [(5, 6 + i, 6 + (i + 1) % 4) for i in range(4)]
    fs += [(1 + i, 1 + (i + 1) % 4, 6 + (i + 1) % 4, 6 + i) for i in range(4)]
    add('roof boarding', (vs, fs), 'ash', 'boarding', None)
    # Shingles: per face, staggered courses of tapered shingles clipped along the hips.
    e = SH_EXP * R.cos
    r_min = FIN_B - 1.5
    for face in range(4):
        (nx, ny) = FACES[face][0]
        vs, fs = [], []
        rng = Random(382 * 7 + face)
        k = 0
        while True:
            r_out = R.R_EAVE - k * e
            r_in = max(r_out - e + SH_GAP, r_min)
            if r_out <= r_min + .5:
                break
            s = -r_out - rng.uniform(0, SH_W[1])
            while s < r_out:
                wdt = rng.uniform(*SH_W)
                s0, s1 = s, s + wdt - SH_KEY
                s += wdt
                poly = [(s0, r_in), (s1, r_in), (s1, r_out), (s0, r_out)]
                poly = _clip(poly, 1, -1, -HIP_GAP)    # s <= r - gap
                if len(poly) >= 3:
                    poly = _clip(poly, -1, -1, -HIP_GAP)   # -s <= r - gap
                if len(poly) >= 3:
                    poly = _tidy(poly)
                if len(poly) < 3 or _area(poly) < 6.0:
                    continue
                thick = lambda r: SH_TH + (SH_TB - SH_TH) * (r - r_in) / (r_out - r_in)
                base = len(vs)
                vs += [_plan(face, r, ss, R.st(r)) for ss, r in poly]
                vs += [_plan(face, r, ss, R.st(r) + thick(r)) for ss, r in poly]
                m = len(poly)
                fs.append(tuple(base + i for i in reversed(range(m))))
                fs.append(tuple(base + m + i for i in range(m)))
                fs += [(base + i, base + (i + 1) % m, base + m + (i + 1) % m, base + m + i) for i in range(m)]
            k += 1
        add('shingles', (vs, fs), 'ash', 'shingle', (nx, ny, 0))
    # Hip caps: two boards on the hip, trimmed flush with both eave lines, ending in the finial plinth.
    lift = SH_TB + CAP_LIFT
    for sx, sy in corners:
        rows = []
        for l in (-CAP_HALF, 0.0, CAP_HALF):
            k = abs(l) / R2
            a_in, a_out = FIN_B - CAP_END - k, R.R_EAVE - k
            P = lambda a, up: (sx * (a + l / R2), sy * (a - l / R2), R.st(a + k) + lift + up * CAP_T)
            rows.append([P(a_in, 0), P(a_out, 0), P(a_out, 1), P(a_in, 1)])
        add('hip cap', _layered(rows), 'oak', 'cap', (sx / R2, sy / R2, -R.tan / R2))
    # Finial: plinth seated on the roof planes, then a small hipped cap.
    b = FIN_B
    z_pt = R.z_s0 + PLINTH_UP
    vs = [(0, 0, R.st(0) + .3)] + [(x, y, R.st(b) + .3) for x, y in ring(b)] + [(x, y, z_pt) for x, y in ring(b)]
    fs = [(0, 1 + (i + 1) % 4, 1 + i) for i in range(4)] + [(1 + i, 1 + (i + 1) % 4, 5 + (i + 1) % 4, 5 + i) for i in range(4)]
    fs.append((5, 6, 7, 8))
    add('finial plinth', (vs, fs), 'oak', 'finial', (0, 0, 1))
    vs = ([(x, y, z_pt) for x, y in ring(HAT_HALF)] + [(x, y, z_pt + HAT_SKIRT) for x, y in ring(HAT_HALF)]
          + [(x, y, h) for x, y in ring(HAT_TOP)])
    fs = [(3, 2, 1, 0), (8, 9, 10, 11)]
    for tier in (0, 4):
        fs += [(tier + i, tier + (i + 1) % 4, tier + 4 + (i + 1) % 4, tier + 4 + i) for i in range(4)]
    add('finial cap', (vs, fs), 'oak', 'finial', (0, 0, 1))
    return parts, R


# ------------------------------------------------------------------------------ grain UVs
def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _unit(a):
    n = math.sqrt(_dot(a, a))
    return (a[0] / n, a[1] / n, a[2] / n) if n > 1e-12 else (0.0, 0.0, 0.0)


def face_frames(verts, faces, grain):
    """Per face (u, v) unit axes: u is the part's grain projected into the face (or the longest edge
    for end grain), v is across it in the face plane."""
    frames = []
    for f in faces:
        pts = [verts[i] for i in f]
        n = (0.0, 0.0, 0.0)
        for p, q in zip(pts, pts[1:] + pts[:1]):
            n = (n[0] + (p[1] - q[1]) * (p[2] + q[2]), n[1] + (p[2] - q[2]) * (p[0] + q[0]), n[2] + (p[0] - q[0]) * (p[1] + q[1]))
        n = _unit(n)
        g = _unit(grain) if grain else None
        if g is None or abs(_dot(g, n)) > .9:
            g = max((_sub(q, p) for p, q in zip(pts, pts[1:] + pts[:1])), key=lambda v: _dot(v, v))
        g = _unit(_sub(g, tuple(_dot(g, n) * c for c in n)))
        frames.append((g, _unit(_cross(n, g))))
    return frames


# ------------------------------------------------------------------------------ finishes
def _srgb_lin(hexcode):
    out = []
    for i in (0, 2, 4):
        c = int(hexcode[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return out


def _field(rng, n, su, sv):
    """Periodic smooth noise (n x n, unit std); su / sv are correlation lengths in tile units along
    the columns (u) and rows (v)."""
    import numpy as np
    k = np.fft.fftfreq(n) * n
    ku, kv = k[None, :], k[:, None]
    filt = np.exp(-.5 * ((2 * math.pi * ku * su) ** 2 + (2 * math.pi * kv * sv) ** 2))
    f = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * filt).real
    return (f - f.mean()) / (f.std() + 1e-9)


def _wood_maps(seed, rings, n=512, wander=1.1):
    """Shade multipliers (mean 1) and relief (0..1) for straight-grained timber; grain along u."""
    import numpy as np
    rng = np.random.default_rng(seed)
    v = (np.arange(n) / n)[:, None] * np.ones((1, n))
    warp = _field(rng, n, .22, .06)
    phase = rings * v + wander * warp
    f = phase - np.floor(phase)
    late = np.exp(-((f - .78) / .07) ** 2) + .5 * np.exp(-((f - .9) / .03) ** 2)
    width = 1 + .35 * _field(rng, n, .3, .25)                    # rings vary in strength
    late = late * np.clip(width, .4, 1.8)
    pores = np.clip(_field(rng, n, .018, .0016) - 1.1, 0, None)  # short dark vessel streaks
    fibre = _field(rng, n, .05, .003)
    tone = _field(rng, n, .18, .12)
    shade = 1 - .17 * late - .11 * pores + .025 * fibre + .045 * tone
    shade = shade / shade.mean()
    relief = .65 * late / max(late.max(), 1e-6) + .35 * np.clip(pores, 0, 1)
    return np.clip(shade, .6, 1.25), 1 - relief


def _stone_maps(seed, n=256):
    import numpy as np
    rng = np.random.default_rng(seed)
    cloud = _field(rng, n, .12, .12)
    grit = _field(rng, n, .004, .004)
    pits = np.clip(_field(rng, n, .006, .006) - 1.6, 0, None)
    shade = 1 + .05 * cloud + .035 * grit - .25 * pits
    shade = shade / shade.mean()
    return np.clip(shade, .6, 1.2), np.clip(.5 + .2 * grit - pits, 0, 1)


def _material(name, hexcode, roughness, maps, bump_strength, bump_distance, warm=0.0):
    """Principled material with an image base colour and an image relief through a Bump node."""
    import bpy
    import numpy as np
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    p = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED')
    shade, relief = maps
    s = shade.shape[0]
    # A byte image stores sRGB-encoded values, so the palette colour goes in as sRGB code values.
    # (c05-r2 wrote the linearised colour, which darkened and oversaturated every finish; with sRGB
    # values the factory's reimport check finds the baked texture means on the palette colours.)
    tint = np.array([int(hexcode[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
    rgb = tint[None, None, :] * shade[:, :, None]
    if warm:
        # Darker cells (latewood, pores) are a little warmer, as in oiled timber.
        rgb = rgb * (1 + warm * (1 - shade)[:, :, None] * np.array([.25, 0, -.45], np.float32)[None, None, :])
    tex = np.ones((s, s, 4), np.float32)
    tex[:, :, :3] = np.clip(rgb, 0, 1)
    img = bpy.data.images.new('Texture_' + mat.name, width=s, height=s, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = img
    nt.links.new(node.outputs['Color'], p.inputs['Base Color'])
    tex[:, :, :3] = np.repeat(relief[:, :, None], 3, axis=2)
    himg = bpy.data.images.new('Relief_' + mat.name, width=s, height=s, alpha=False, is_data=True)
    himg.colorspace_settings.name = 'Non-Color'
    himg.pixels.foreach_set(tex.ravel())
    himg.pack()
    hnode = nt.nodes.new('ShaderNodeTexImage')
    hnode.image = himg
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = bump_strength
    bump.inputs['Distance'].default_value = bump_distance
    nt.links.new(hnode.outputs['Color'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Metallic'].default_value = 0
    p.inputs['Roughness'].default_value = roughness
    mat.diffuse_color = (*_srgb_lin(hexcode), 1)
    return mat.name


def finishes(b):
    from .geometry import PALETTE
    layout_mat = b.layout.get('material', {}) if isinstance(b.layout, dict) else {}
    ash_key = str(layout_mat.get('proposed_default') or 'oiled_ash')
    oak_key = str(layout_mat.get('alternative') or 'smoked_oak')
    return {
        'ash': _material(ash_key, PALETTE.get(ash_key, 'd3bc95'), .56, _wood_maps(3821, 56, wander=.8), .35, .0006, warm=1.0),
        'oak': _material(oak_key, PALETTE.get(oak_key, '816749'), .68, _wood_maps(3822, 34), .45, .0008, warm=.6),
        'stone': _material('cast_stone_footing', 'bcb6a8', .86, _stone_maps(3823), .3, .0005),
    }


def fit_of(n, dims):
    """Scale and shift (metres) that the runtime applies to this item when a parameter is edited."""
    from .runtime import definition
    ref = definition(n)['calibration']
    return list(ref['fit_scale']), [r * d / 100 for r, d in zip(ref['fit_offset_relative'], dims)]


def build(n, b):
    w, d, h = b.dims
    spacing = float(b.params.get('post_spacing_cm', 260.0))
    thickness = float(b.params.get('panel_thickness_cm', 2.2))
    scale, shift = fit_of(n, b.dims)
    to_m = lambda p: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(p))
    mats = finishes(b)
    parts, _roof = layout(w, d, h, spacing, thickness)
    for name, verts, faces, finish, ease, grain in parts:
        ob = b.create(name, [to_m(v) for v in verts], faces, mats[finish], recalc=True)
        me = ob.data
        frames = face_frames(verts, faces, grain)
        layer = me.uv_layers.new(name=AUTHORED_UV)
        for poly in me.polygons:
            gu, gv = frames[poly.index]
            for li in poly.loop_indices:
                p = verts[me.loops[li].vertex_index]
                layer.data[li].uv = (_dot(p, gu) / 100, _dot(p, gv) / 100)
        width, segments = EASE[ease]
        mod = ob.modifiers.new('eased_edge', 'BEVEL')
        mod.width = width / 100 / max(scale)
        mod.segments = segments
        mod.limit_method = 'ANGLE'
        mod.angle_limit = math.radians(30)
        # Shingles keep plain flat shading: hardened custom normals on their thin, acute (hip-cut)
        # corners turned against the faces.
        mod.harden_normals = ease != 'shingle'
