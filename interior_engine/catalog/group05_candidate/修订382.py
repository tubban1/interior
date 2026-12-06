"""INT-B-382 open gazebo: four timber posts on stone footings, a post-and-beam ring with shallow knee
braces, and a framed, low-pitched hip roof covered with lapped wooden shingles.

Construction (plan square, centred on the origin; the gazebo stands on the floor at z = 0):
* Stone footings carry square posts. Each post stops at the top of the ring beam: nothing from
  the posts reaches the roof. Four beams frame between the posts (their ends bear on the post
  faces, their tops are flush with the post tops) and a shallow knee brace joins every post to each
  of its two beams.
* Headroom. A walk-in gazebo needs about 2.1 m under everything one walks beneath, inside the fixed
  overall height. The roof pitch is therefore solved from the clear height: at the default 280 cm the
  ring beams' undersides sit at 223 cm, the fascia's underside at about 227 cm and the knee braces
  (13 cm drop over a 38 cm run) meet the posts at 210 cm, which gives a low ~10 degree hip roof. A
  taller gazebo gets both more headroom and a steeper roof; a lower one keeps the least pitch
  (0.12) and gives up headroom.
* Roof frame: four hip rafters run from the post tops up to a short hanging king post under the
  apex, one common rafter per roof face runs from the beam to the king post and two jack rafters
  per face run from the beam to the hip rafters. Every rafter has a bird's-mouth seat on the beam
  or post top and a plumb-cut tail that ends against the fascia.
* A painted fascia ring (one mitred, closed solid) closes the rafter tails all round. Roof boarding
  of panel_thickness_cm lies on the rafters and is flush with the fascia face.
* The covering is real lapped shingle work: a starter course at the eave and staggered courses of
  shingles, each course lying on the one below it and covering its upper half, so every butt
  steps up out of the roof (about 1 cm) and the joints (keyways) of neighbouring courses never line
  up. The courses are cut along the hips, and each hip is covered by a Boston hip of bent hip
  shingles that lap each other down the hip and rest on the field shingles; the hip starts with a
  starter piece and is cut flush with both eave lines at the corner. At the apex the shingles and
  hip pieces stop against a square finial post with an overhanging collar and a pyramid cap.
  Successive layers are separated by 0.4 mm, so no faces coincide and nothing interpenetrates.

Materials (all generated here as periodic images with a matching relief baked to a normal map;
nothing is downloaded): oiled_ash for the frame and boarding (the roof-panel slot's default), a warm
white paint over faint grain for the fascia, weathered cedar for the shingles, smoked_oak (the slot's
alternative) for the hip shingles and finial, and a light cast stone for the footings. Every wood
image is periodic over half the exporter's 1024 px tile (so its half-tile cross-fade changes
nothing) and is mapped per face along each part's grain direction at about 20 px/cm across the
grain, with the exporter's per-part offsets hiding the repeat.

All lengths are centimetres in the finished frame and are mapped back through the stored contract
calibration, so the default fit and the calibrated fit used for edited parameters both land
exactly on the contract box. Member sections keep their real sizes when the outline changes. A post
spacing that would put the posts outside the roof (spacing > width - 36 cm) is limited to
width - 36 cm.
"""
import math
from random import Random

AUTHORED_UV = 'authored_m'   # exporter uses this layer (divided by its 0.25 m tile) instead of its projection
R2 = math.sqrt(2.0)

