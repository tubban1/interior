"""S1 slot 61: filled duvet cover lying on the bed with the head end turned down in one soft roll:
a plump, softly slumped, wrinkled linen envelope with a sewn, buttoned closure placket at the
foot end (repair r27: rebuilt as soft goods, not a slab)."""
import math
from interior_engine.catalog.modeling import root
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

SEAM_R = .55        # r27: soft self-fabric rolled seam (cm); its outer edge is the cover's outer size
CORNER_R = 11.0     # plan radius of the sewn corners (soft, rounded)
TAPER = 26.0        # the filling runs out to the head / foot seams over this many cm
TAPER_X = 24.0      # ... and to the long side seams (wide, slumped bullnose edge)
FLAP_FRAC = .24     # turned-down head flap length as a fraction of the depth
GRID = 1.3          # grid step (cm): fine enough for real geometric wrinkles

def _smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


COMPRESS = .6       # loft kept in the roll and the turned-down flap (folding presses the filling)
ROLL_IN = 2.6       # mean inner radius of the fold (cm)
ROLL_KY = 1.15      # the fold bulges a little further out than up (soft, slightly slumped)


def _g(x, p1, p2, s):
    """Smooth irregular profile along x, about [-1, 1]."""
    return .6 * math.sin(x * 2 * math.pi / p1 + s) + .4 * math.sin(x * 2 * math.pi / p2 + 1.7 * s + .9)


def _kc(x):
    """r27: the fold presses the filling unevenly across the width (irregular flap thickness)."""
    return COMPRESS + .1 * _g(x, 118.0, 53.0, .4)


def _billow(x, y):
    """Broad filling settle (about [-1, 1], 70-130 cm across)."""
    return (.55 * math.sin(x * .029 + .4) * math.sin(y * .023 + 1.2)
            + .45 * math.sin((x * .55 + y * .83) * .021 + 2.0))


def _soft_folds(x, y):
    """A few long, soft drape folds (about [-1, 1], ~16 cm wide) fading toward the foot, plus a
    shallow washed-linen crinkle (10-14 cm)."""
    u = x + 6.0 * math.sin(y * .02 + .7)
    f = (math.sin(u * .042 + y * .028 + .6) * (.5 + .5 * math.sin(x * .011 - .4))
         + .7 * math.sin(-u * .037 + y * .031 + 2.3) * (.5 + .5 * math.sin(x * .013 + 2.2)))
    fade = .45 + .55 * _smooth((y + 40.0) / 120.0)
    c = (.5 * math.sin(u * .47 + y * .21 + .3) * math.sin(-u * .19 + y * .53 + 1.1)
         + .5 * math.sin(u * .33 - y * .41 + 2.6) * (.5 + .5 * math.sin(x * .05 + y * .04)))
    return f * fade, c


# r27: directional crease wrinkles (narrow crests, wide valleys, wandering, in patches): the
# cloth-like relief the reviewer missed. (direction x, direction y, wavelength cm, phase, amp)
_CREASE_FAMILIES = ((.81, .59, 19.0, .3, 1.0), (-.52, .85, 23.0, 1.9, .9),
                    (.97, -.24, 16.0, 3.1, .7), (.17, .98, 27.0, 4.4, .8))


def _creases(x, y, seed=0.0):
    tot = 0.0
    for k, (dx, dy, lam, ph, amp) in enumerate(_CREASE_FAMILIES):
        ph += seed * (k + 1.3)
        along = x * -dy + y * dx
        t = x * dx + y * dy + 7.0 * math.sin(along * .029 + ph) + 2.5 * math.sin(along * .083 + 2 * ph)
        s = abs(math.sin(math.pi * t / lam))
        crest = (1 - s) ** 1.6 - .28
        # creases are finite: they fade in and out along their length and live in patches
        env = _smooth((math.sin(along * .047 + 1.3 * ph) + .15) / .7)
        patch = _smooth((math.sin(x * .021 + ph * 2.1) * math.sin(y * .019 - ph) + .1) / .6)
        tot += amp * crest * env * patch
    return tot


def _fold_ripple(x):
    """Compression creases along the turned-down fold (cm, about +-1.4): the filling bunches
    where it is folded, so the roll is not a rigid cylinder."""
    w = x + 4.0 * math.sin(x * .05 + .3)
    r = (1 - abs(math.sin(math.pi * w / 21.0 + .4))) ** 1.5 - .3
    r2 = .45 * math.sin(x * 2 * math.pi / 37.0 + 1.9)
    return 1.4 * (r + r2) * (.4 + .6 * (.5 + .5 * math.sin(x * .019 + .8)))