# -- footings, posts, beams ---------------------------------------------------------------
PIER = 26.0          # footing plan size
PIER_H = 12.0        # footing height above the floor
POST = 14.0          # square post
BEAM_W = 12.0        # ring beam width (1 cm in from both post faces)
BEAM_D = 12.0        # ring beam depth
CLEAR = 223.0        # beam underside at the default 280 cm height ...
CLEAR_K = .4         # ... and how much of a height change goes into headroom
BRACE_T = 7.0        # knee brace depth (perpendicular to its axis)
BRACE_W = 8.0        # knee brace width (across the beam)
BRACE_FOOT = 210.0   # braces meet the posts here when the beam is high enough
EMBED = .3           # tenon depth of braces into posts and beams
# -- roof frame ---------------------------------------------------------------------------
D_COM = 9.0          # common / jack rafter depth (vertical)
W_COM = 5.0          # common / jack rafter width
D_HIP = 11.0         # hip rafter depth (vertical)
HIP_HALF = 3.0       # hip rafter half width
KP_HALF = 8.0        # king post half width (room for four hips and four commons)
KP_DROP = 22.0       # king post shaft below the roof boarding
KP_POINT = 5.0       # pyramidal drop at its foot
OVH_MIN = 18.0       # least distance from post centre to roof edge
TAN_MIN, TAN_MAX = .12, .5
# -- eave -----------------------------------------------------------------------------------
DRIP = 1.5           # shingles project this far past the fascia face
FASCIA_T = 2.5       # fascia board thickness
FASCIA_BELOW = .5    # fascia runs this far below the (deeper) hip rafter tails
# -- field shingles (heights are vertical, above the boarding top) ----------------------------
SH_EXP = 12.5        # exposure along the slope; each shingle is two exposures long
SH_TAU = .9          # shingle thickness
SH_EPS = .04         # clearance between a course and the one it lies on
SH_TOP = .04         # clearance under the thin upper end of a course
SH_BASE = .03        # clearance under the starter course
SH_KEY = .45         # keyway between shingles
SH_W = (10.0, 21.0)  # shingle width range
SH_STAGGER = 3.2     # least side lap between keyways of neighbouring courses
HIP_GAP = .3         # field shingles stop this far (plan, along the eave) from the hip line
# -- Boston hip (along-hip lengths in plan units of the hip's distance from the centre) --------
HP_EXP = 7.5         # hip shingle exposure (about 10.7 cm along the hip)
HP_TAU = 1.0         # hip shingle thickness
HP_HALF = 7.0        # half width across the hip (plan, perpendicular to the hip line)
HP_LIFT = .05        # clearance above the highest field butts
HP_FOOT = .25        # hip starts this far inside the eave corner
# -- finial -----------------------------------------------------------------------------------
FIN_ABOVE = 11.0     # finial top above the boarding top at the apex
CORE = 6.0           # finial post half width
COLLAR = 13.0        # collar half width (covers the shingle and hip ends at the apex)
COLLAR_T = 2.0
TOP_HALF = 1.0

EASE = {'pier': (1.2, 1), 'post': (.6, 2), 'beam': (.5, 2), 'brace': (.4, 2), 'rafter': (.3, 2),
        'kingpost': (.4, 2), 'fascia': (.3, 2), 'boarding': (.2, 1), 'shingle': (.1, 1),
        'hip': (.12, 1), 'finial': (.25, 2)}

# Texture mapping: authored UV = metres along / across the grain times these factors. The exporter
# divides by its 0.25 m tile, so one 1024 px image spans 0.25 / factor metres; each image repeats
# over its half (512 px).
UV_SCALE = {'ash': (.25, .5), 'paint': (.25, .5), 'cedar': (.25 / .6, .25 / .36), 'oak': (.25 / .6, .25 / .36),
            'stone': (.5, .5)}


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


def _min_width(poly):
    """Least extent of a convex polygon over its edge directions (rejects needle slivers)."""
    best = float('inf')
    for p, q in zip(poly, poly[1:] + poly[:1]):
        ex, ey = q[0] - p[0], q[1] - p[1]
        ln = math.hypot(ex, ey)
        if ln < 1e-9:
            continue
        nx, ny = -ey / ln, ex / ln
        d = [nx * (o[0] - p[0]) + ny * (o[1] - p[1]) for o in poly]
        best = min(best, max(d) - min(d))
    return best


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
        self.z_s0 = h - FIN_ABOVE          # boarding top at the apex
        target = CLEAR + CLEAR_K * (h - 280.0) + BEAM_D   # wanted beam top
        tan = .2
        for _ in range(12):
            cos = 1 / math.sqrt(1 + tan * tan)
            z_su0 = self.z_s0 - thickness / cos
            tan = min(max((z_su0 - D_COM - target) / self.R_BI, TAN_MIN), TAN_MAX)
        cos = 1 / math.sqrt(1 + tan * tan)
        self.tan, self.cos = tan, cos
        self.tv = thickness / cos         # vertical boarding thickness
        self.z_su0 = self.z_s0 - self.tv
        self.z_bt = self.z_su0 - D_COM - self.R_BI * tan
        self.z_bu = self.z_bt - BEAM_D
        # Shingle stacking (vertical heights above the boarding top).
        self.a = (SH_TAU + SH_EPS) / SH_EXP           # tilt of a course against the roof plane
        self.b = 2 * (SH_TAU + SH_EPS) + SH_TOP      # underside of a course at its butt
        self.Hf = self.b + SH_TAU                     # highest field shingle (top of a butt)
        self.ah = (HP_TAU + SH_EPS) / HP_EXP
        self.bh = 2 * (HP_TAU + SH_EPS) + SH_TOP
        self.Hh = self.bh + HP_TAU
        self.A_MIN = CORE + .25                       # hip shingles stop here (hip distance)
        self.R_MIN = CORE + .15                       # field shingles stop here
        # Collar underside clears the highest hip shingle under it.
        self.z_c = self.st(self.A_MIN) + self.Hf + HP_LIFT + self.Hh + .12
        # Shallow knee braces: foot at BRACE_FOOT where the beam allows it.
        self.drop = min(max(self.z_bu - BRACE_FOOT, 9.0), 16.0)
        self.run = min(max(2.9 * self.drop, 30.0), 44.0, .2 * S)

    def su(self, r):
        """Underside of the boarding."""
        return self.z_su0 - r * self.tan

    def st(self, r):
        """Top of the boarding."""
        return self.z_su0 + self.tv - r * self.tan

    def fascia_bottom(self):
        return self.su(self.R_FI) - D_HIP - FASCIA_BELOW

    def clearances(self):
        return {'beam_underside_cm': round(self.z_bu, 2), 'brace_foot_cm': round(self.z_bu - self.drop, 2),
                'fascia_bottom_cm': round(self.fascia_bottom(), 2), 'roof_pitch_deg': round(math.degrees(math.atan(self.tan)), 2)}


FACES = [((0.0, -1.0), (1.0, 0.0)), ((1.0, 0.0), (0.0, 1.0)), ((0.0, 1.0), (-1.0, 0.0)), ((-1.0, 0.0), (0.0, -1.0))]


def _plan(face, r, s, z):
    (nx, ny), (tx, ty) = FACES[face]
    return (r * nx + s * tx, r * ny + s * ty, z)


def _course_widths(rng, lo, hi, prev):
    """Shingle start positions along a course from lo to beyond hi; keyways stay SH_STAGGER clear of
    the keyways `prev` of the course below."""
    edges = []
    s = lo - rng.uniform(0, SH_W[1])
    while s < hi:
        for _ in range(8):
            wdt = rng.uniform(*SH_W)
            key = s + wdt
            if all(abs(key - k) >= SH_STAGGER for k in prev):
                break
        edges.append((s, s + wdt - SH_KEY))
        s += wdt
    return edges