def _rise(e, E):
    """Filled-thickness factor e cm in from the sewn seam: 0 at the seam, a rounded slumped
    bullnose (no vertical side wall), 1 from E cm in."""
    u = max(0.0, min(1.0, e / E))
    return (1 - (1 - u) ** 2) ** .8


def _edge_wrinkle(s, e, seed):
    """Soft pull wrinkles running in from a sewn edge: s along the edge, e in from the seam (cm)."""
    w = s + 5.0 * math.sin(s * .043 + seed)
    r = (.6 * math.sin(w * 2 * math.pi / 13.0 + seed * 1.7)
         + .4 * math.sin(w * 2 * math.pi / 7.9 + seed * 3.1 + .5 * math.sin(s * .02)))
    env = (e / 6.0 if e < 6.0 else 1.0) * math.exp(-max(0.0, e - 6.0) / 12.0)
    return r * env * (.3 + .7 * (.5 + .5 * math.sin(s * .021 + seed * 2.3)))


def _softmin(p, q):
    """Soft minimum of two run-out factors in [0, 1] (exact when either is 0 or 1)."""
    s = p + q - p * q
    return p * q / s if s > 1e-9 else 0.0


class _Fold:
    """Unfolded duvet coordinates -> the cover lying on the bed with its head end turned down.
    Unfolded y runs from the foot seam (-b) to the flap seam (y_end); local z is the height above
    the bed of the flat-lying envelope. y <= yr lies flat; the next stretch wraps round a soft,
    irregular roll (radius varies across the width); the rest lies back over the cover."""

    def __init__(self, w, d, h):
        self.a, self.b, self.h = w / 2 - SEAM_R, d / 2 - SEAM_R, h
        self.R0 = COMPRESS * h + ROLL_IN
        rmax = max(self.Rx(x) for x in range(-110, 111))
        self.yr = d / 2 - ROLL_KY * (rmax + 1.6)
        self.yf = self.yr + math.pi * self.R0          # flap starts here (unfolded)
        self.y_end = self.yf + FLAP_FRAC * d - SEAM_R
        self.bu = (self.y_end + self.b) / 2
        self.yc = (self.y_end - self.b) / 2

    def Rx(self, x):
        """Roll radius across the width: tracks the local pressed loft, plus irregularity."""
        return _kc(x) * self.h + ROLL_IN + .9 * _g(x, 97.0, 41.0, 2.2)

    def surf(self, x, yy):
        """(seam z, bottom z, top z) of the flat-lying envelope at unfolded (x, yy)."""
        a, bu, h = self.a, self.bu, self.h
        y = yy - self.yc
        ex, ey = a - abs(x), bu - abs(y)
        F = _softmin(_rise(ex, TAPER_X), _rise(ey, TAPER))
        # empty corner "ears": the filling never reaches the sewn corners
        F *= .5 + .5 * _smooth(max(ex, ey) / 32.0)
        # the sewn seam wanders a little in height (slumped, not a ruled line)
        zs = h * (.17 + .04 * math.sin(x * .061 + y * .047 + 1.0) + .02 * math.sin(x * .17 - y * .13))
        zb = zs * (1 - _softmin(_rise(ex, 11.0), _rise(ey, 11.0)))   # underside rolls up to the seam
        bl = _billow(x, y)
        W = _edge_wrinkle(y, ex, 1.0 if x > 0 else 2.0) + _edge_wrinkle(x, ey, 3.0 if y > 0 else 4.0)
        r2 = .5 * (x / a) ** 2 + .5 * (y / bu) ** 2
        kc = _kc(x)
        k = 1 - (1 - kc) * _smooth((yy - self.yr + 26.0) / 24.0)
        wt = 1 - _smooth((yy - self.yr + 22.0) / 18.0)               # top relief: open part only
        wt *= .45 + .55 * _smooth((yy + self.b - 14.0) / 12.0)       # calmer under the foot placket
        sf, cr = _soft_folds(x, y)
        rel = (2.3 * bl + 1.0 * sf + .4 * cr + 1.2 * W + 1.6 * _creases(x, y)) * wt
        # near the fold the filling bunches: wrinkles run toward the fold (compression)
        wc = _smooth((yy - self.yr + 40.0) / 22.0) * (1 - _smooth((yy - self.yr + 4.0) / 6.0))
        rel += wc * .9 * _fold_ripple(x + 9.0)
        puff = .98 + .16 * (1 - _smooth((yy - self.yr + 30.0) / 24.0))  # plump open body
        t = h * k * F * (puff - .26 * r2) + rel * min(1.0, 1.6 * F)     # domed, softly filled
        zt = zb + max(.3, t)
        wb = _smooth((yy - self.yf) / 14.0)                            # bottom relief: flap only
        if wb > 0:
            sf2, cr2 = _soft_folds(x + 63.0, y - 41.0)
            relb = (.6 + .9 * _billow(x + 63.0, y - 41.0) + .6 * sf2 + .3 * cr2 + .5 * W
                    + .9 * _creases(x + 31.0, y - 17.0, 1.7)) * wb * min(1.0, 1.6 * F)
            zb = min(zb - relb, zt - .3)
        return zs, zb, zt

    def lower_top(self, x, Y):
        return self.surf(x, Y)[2]

    def flap_y(self, px, u):
        """r27: the turned-down hem is not ruled: flap length varies and runs slightly skewed."""
        return self.yr - u * (1 + .07 * _g(px, 83.0, 37.0, 1.1) + .05 * px / self.a)

    def map(self, px, py, z, zt):
        """Fold a point (plan px, py; local z; local top zt of that grid vertex) into place."""
        yr = self.yr
        if py <= yr:
            return (px, py, z)
        R = self.Rx(px)
        if py < self.yf:
            th = math.pi * (py - yr) / (self.yf - yr)
            s = math.sin(th)
            rho = R - z + _fold_ripple(px) * s * s
            return (px, yr + ROLL_KY * rho * s, R - rho * math.cos(th))
        u = py - self.yf
        Y = self.flap_y(px, u)
        rest = self.lower_top(px, Y) + .6                              # resting on the cover below
        s = _smooth(u / 34.0)
        zin = max((1 - s) * (2 * R - zt) + s * rest, rest)            # flap underside here
        return (px, Y, zin + zt - z)