def _field(R, face, rng):
    """Starter course and lapped courses of one roof face: list of (bottom poly, top poly)."""
    pieces = []
    E, c = SH_EXP, R.cos

    def x_of(r):
        return (R.R_EAVE - r) / c

    def solid(s0, s1, r_lo, r_hi, under, over):
        poly = [(s0, r_lo), (s1, r_lo), (s1, r_hi), (s0, r_hi)]
        poly = _clip(poly, 1, -1, -HIP_GAP)            # s <= r - gap
        if len(poly) >= 3:
            poly = _clip(poly, -1, -1, -HIP_GAP)       # -s <= r - gap
        if len(poly) >= 3:
            poly = _clip(poly, 0, -1, -R.R_MIN)        # r >= R_MIN
        if len(poly) >= 3:
            poly = _tidy(poly)
        if len(poly) < 3 or _area(poly) < 4.0 or _min_width(poly) < 1.2:
            return
        bot = [_plan(face, r, ss, R.st(r) + under(x_of(r))) for ss, r in poly]
        top = [_plan(face, r, ss, R.st(r) + over(x_of(r))) for ss, r in poly]
        pieces.append((bot, top))

    # Starter course: on the boarding, under the lower half of course 0.
    r_lo = R.R_EAVE - E * c
    keys = []
    for s0, s1 in _course_widths(rng, -R.R_EAVE, R.R_EAVE, []):
        solid(s0, s1, r_lo, R.R_EAVE, lambda x: SH_BASE, lambda x: R.b - R.a * x - SH_EPS)
        keys.append(s1 + SH_KEY / 2)
    k = 0
    while True:
        xk = k * E
        r_out = R.R_EAVE - xk * c
        if r_out <= R.R_MIN + 1.0:
            break
        r_in = R.R_EAVE - (xk + 2 * E) * c
        edges = _course_widths(rng, -r_out, r_out, keys)
        keys = []
        for s0, s1 in edges:
            under = (lambda xk: lambda x: R.b - R.a * (x - xk))(xk)
            over = (lambda xk: lambda x: R.b - R.a * (x - xk) + SH_TAU)(xk)
            solid(s0, s1, r_in, r_out, under, over)
            keys.append(s1 + SH_KEY / 2)
        k += 1
    return pieces


def _hip_piece(R, sx, sy, a_lo_of, a_hi_of, under, over):
    """One bent hip shingle between stations a_lo_of(l) (upper end) and a_hi_of(l) (butt), l the plan
    offset across the hip; under/over give heights above the field top as functions of a."""
    def P(a, l, up):
        r = a + abs(l) / R2
        base = R.st(r) + R.Hf + HP_LIFT
        return (sx * (a + l / R2), sy * (a - l / R2), base + (over(a) if up else under(a)))
    rows = []
    for a_of in (a_hi_of, a_lo_of):
        rows.append([P(a_of(l), l, up) for l, up in ((-HP_HALF, 0), (0.0, 0), (HP_HALF, 0), (HP_HALF, 1), (0.0, 1), (-HP_HALF, 1))])
    vs = rows[0] + rows[1]
    fs = [(5, 4, 1, 0), (4, 3, 2, 1), (6, 7, 10, 11), (7, 8, 9, 10)]
    fs += [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)]
    return vs, fs


def _boston_hip(R, sx, sy):
    pieces = []
    E = HP_EXP
    foot = R.R_EAVE - HP_FOOT
    feet = lambda l: foot - abs(l) / R2       # butt cut flush with both eave lines
    # Starter piece under the lower half of the first hip shingle.
    y = lambda a: foot - a
    pieces.append(_hip_piece(R, sx, sy, lambda l: foot - E, feet, lambda a: 0.0,
                             lambda a: R.bh - R.ah * y(a) - SH_EPS))
    j = 0
    while True:
        a_b = foot - j * E
        if a_b <= R.A_MIN + 1.5:
            break
        a_t = max(a_b - 2 * E, R.A_MIN)
        butt = feet if j == 0 else (lambda a_b: lambda l: a_b)(a_b)
        under = (lambda yj: lambda a: SH_EPS + R.bh - R.ah * (y(a) - yj))(j * E)
        over = (lambda yj: lambda a: SH_EPS + R.bh - R.ah * (y(a) - yj) + HP_TAU)(j * E)
        pieces.append(_hip_piece(R, sx, sy, (lambda a_t: lambda l: a_t)(a_t), butt, under, over))
        j += 1
    return pieces


def _merge(pieces):
    vs, fs = [], []
    for pv, pf in pieces:
        base = len(vs)
        vs += pv
        fs += [tuple(base + i for i in f) for f in pf]
    return vs, fs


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
        (tx, ty) = FACES[face][1]
        add('ring beam', _box(lo, hi), 'ash', 'beam', (tx, ty, 0))
    # Shallow knee braces in the vertical plane of each beam, from the post face to the beam underside.
    run, drop = R.run, R.drop
    m = drop / run
    tz = BRACE_T * math.hypot(run, drop) / run            # vertical depth of the brace band
    for face in range(4):
        for end in (-1, 1):
            u0 = end * inner

            def P(u, z, lat):
                return _plan(face, S / 2 + lat, u0 - end * u, z)
            z0 = R.z_bu - drop
            low = lambda u: z0 + m * u
            u_top = (R.z_bu + EMBED - z0 - tz) / m
            outline = [(-EMBED, low(-EMBED)), (run + EMBED / m, R.z_bu + EMBED), (u_top, R.z_bu + EMBED),
                       (-EMBED, low(-EMBED) + tz)]
            cap_a = [P(u, z, -BRACE_W / 2) for u, z in outline]
            cap_b = [P(u, z, BRACE_W / 2) for u, z in outline]
            (tx, ty) = FACES[face][1]
            g = (-end * tx * run, -end * ty * run, drop)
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
    z_fb = R.fascia_bottom()
    ring = lambda r: [(-r, -r), (r, -r), (r, r), (-r, r)]
    vs = ([(x, y, z_fb) for x, y in ring(R.R_FO)] + [(x, y, z_fb) for x, y in ring(R.R_FI)]
          + [(x, y, R.su(R.R_FO)) for x, y in ring(R.R_FO)] + [(x, y, R.su(R.R_FI)) for x, y in ring(R.R_FI)])
    fs = []
    for i in range(4):
        j = (i + 1) % 4
        fs += [(i, j, 8 + j, 8 + i), (4 + j, 4 + i, 12 + i, 12 + j), (4 + i, 4 + j, j, i), (8 + i, 8 + j, 12 + j, 12 + i)]
    add('fascia', (vs, fs), 'paint', 'fascia', None)
    # Roof boarding: a pyramid shell of panel_thickness_cm, flush with the fascia face.
    rf = R.R_FO
    vs = [(0, 0, R.su(0))] + [(x, y, R.su(rf)) for x, y in ring(rf)] + [(0, 0, R.st(0))] + [(x, y, R.st(rf)) for x, y in ring(rf)]
    fs = [(0, 1 + (i + 1) % 4, 1 + i) for i in range(4)] + [(5, 6 + i, 6 + (i + 1) % 4) for i in range(4)]
    fs += [(1 + i, 1 + (i + 1) % 4, 6 + (i + 1) % 4, 6 + i) for i in range(4)]
    add('roof boarding', (vs, fs), 'ash', 'boarding', None)
    # Lapped shingle field, one object per roof face.
    for face in range(4):
        (nx, ny) = FACES[face][0]
        pieces = [_prism(bot, top) for bot, top in _field(R, face, Random(382 * 11 + face))]
        add('shingles', _merge(pieces), 'cedar', 'shingle', (nx, ny, -R.tan))
    # Boston hips.
    for sx, sy in corners:
        add('hip shingles', _merge(_boston_hip(R, sx, sy)), 'oak', 'hip', (sx / R2, sy / R2, -R.tan / R2))
    # Finial: square post seated on the boarding at the apex, overhanging collar, pyramid cap.
    g = .03
    rows = [[(x, y, R.st(CORE) + g) for x, y in ring(CORE)], [(x, y, R.z_c) for x, y in ring(CORE)],
            [(x, y, R.z_c) for x, y in ring(COLLAR)], [(x, y, R.z_c + COLLAR_T) for x, y in ring(COLLAR)],
            [(x, y, h) for x, y in ring(TOP_HALF)]]
    vs = [p for row in rows for p in row] + [(0, 0, R.st(0) + g)]
    c0 = len(vs) - 1
    fs = [(c0, (i + 1) % 4, i) for i in range(4)] + [(16, 17, 18, 19)]
    for j in range(4):
        fs += [(4 * j + i, 4 * j + (i + 1) % 4, 4 * (j + 1) + (i + 1) % 4, 4 * (j + 1) + i) for i in range(4)]
    add('finial', (vs, fs), 'oak', 'finial', (0, 0, 1))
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
HALF = 512           # one period of every image; the 1024 px image holds 2 x 2 periods