def _plan(x, y, a, b):
    """Square grid -> rounded sewn corners (radius CORNER_R), then a soft, slumped outline: the
    edges wander inward by up to ~1.3 cm (fabric, not a cut board)."""
    cx, cy = a - CORNER_R, b - CORNER_R
    dx, dy = abs(x) - cx, abs(y) - cy
    if dx > 0 and dy > 0:
        k = max(dx, dy) / math.hypot(dx, dy)
        x, y = math.copysign(cx + dx * k, x), math.copysign(cy + dy * k, y)
    ex, ey = a - abs(x), b - abs(y)
    ox = (.65 + .45 * math.sin(y * .083 + (1.0 if x > 0 else 2.6)) + .2 * math.sin(y * .21)) * (1 - _smooth(ex / 14.0))
    oy = (.65 + .45 * math.sin(x * .077 + (.4 if y > 0 else 3.3)) + .2 * math.sin(x * .19)) * (1 - _smooth(ey / 14.0))
    return x - math.copysign(ox, x), y - math.copysign(oy, y)


def _axis(lo, hi, step=GRID, ramp=4.0, ne=6):
    """lo..hi about `step` apart, refined over the last `ramp` cm toward both seams."""
    n = max(1, int(round((hi - lo - 2 * ramp) / step)))
    mid = [lo + ramp + (hi - lo - 2 * ramp) * k / n for k in range(n + 1)]
    head = [lo + ramp * (k / ne) ** 1.5 for k in range(ne)]
    tail = [hi - ramp * (k / ne) ** 1.5 for k in range(ne - 1, -1, -1)]
    return head + mid + tail


def _tri_area(p, q, r):
    a = [q[k] - p[k] for k in range(3)]; b = [r[k] - p[k] for k in range(3)]
    c = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    return math.sqrt(c[0] * c[0] + c[1] * c[1] + c[2] * c[2])