def _srgb_lin(hexcode):
    out = []
    for i in (0, 2, 4):
        c = int(hexcode[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return out


def _noise(rng, cu, cv, n=HALF):
    """Periodic smooth noise (n x n, unit std); cu / cv are correlation lengths in pixels along the
    columns (u, along the grain) and rows (v, across)."""
    import numpy as np
    k = np.fft.fftfreq(n)
    filt = np.exp(-.5 * ((2 * math.pi * k[None, :] * cu) ** 2 + (2 * math.pi * k[:, None] * cv) ** 2))
    f = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * filt).real
    return (f - f.mean()) / (f.std() + 1e-9)


def _dashes(rng, prob, length, n=HALF):
    """Sharp-ended streaks `length` px long along u, one px wide, periodic."""
    import numpy as np
    hit = (rng.random((n, n)) < prob).astype(np.float64) * rng.uniform(.55, 1.0, (n, n))
    run = np.cumsum(np.concatenate([hit[:, -length:], hit], axis=1), axis=1)
    return np.minimum(run[:, length:] - run[:, :-length], 1.0)


def _smooth(x, a, b):
    import numpy as np
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _wood(seed, rings, late_c, pore_c, pore_prob, pore_len, streak_c, tone_c, wander, late=(.55, .92), n=HALF):
    """Straight-grained timber, periodic over n x n: shade multipliers (mean 1) and relief (0..1,
    1 = high). Grain along u (columns); `rings` growth rings across one period."""
    import numpy as np
    rng = np.random.default_rng(seed)
    tau = 2 * math.pi
    v = (np.arange(n) / n)[:, None]
    u = (np.arange(n) / n)[None, :]
    ph = rng.uniform(0, tau, 8)
    # Uneven ring spacing (integer harmonics keep the period) and a slow wander along the board.
    phase = (rings * v + .5 * np.sin(tau * v + ph[0]) + .25 * np.sin(tau * 3 * v + ph[1])
             + .12 * np.sin(tau * 7 * v + ph[2]) + wander * _noise(rng, .7 * n, .04 * n)
             + .15 * wander * np.sin(tau * u + ph[3]))
    f = phase - np.floor(phase)
    idx = np.floor(phase).astype(np.int64) % rings
    strength = rng.uniform(.55, 1.25, rings)[idx]
    late = _smooth(f, *late) ** 1.5 * strength          # latewood darkens, then the ring ends sharply
    early = _smooth(.32 - f, 0, .22)                    # early part of each ring
    pores = _dashes(rng, pore_prob, pore_len) * (.35 + .65 * early)
    pores = np.maximum(pores, .7 * _dashes(rng, pore_prob * .3, pore_len * 2))
    streak = _noise(rng, 40, 1.2)                         # faint fibre streaks
    tone = _noise(rng, .5 * n, .12 * n)                   # broad lengthwise tone
    shade = 1 - late_c * late - pore_c * pores + streak_c * streak + tone_c * tone
    shade = shade / shade.mean()
    relief = 1 - .55 * late / max(late.max(), 1e-6) - .45 * pores
    return np.clip(shade, .45, 1.3), relief


def _stone(seed, n=HALF):
    import numpy as np
    rng = np.random.default_rng(seed)
    cloud = _noise(rng, 50, 50)
    grit = _noise(rng, 1.2, 1.2)
    pits = np.clip(_noise(rng, 1.6, 1.6) - 2.2, 0, None)
    shade = 1 + .05 * cloud + .035 * grit - .25 * pits
    shade = shade / shade.mean()
    return np.clip(shade, .6, 1.2), np.clip(.55 + .15 * grit - pits, 0, 1)


def _material(name, hexcode, roughness, maps, depth_m, period_m, warm=0.0):
    """Principled material: 1024 px base colour image (2 x 2 periods of `maps`) and, when depth_m,
    a tangent-space normal image from the relief (depth_m metres deep over a period of
    period_m = (along, across) metres)."""
    import bpy
    import numpy as np
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    p = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED')
    shade, relief = maps
    s = 2 * shade.shape[0]
    # A byte image stores sRGB-encoded values, so the palette colour goes in as sRGB code values.
    tint = np.array([int(hexcode[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    rgb = tint[None, None, :] * shade[:, :, None]
    if warm:
        # Darker cells (latewood, pores) are a little warmer, as in oiled timber.
        rgb = rgb * (1 + warm * (1 - shade)[:, :, None] * np.array([.25, 0, -.45])[None, None, :])
    tex = np.ones((s, s, 4), np.float32)
    tex[:, :, :3] = np.tile(np.clip(rgb, 0, 1), (2, 2, 1))
    img = bpy.data.images.new('Texture_' + mat.name, width=s, height=s, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = img
    nt.links.new(node.outputs['Color'], p.inputs['Base Color'])
    if depth_m:
        h = relief * depth_m
        du, dv = period_m[0] / shade.shape[1], period_m[1] / shade.shape[0]
        su = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) / (2 * du)
        sv = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) / (2 * dv)
        nrm = np.stack([-su, -sv, np.ones_like(su)], axis=2)
        nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
        tex[:, :, :3] = np.tile(nrm * .5 + .5, (2, 2, 1))
        nimg = bpy.data.images.new('Relief_' + mat.name, width=s, height=s, alpha=False, is_data=True)
        nimg.colorspace_settings.name = 'Non-Color'
        nimg.pixels.foreach_set(tex.ravel())
        nimg.pack()
        nnode = nt.nodes.new('ShaderNodeTexImage')
        nnode.image = nimg
        nmap = nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(nnode.outputs['Color'], nmap.inputs['Color'])
        nt.links.new(nmap.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Metallic'].default_value = 0
    p.inputs['Roughness'].default_value = roughness
    mat.diffuse_color = (*_srgb_lin(hexcode), 1)
    return mat.name


def _period(key):
    ku, kv = UV_SCALE[key]
    return (.25 / ku / 2, .25 / kv / 2)


def finishes(b):
    from .geometry import PALETTE
    layout_mat = b.layout.get('material', {}) if isinstance(b.layout, dict) else {}
    ash_key = str(layout_mat.get('proposed_default') or 'oiled_ash')
    oak_key = str(layout_mat.get('alternative') or 'smoked_oak')
    return {
        # Frame: light oiled ash, ring-porous (pores in the earlywood), straight grain.
        'ash': _material(ash_key, PALETTE.get(ash_key, 'd3bc95'), .56,
                         _wood(3821, 34, .15, .12, .004, 14, .012, .035, .3), 70e-6, _period('ash'), warm=1.0),
        # Fascia: warm white satin paint, grain only faintly telegraphing through.
        'paint': _material('warm_white_painted_fascia', 'e7dfd0', .48,
                           _wood(3824, 30, .025, .0, .0, 4, .006, .01, .3), 0, _period('paint')),
        # Shingles: weathered western red cedar, a mid tone between the frame and the hip/finial.
        'cedar': _material('weathered_cedar_shingle', 'b09474', .8,
                           _wood(3825, 26, .3, .08, .0015, 30, .02, .06, .3, late=(.66, .95)), 160e-6, _period('cedar'), warm=.8),
        # Hip shingles and finial: smoked oak, open-pored.
        'oak': _material(oak_key, PALETTE.get(oak_key, '816749'), .68,
                         _wood(3822, 26, .2, .16, .006, 16, .015, .05, .35, late=(.6, .93)), 110e-6, _period('oak'), warm=.6),
        'stone': _material('cast_stone_footing', 'bcb6a8', .86, _stone(3823), 60e-6, _period('stone')),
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
        ku, kv = UV_SCALE[finish]
        layer = me.uv_layers.new(name=AUTHORED_UV)
        for poly in me.polygons:
            gu, gv = frames[poly.index]
            for li in poly.loop_indices:
                p = verts[me.loops[li].vertex_index]
                layer.data[li].uv = (_dot(p, gu) / 100 * ku, _dot(p, gv) / 100 * kv)
        width, segments = EASE[ease]
        mod = ob.modifiers.new('eased_edge', 'BEVEL')
        mod.width = width / 100 / max(scale)
        mod.segments = segments
        mod.limit_method = 'ANGLE'
        mod.angle_limit = math.radians(30)
        # Shingles keep plain flat shading: hardened custom normals on their thin, acute (hip-cut)
        # corners turned against the faces.
        mod.harden_normals = ease not in ('shingle', 'hip')