def _split(V, q):
    """Quad -> two triangles along the diagonal that avoids slivers (the rounded corners squash
    the grid cells near the corner diagonal; a sliver there flips its shading normal)."""
    p = [V[i] for i in q]
    d0 = min(_tri_area(p[0], p[1], p[2]), _tri_area(p[0], p[2], p[3]))
    d1 = min(_tri_area(p[0], p[1], p[3]), _tri_area(p[1], p[2], p[3]))
    if d0 >= d1:
        return [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    return [(q[0], q[1], q[3]), (q[1], q[2], q[3])]


def _slab(V, F, P):
    """Closed thin slab over a grid P[j][i] = (x, y, ztop, zbot); x grows with i, y with j."""
    ny, nx = len(P) - 1, len(P[0]) - 1
    w = nx + 1
    T = len(V); V.extend((p[0], p[1], p[2]) for row in P for p in row)
    B = len(V); V.extend((p[0], p[1], p[3]) for row in P for p in row)
    for j in range(ny):
        for i in range(nx):
            q = j * w + i
            F.append((T + q, T + q + 1, T + q + w + 1, T + q + w))
            F.append((B + q, B + q + w, B + q + w + 1, B + q + 1))
    ring = ([j * w for j in range(ny, -1, -1)] + [i for i in range(1, nx + 1)]
            + [j * w + nx for j in range(1, ny + 1)] + [ny * w + i for i in range(nx - 1, 0, -1)])
    for k in range(len(ring)):
        p, q = ring[k], ring[(k + 1) % len(ring)]
        F.append((T + q, T + p, B + p, B + q))


def _tube_loop(V, F, pts, outs, rad, sides=8):
    """Closed round cord along a loop of 3D points; outs[i] points away from the cloth."""
    n = len(pts); base = len(V)
    for i in range(n):
        p, pa, pb = pts[i], pts[i - 1], pts[(i + 1) % n]
        T = [pb[k] - pa[k] for k in range(3)]
        tl = math.sqrt(sum(c * c for c in T)) or 1.0
        T = [c / tl for c in T]
        o = outs[i]
        dp = sum(o[k] * T[k] for k in range(3))
        o = [o[k] - dp * T[k] for k in range(3)]
        ol = math.sqrt(sum(c * c for c in o)) or 1.0
        o = [c / ol for c in o]
        up = (o[1] * T[2] - o[2] * T[1], o[2] * T[0] - o[0] * T[2], o[0] * T[1] - o[1] * T[0])
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            c, s = rad * math.cos(ang), rad * math.sin(ang)
            V.append(tuple(p[m] + o[m] * c + up[m] * s for m in range(3)))
    for i in range(n):
        A = base + i * sides; B = base + ((i + 1) % n) * sides
        for k in range(sides):
            k2 = (k + 1) % sides
            F.append((A + k, B + k, B + k2, A + k2))


def _lathe_at(V, F, c, u1, u2, nrm, prof, seg=20):
    """Closed solid of revolution (profile [(r, z)] from the top axis point outward and down to
    the bottom axis point) in the local frame (u1, u2, nrm) at c."""
    def P(r, z, ang):
        cr, sr = r * math.cos(ang), r * math.sin(ang)
        return tuple(c[k] + u1[k] * cr + u2[k] * sr + nrm[k] * z for k in range(3))
    top = len(V); V.append(P(0, prof[0][1], 0))
    rings = []
    for r, z in prof[1:-1]:
        rings.append(len(V))
        V.extend(P(r, z, 2 * math.pi * k / seg) for k in range(seg))
    bot = len(V); V.append(P(0, prof[-1][1], 0))
    for k in range(seg):
        k2 = (k + 1) % seg
        F.append((top, rings[0] + k, rings[0] + k2))
        for a_, b_ in zip(rings, rings[1:]):
            F.append((a_ + k, b_ + k, b_ + k2, a_ + k2))
        F.append((bot, rings[-1] + k2, rings[-1] + k))


def _parts(w, d, h):
    """Pure geometry (cm): {part: (V, F, uv or None)}; uv = unfolded flat-fabric coords (cm)."""
    fd = _Fold(w, d, h)
    a, b, bu, yc = fd.a, fd.b, fd.bu, fd.yc
    xs, ys = _axis(-a, a), _axis(-b, fd.y_end)
    nu, nv = len(xs), len(ys)
    parts = {}

    def plan(x, y):
        px, py = _plan(x, y - yc, a, bu)
        return px, py + yc

    # ---- filled envelope: top and bottom fabric sewn together on the rim, head end turned down
    V, UV, F, top, bot = [], [], [], {}, {}
    S, MID = {}, {}
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            zs, zb, zt = fd.surf(x, y)
            S[i, j] = zt
            px, py = plan(x, y)
            if i in (0, nu - 1) or j in (0, nv - 1):
                q = fd.map(px, py, zs, zs)
                top[i, j] = bot[i, j] = len(V); V.append(q); UV.append((x, y)); MID[i, j] = q
                continue
            qt, qb = fd.map(px, py, zt, zt), fd.map(px, py, zb, zt)
            top[i, j] = len(V); V.append(qt); UV.append((x, y))
            bot[i, j] = len(V); V.append(qb); UV.append((x, y))
            MID[i, j] = tuple((qt[k] + qb[k]) / 2 for k in range(3))
    for j in range(nv - 1):
        for i in range(nu - 1):
            qt = (top[i, j], top[i + 1, j], top[i + 1, j + 1], top[i, j + 1])
            qb = (bot[i, j], bot[i, j + 1], bot[i + 1, j + 1], bot[i + 1, j])
            if i in (0, nu - 2) and j in (0, nv - 2):
                # corner cells: three rim vertices shared by both faces -> split through the
                # interior vertex, never along the rim-to-rim diagonal
                for q in (qt, qb):
                    if (i == 0) == (j == 0):
                        F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
                    else:
                        F += [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
                continue
            F += _split(V, qt) + _split(V, qb)
    parts["filled_envelope"] = (V, F, UV)

    # ---- soft rolled self-fabric seam along the rim (same cloth: no contrast outline)
    rim = ([(i, 0) for i in range(nu - 1)] + [(nu - 1, j) for j in range(nv - 1)]
           + [(i, nv - 1) for i in range(nu - 1, 0, -1)] + [(0, j) for j in range(nv - 1, 0, -1)])
    pts, outs = [], []
    for i, j in rim:
        p = V[top[i, j]]
        n = MID[min(max(i, 1), nu - 2), min(max(j, 1), nv - 2)]
        pts.append(p); outs.append(tuple(p[k] - n[k] for k in range(3)))
    PV, PF = [], []
    _tube_loop(PV, PF, pts, outs, SEAM_R)
    parts["piped_seam"] = (PV, PF, None)

    # ---- closure placket along the foot (-y) end: a sewn, hemmed fabric overlap lying on the
    # cover. r27: thin cloth (not a moulded strip) that follows the wrinkles below, is pinched
    # flat at each button and gapes / lifts in soft scallops between them.
    e0, e1 = 3.0, 12.0
    jj = [j for j, y in enumerate(ys) if -b + e0 <= y <= -b + e1]
    xe = a - 21.0                                    # stays clear of the empty corner ears
    ii = [i for i, x in enumerate(xs) if abs(x) <= xe]
    yb0, yb1 = ys[jj[0]], ys[jj[-1]]
    xb = xe - 9.0
    nb = max(3, int(round(2 * xb / 22.0)) + 1)
    bxs = [-xb + 2 * xb * k / (nb - 1) for k in range(nb)]
    sp = 2 * xb / (nb - 1)

    def scallop(x):
        """0 at each button, 1 midway between buttons (and beyond the end buttons)."""
        if abs(x) >= xb:
            return 1.0
        return .5 - .5 * math.cos(2 * math.pi * (x + xb) / sp)

    def lift(x, y):
        v = max(0.0, min(1.0, (y - yb0) / (yb1 - yb0)))
        ux = _smooth((xe - abs(x)) / 3.5)
        sl = scallop(x)
        pucker = .12 * math.sin(x * 1.3 + 4 * v) * v * (1 - sl)       # drag puckers at buttons
        return .06 + ux ** .6 * (.32 + .55 * sl * v ** 1.6 + pucker)

    P = []
    for j in jj:
        row = []
        v = (ys[j] - yb0) / (yb1 - yb0)
        for i in ii:
            x, y = xs[i], ys[j]
            px, py = plan(x, y)
            py += .7 * scallop(x) * v ** 3 * _smooth((xe - abs(x)) / 3.5)   # hem gapes outward
            row.append((px, py, S[i, j] + lift(x, y), S[i, j] - .4))
        P.append(row)
    BV, BF = [], []
    _slab(BV, BF, P)
    parts["closure_placket"] = (BV, BF, [(q[0], q[1]) for q in BV])

    def H(x, y):
        return fd.surf(x, y)[2] + lift(x, y)

    # ---- fabric-covered buttons sitting proud on the placket, near its free edge
    yk = yb0 + .6 * (yb1 - yb0)
    prof = [(r * 1.7, z * 1.6) for r, z in
            [(0, .30), (.35, .29), (.62, .33), (.80, .42), (.95, .40), (1.05, .28), (1.08, .14), (1.0, .02), (.7, -.05), (0, -.05)]]
    KV, KF = [], []
    for x in bxs:
        hx = (H(x + .5, yk) - H(x - .5, yk))
        hy = (H(x, yk + .5) - H(x, yk - .5))
        nl = math.sqrt(hx * hx + hy * hy + 1)
        nrm = (-hx / nl, -hy / nl, 1 / nl)
        ul = math.sqrt(1 + hx * hx)
        u1 = (1 / ul, 0.0, hx / ul)
        u2 = (nrm[1] * u1[2] - nrm[2] * u1[1], nrm[2] * u1[0] - nrm[0] * u1[2], nrm[0] * u1[1] - nrm[1] * u1[0])
        _lathe_at(KV, KF, (x, yk, H(x, yk) - .02), u1, u2, nrm, prof)
    parts["placket_buttons"] = (KV, KF, None)

    # ---- topstitching: along the sewn foot edge of the placket and round its free hem
    SV, SF = [], []
    for ysx in (yb1 - 1.4, yb0 + 1.2):
        x = -xe + 2.5
        while x + .8 < xe - 2.5:
            p0 = (x, ysx, H(x, ysx)); p1 = (x + .8, ysx, H(x + .8, ysx))
            base = len(SV); r = .17
            for p in (p0, p1):
                for k in range(6):
                    ang = 2 * math.pi * k / 6
                    SV.append((p[0], p[1] + r * math.cos(ang), p[2] + r * math.sin(ang)))
            SV.append((p0[0] - .13, p0[1], p0[2])); SV.append((p1[0] + .13, p1[1], p1[2]))
            c0, c1 = base + 12, base + 13
            for k in range(6):
                k2 = (k + 1) % 6
                SF.append((base + k, base + k2, base + 6 + k2, base + 6 + k))
                SF.append((c0, base + k2, base + k))
                SF.append((c1, base + 6 + k, base + 6 + k2))
            x += 1.3
    parts["placket_topstitch"] = (SV, SF, None)
    return parts


def _duvet_fabric(fabric):
    """duvet_cover-only washed slub linen "Interior/duvet_slub_linen" (pbr.py and every other
    linen user are untouched). The exporter bakes it into one seamless tile whose size comes from
    the FIRST noise (300 / 750 -> 0.4 m). r27 (review: reads as vinyl/leather at catalog
    distance): a visible ~3 mm plain weave, real slub streaks (thick yarn runs 1.5-5 cm long,
    mostly in the weft, darker and lighter), a 2-5 cm flax mottle (+-7 % value) and a stronger
    weave + slub bump. Every feature stays far below the 0.4 m tile.
    cotton / velvet are used as they are."""
    import bpy
    from interior_engine.materials.pbr import create, rgba
    if fabric != "linen":
        return create(fabric)
    name = "Interior/duvet_slub_linen"
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    ns = m.node_tree.nodes; ns.clear(); lk = m.node_tree.links
    out = ns.new("ShaderNodeOutputMaterial"); out.location = (1100, 0)
    p = ns.new("ShaderNodeBsdfPrincipled"); p.location = (850, 0)
    lk.new(p.outputs["BSDF"], out.inputs["Surface"])
    p.inputs["Roughness"].default_value = .88
    p.inputs["Sheen Weight"].default_value = .22
    p.inputs["Sheen Tint"].default_value = rgba("#EFE5D3")
    p.inputs["Sheen Roughness"].default_value = .5
    pos = ns.new("ShaderNodeNewGeometry").outputs["Position"]
    # fibre grain FIRST: the exporter sizes the bake tile from the first noise (300 / 750 -> 0.4 m)
    grain = ns.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 750.0
    grain.inputs["Detail"].default_value = 2.0
    grain.inputs["Roughness"].default_value = .5
    lk.new(pos, grain.inputs["Vector"])

    def fac_noise(stretch, shift, scale, detail, lo, hi):
        vm = ns.new("ShaderNodeVectorMath"); vm.operation = "MULTIPLY"
        vm.inputs[1].default_value = stretch
        lk.new(pos, vm.inputs[0])
        sh = ns.new("ShaderNodeVectorMath"); sh.operation = "ADD"
        sh.inputs[1].default_value = shift
        lk.new(vm.outputs["Vector"], sh.inputs[0])
        nz = ns.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = scale
        nz.inputs["Detail"].default_value = detail
        lk.new(sh.outputs["Vector"], nz.inputs["Vector"])
        rp = ns.new("ShaderNodeMapRange")
        rp.inputs["From Min"].default_value = lo; rp.inputs["From Max"].default_value = hi
        lk.new(nz.outputs["Fac"], rp.inputs["Value"])
        return rp.outputs["Result"]

    # slub streaks: thick yarn runs ~2 mm wide and 1.5-5 cm long; weft (x) dominant, warp fewer
    dark = ns.new("ShaderNodeMath"); dark.operation = "MAXIMUM"
    lk.new(fac_noise((.07, 1.0, 1.0), (0.0, 0.0, 0.0), 480.0, 1.0, .60, .74), dark.inputs[0])
    lk.new(fac_noise((1.0, .08, 1.0), (3.7, 1.9, 0.0), 480.0, 1.0, .66, .78), dark.inputs[1])
    light = fac_noise((.06, 1.0, 1.0), (7.3, 2.2, 5.0), 430.0, 1.0, .63, .76)
    # flax mottle 2-5 cm (tonal variation)
    mottle = ns.new("ShaderNodeTexNoise")
    mottle.inputs["Scale"].default_value = 28.0
    mottle.inputs["Detail"].default_value = 3.0
    mottle.inputs["Roughness"].default_value = .55
    lk.new(pos, mottle.inputs["Vector"])
    # ~3 mm plain weave (the exporter snaps the band frequencies to whole periods)
    waves = []
    for axis, sc in (("X", 104.7), ("Y", 109.0)):
        wv = ns.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = axis
        wv.inputs["Scale"].default_value = sc
        wv.inputs["Distortion"].default_value = .4
        wv.inputs["Detail"].default_value = 1.0
        lk.new(pos, wv.inputs["Vector"])
        waves.append(wv.outputs["Fac"])
    weave = ns.new("ShaderNodeMath"); weave.operation = "MULTIPLY"
    lk.new(waves[0], weave.inputs[0]); lk.new(waves[1], weave.inputs[1])

    tone = ns.new("ShaderNodeValToRGB")          # flax mottle: oat with +-7 % value drift
    tone.color_ramp.elements[0].position = .32; tone.color_ramp.elements[0].color = rgba("#BEAC8D")
    tone.color_ramp.elements[1].position = .70; tone.color_ramp.elements[1].color = rgba("#D6C7AB")
    lk.new(mottle.outputs["Fac"], tone.inputs["Fac"])
    gr = ns.new("ShaderNodeValToRGB")            # fibre grain
    gr.color_ramp.elements[0].position = .3; gr.color_ramp.elements[0].color = rgba("#E2E2E2")
    gr.color_ramp.elements[1].position = .7; gr.color_ramp.elements[1].color = (1, 1, 1, 1)
    lk.new(grain.outputs["Fac"], gr.inputs["Fac"])
    wr = ns.new("ShaderNodeValToRGB")            # weave: thread crossings light, gaps darker
    wr.color_ramp.elements[0].position = 0.0; wr.color_ramp.elements[0].color = rgba("#B9B9B9")
    wr.color_ramp.elements[1].position = .55; wr.color_ramp.elements[1].color = (1, 1, 1, 1)
    lk.new(weave.outputs[0], wr.inputs["Fac"])
    m0 = ns.new("ShaderNodeMix"); m0.data_type = "RGBA"; m0.blend_type = "MULTIPLY"
    m0.inputs["Factor"].default_value = 1.0
    lk.new(tone.outputs["Color"], m0.inputs[6]); lk.new(gr.outputs["Color"], m0.inputs[7])
    m1 = ns.new("ShaderNodeMix"); m1.data_type = "RGBA"; m1.blend_type = "MULTIPLY"
    m1.inputs["Factor"].default_value = 1.0
    lk.new(m0.outputs[2], m1.inputs[6]); lk.new(wr.outputs["Color"], m1.inputs[7])
    sd = ns.new("ShaderNodeMath"); sd.operation = "MULTIPLY"; sd.inputs[1].default_value = .55
    lk.new(dark.outputs[0], sd.inputs[0])
    m2 = ns.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MIX"
    m2.inputs[7].default_value = rgba("#9C8662")
    lk.new(sd.outputs[0], m2.inputs["Factor"]); lk.new(m1.outputs[2], m2.inputs[6])
    sl = ns.new("ShaderNodeMath"); sl.operation = "MULTIPLY"; sl.inputs[1].default_value = .45
    lk.new(light, sl.inputs[0])
    m3 = ns.new("ShaderNodeMix"); m3.data_type = "RGBA"; m3.blend_type = "MIX"
    m3.inputs[7].default_value = rgba("#E9DFCB")
    lk.new(sl.outputs[0], m3.inputs["Factor"]); lk.new(m2.outputs[2], m3.inputs[6])
    lk.new(m3.outputs[2], p.inputs["Base Color"])
    # height: weave + raised slub yarns
    sb = ns.new("ShaderNodeMath"); sb.operation = "MAXIMUM"
    lk.new(dark.outputs[0], sb.inputs[0]); lk.new(light, sb.inputs[1])
    hw = ns.new("ShaderNodeMath"); hw.operation = "MULTIPLY_ADD"
    hw.inputs[1].default_value = .6
    lk.new(weave.outputs[0], hw.inputs[0]); lk.new(sb.outputs[0], hw.inputs[2])
    bump = ns.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 1.0
    bump.inputs["Distance"].default_value = .0008
    lk.new(hw.outputs[0], bump.inputs["Height"])
    lk.new(bump.outputs["Normal"], p.inputs["Normal"])
    m.diffuse_color = rgba("#CDBFA4")
    return m


def generate(p):
    """2026-11-20 repair r27 (review: stiff vinyl slab / document folder):
    - one closed filled envelope on a fine grid, built flat in unfolded coordinates, then folded:
      domed loft with wide, rounded, slumped bullnose edges, empty soft corner ears, a wandering
      seam height and a softly wavy outline (no box edges);
    - real geometric wrinkles: broad billows, long drape folds, narrow directional crease
      wrinkles in patches, edge pull wrinkles and compression wrinkles toward the fold;
    - irregular turn-down: roll radius and pressed thickness vary across the width, compression
      creases on the roll, a skewed, wavy hem and creased flap fabric;
    - sewn placket: thin hemmed cloth that follows the cover, pinched at each button, gaping in
      soft scallops between them, topstitched; fabric-covered buttons sit proud on it;
    - self-fabric rolled seam (no contrast outline); linen = duvet-only slub linen with a visible
      weave, slub streaks and tonal mottle; UVs from the unfolded fabric (same texel density on
      edges, roll and flap).
    width / depth = outer plan size; height = the filled loft."""
    w, d, h = p["width"], p["depth"], p["height"]
    fabric = p["fabric"]
    o = root("bed_linen_duvet_cover")
    cloth = _duvet_fabric(fabric)
    accent = {"linen": "linen_oat", "cotton": "fabric_ink", "velvet": "linen_oat"}[fabric]
    for part, (V, F, uv) in _parts(w, d, h).items():
        if part == "placket_topstitch":
            mesh_object(o, part, V, F, [accent], smooth=True)      # tonal thread
            continue
        ob = mesh_object(o, part, V, F, [fabric], smooth=True)
        ob.data.materials[0] = cloth
        if uv:
            # flat-fabric UVs (metres, unfolded): the weave runs straight over dome, roll and flap
            uvl = ob.data.uv_layers.new(name="authored_m")
            for poly in ob.data.polygons:
                for li in poly.loop_indices:
                    vi = ob.data.loops[li].vertex_index
                    uvl.data[li].uv = (uv[vi][0] / 100, uv[vi][1] / 100)
    set_dynamic(o, component_rules={"topology": "filled_sewn_envelope_slumped_wrinkled_turned_down_roll_button_placket",
        "material_slots": {"shell": fabric, "buttons": fabric, "seam": fabric, "thread": accent},
        "stretch_zone": ["width", "depth"], "not_physical_simulation": True})
    return o

def install(register):
    # 2026-11-17 review r3: 10 cm default loft (6 cm read as a board)
    w,d,h=200,220,10
    ps={"width":number("width",w,140,260,"Duvet cover outer width cm"),
        "depth":number("depth",d,180,260,"Duvet cover length cm"),
        "height":number("height",h,4,12,"Filled envelope thickness cm"),
        "fabric":choice("linen",["linen","cotton","velvet"],"Shell fabric PBR material")}
    # bbox = computed default build (r27): slumped, wrinkled cover with the head end turned down in
    # an irregular soft roll; seam outer edge = width, roll / foot seam ~ depth.
    md={"bbox_cm":{"min":[-100.0,-109.96,0],"max":[99.93,108.48,21.02],"size":[199.93,218.44,21.02]},
        "mount":"surface","role":"bedding","clearance_cm":{"front":0,"side":0,"behind":0},
        "support_surfaces":[],"description":"Filled duvet cover lying on the bed with the head end turned down: a plump, softly billowed envelope with rounded sewn edges, folded back over itself in one soft roll."}
    register("bed_linen","duvet_cover",generate,ps,md,
        [{"relation":"surface","description":"Place on mattress, not a load-bearing support."}],
        catalog_label_params=["width","depth","height","fabric"])
