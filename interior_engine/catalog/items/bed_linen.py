"""S1 slot 61: filled duvet cover lying on the bed with the head end turned down in one soft roll:
a plump, billowed, piped envelope with a buttoned closure placket at the foot end (repair r16)."""
import math
from interior_engine.catalog.modeling import root
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

PIPE_R = .8         # piping cord radius (cm); its outer edge is the cover's outer size
CORNER_R = 6.0      # plan radius of the sewn corners
TAPER = 22.0        # the filling runs out to the head / foot seams over this many cm
TAPER_X = 12.0      # ... and to the long side seams (plump, filled roll ends)
FLAP_FRAC = .24     # turned-down head flap length as a fraction of the depth

def _smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _relief(x, y):
    """Deterministic duvet relief (cm inputs) -> (billow, crease).
    - billow in about [-1, 1]: broad pillowy lumps 35-60 cm across (the filling settles unevenly);
    - crease in about [-.25, .9]: two families of soft pinched folds (34 / 23 cm apart, each ~9 cm
      wide, living in patches) on a warped domain, so no fold is straight.
    Nothing is narrower than ~9 cm: finer relief aliases on the mesh into a wood-grain."""
    u = x + 10.0 * math.sin(y * .031 + 1.1) + 4.0 * math.sin(y * .083 + x * .02 + .5)
    v = y + 9.0 * math.sin(x * .027 + 2.0) + 4.0 * math.sin(x * .071 - y * .015 + 1.7)

    def ridge(t, wd):
        s = math.sin(t) / wd
        return math.exp(-s * s)

    def patch(t):
        return .5 + .5 * math.sin(t)

    billow = (.5 * math.sin(u * .101 + 1.3) * math.sin(v * .131 + .4) + .32 * math.sin((u * .6 + v * .8) * .17 + 2.1)
              + .18 * math.sin((u * .9 - v * .45) * .23 + .7))
    f1 = ridge((u * .74 + v * .67) * math.pi / 34.0, .6) * (.25 + .75 * patch(x * .017 - y * .012 + .6))
    f2 = ridge((-u * .42 + v * .91) * math.pi / 23.0 + 1.0, .7) * (.15 + .85 * patch(x * .013 + y * .019 + 2.9))
    crease = .55 * f1 + .45 * f2 - .25
    return billow, crease


def _rise(e, E):
    """Filled-thickness factor e cm in from the sewn seam: 0 at the seam, a soft lens-shaped
    run-out (no vertical side wall), 1 from E cm in."""
    u = max(0.0, min(1.0, e / E))
    return math.sin(math.pi / 2 * u) ** .9


def _edge_wrinkle(s, e, seed):
    """Soft pull wrinkles running in from a sewn edge: s along the edge, e in from the seam (cm).
    Irregular ridges 8-13 cm apart, in patches, strongest 5-10 cm in, gone by ~35 cm."""
    w = s + 5.0 * math.sin(s * .043 + seed)
    r = (.6 * math.sin(w * 2 * math.pi / 13.0 + seed * 1.7)
         + .4 * math.sin(w * 2 * math.pi / 7.9 + seed * 3.1 + .5 * math.sin(s * .02)))
    env = (e / 6.0 if e < 6.0 else 1.0) * math.exp(-max(0.0, e - 6.0) / 10.0)
    return r * env * (.3 + .7 * (.5 + .5 * math.sin(s * .021 + seed * 2.3)))


def _softmin(p, q):
    """Soft minimum of two run-out factors in [0, 1] (exact when either is 0 or 1): the corners
    keep a real lens section instead of collapsing to two parallel sheets."""
    s = p + q - p * q
    return p * q / s if s > 1e-9 else 0.0


class _Fold:
    """Unfolded duvet coordinates -> the cover lying on the bed with its head end turned down.
    Unfolded y runs from the foot seam (-b) to the flap seam (y_end); local z is the height above
    the bed of the flat-lying envelope. y <= yr lies flat; the next pi*R cm wrap round a soft roll
    (bottom fabric outside, radius R, no crease); the rest lies back over the cover toward the foot."""

    def __init__(self, w, d, h):
        self.a, self.b, self.h = w / 2 - PIPE_R, d / 2 - PIPE_R, h
        self.R = h + 5.0
        self.yr = d / 2 - self.R
        self.yf = self.yr + math.pi * self.R          # flap starts here (unfolded)
        self.y_end = self.yf + FLAP_FRAC * d - PIPE_R
        self.bu = (self.y_end + self.b) / 2
        self.yc = (self.y_end - self.b) / 2

    def surf(self, x, yy):
        """(seam z, bottom z, top z) of the flat-lying envelope at unfolded (x, yy)."""
        a, bu, h = self.a, self.bu, self.h
        y = yy - self.yc
        ex, ey = a - abs(x), bu - abs(y)
        F = _softmin(_rise(ex, TAPER_X), _rise(ey, TAPER))
        zs = .22 * h + .22 * math.sin(.071 * x + .053 * y + .8)      # the seam line wanders a little
        zb = zs * (1 - _softmin(_rise(ex, 9.0), _rise(ey, 9.0)))     # underside rolls up to the seam
        bl, cr = _relief(x, y)
        W = _edge_wrinkle(y, ex, 1.0 if x > 0 else 2.0) + _edge_wrinkle(x, ey, 3.0 if y > 0 else 4.0)
        r2 = .5 * (x / a) ** 2 + .5 * (y / bu) ** 2
        wt = 1 - _smooth((yy - self.yr + 16.0) / 16.0)               # top relief: flat part only
        wt *= .3 + .7 * _smooth((yy + self.b - 13.0) / 12.0)         # calmer under the foot placket
        rel = (3.2 * bl - 3.8 * cr + 2.4 * W) * wt
        t = h * F * (.95 - .15 * r2) + rel * min(1.0, 1.6 * F)        # domed, pillowy, billowed
        zt = zb + max(.05, t)
        wb = _smooth((yy - self.yf) / 16.0)                            # bottom relief: flap only
        if wb > 0:
            bl2, cr2 = _relief(x + 63.0, y - 41.0)
            relb = (1.6 + 3.0 * bl2 - 3.2 * cr2 + 1.8 * W) * wb * min(1.0, 1.6 * F)
            zb = min(zb - relb, zt - .05)
        return zs, zb, zt

    def lower_top(self, x, Y):
        return self.surf(x, Y)[2]

    def map(self, px, py, z, zt):
        """Fold a point (plan px, py; local z; local top zt of that grid vertex) into place."""
        R, yr = self.R, self.yr
        if py <= yr:
            return (px, py, z)
        if py < self.yf:
            th = (py - yr) / R
            rho = R - z
            return (px, yr + rho * math.sin(th), R - rho * math.cos(th))
        u = py - self.yf
        Y = yr - u
        rest = self.lower_top(px, Y) + .6                              # resting on the cover below
        s = _smooth(u / 34.0)
        zin = max((1 - s) * (2 * R - zt) + s * rest, rest)            # flap underside here
        return (px, Y, zin + zt - z)


def _plan(x, y, a, b):
    """Square grid -> rounded sewn corners (radius CORNER_R): each corner square maps onto a
    quarter disc; everything outside the corner squares is unchanged."""
    cx, cy = a - CORNER_R, b - CORNER_R
    dx, dy = abs(x) - cx, abs(y) - cy
    if dx > 0 and dy > 0:
        k = max(dx, dy) / math.hypot(dx, dy)
        x, y = math.copysign(cx + dx * k, x), math.copysign(cy + dy * k, y)
    return x, y


def _axis(lo, hi, step=1.4, ramp=4.0, ne=6):
    """lo..hi about `step` apart, refined over the last `ramp` cm toward both seams."""
    n = max(1, int(round((hi - lo - 2 * ramp) / step)))
    mid = [lo + ramp + (hi - lo - 2 * ramp) * k / n for k in range(n + 1)]
    head = [lo + ramp * (k / ne) ** 1.5 for k in range(ne)]
    tail = [hi - ramp * (k / ne) ** 1.5 for k in range(ne - 1, -1, -1)]
    return head + mid + tail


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


def _tube_loop(V, F, pts, outs, rad, sides=10):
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


def _lathe_at(V, F, c, u1, u2, nrm, prof, seg=24):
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
    a, b, bu, yc = fd.a, fd.b, fd.bu, fd.yc          # seam; piping outer edge = w / 2, d / 2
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
                top[i, j] = bot[i, j] = len(V); V.append(q); UV.append((px, py)); MID[i, j] = q
                continue
            qt, qb = fd.map(px, py, zt, zt), fd.map(px, py, zb, zt)
            top[i, j] = len(V); V.append(qt); UV.append((px, py))
            bot[i, j] = len(V); V.append(qb); UV.append((px, py))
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
            F.append(qt); F.append(qb)
    parts["filled_envelope"] = (V, F, UV)

    # ---- contrast piping cord sewn into the rim seam (CCW in the unfolded plan)
    rim = ([(i, 0) for i in range(nu - 1)] + [(nu - 1, j) for j in range(nv - 1)]
           + [(i, nv - 1) for i in range(nu - 1, 0, -1)] + [(0, j) for j in range(nv - 1, 0, -1)])
    pts, outs = [], []
    for i, j in rim:
        p = V[top[i, j]]
        n = MID[min(max(i, 1), nu - 2), min(max(j, 1), nv - 2)]
        pts.append(p); outs.append(tuple(p[k] - n[k] for k in range(3)))
    PV, PF = [], []
    _tube_loop(PV, PF, pts, outs, PIPE_R)
    parts["piped_seam"] = (PV, PF, None)

    # ---- closure placket along the foot (-y) end: a doubled fabric flap lying on the cover
    e0, e1 = 2.4, 12.5
    jj = [j for j, y in enumerate(ys) if -b + e0 <= y <= -b + e1]
    xe = a - CORNER_R - 1.5                          # stays clear of the rounded corners
    ii = [i for i, x in enumerate(xs) if abs(x) <= xe]
    yb0, yb1 = ys[jj[0]], ys[jj[-1]]

    def off(x, y):
        v = (y - yb0) / (yb1 - yb0)
        ux = _smooth((xe - abs(x)) / 4.0)
        return (.45 + .75 * math.sin(math.pi * max(0.0, min(1.0, v))) ** .5) * (.4 + .6 * ux)

    P, BUV = [], []
    for j in jj:
        row = []
        for i in ii:
            x, y = xs[i], ys[j]
            px, py = plan(x, y)
            row.append((px, py, S[i, j] + off(x, y), S[i, j] - .3))
        P.append(row)
    BV, BF = [], []
    _slab(BV, BF, P)
    parts["closure_placket"] = (BV, BF, [(q[0], q[1]) for q in BV])

    def H(x, y):
        return fd.surf(x, y)[2] + off(x, y)

    # ---- wood buttons down the middle of the placket (slightly sunk into the flap)
    yc_ = (yb0 + yb1) / 2
    xb = a - 14.0
    nb = max(3, int(round(2 * xb / 24.0)) + 1)
    prof = [(r * 1.75, z * 1.5) for r, z in
            [(0, .30), (.35, .29), (.62, .33), (.80, .42), (.95, .40), (1.05, .28), (1.08, .14), (1.0, .02), (.7, 0.0), (0, 0.0)]]
    KV, KF = [], []
    for k in range(nb):
        x = -xb + 2 * xb * k / (nb - 1)
        hx = (H(x + .5, yc_) - H(x - .5, yc_))
        hy = (H(x, yc_ + .5) - H(x, yc_ - .5))
        nl = math.sqrt(hx * hx + hy * hy + 1)
        nrm = (-hx / nl, -hy / nl, 1 / nl)
        ul = math.sqrt(1 + hx * hx)
        u1 = (1 / ul, 0.0, hx / ul)
        u2 = (nrm[1] * u1[2] - nrm[2] * u1[1], nrm[2] * u1[0] - nrm[0] * u1[2], nrm[0] * u1[1] - nrm[1] * u1[0])
        z = H(x, yc_) - .1
        _lathe_at(KV, KF, (x, yc_, z), u1, u2, nrm, prof)
    parts["placket_buttons"] = (KV, KF, None)

    # ---- contrast topstitching along both long edges of the placket: half-sunk thread dashes
    SV, SF = [], []
    for ysx in (yb1 - 1.2, yb0 + 1.1):
        x = -xe + 2.0
        while x + .9 < xe - 2.0:
            p0 = (x, ysx, H(x, ysx)); p1 = (x + .9, ysx, H(x + .9, ysx))
            base = len(SV); r = .2
            for p in (p0, p1):
                for k in range(6):
                    ang = 2 * math.pi * k / 6
                    SV.append((p[0], p[1] + r * math.cos(ang), p[2] + r * math.sin(ang)))
            SV.append((p0[0] - .15, p0[1], p0[2])); SV.append((p1[0] + .15, p1[1], p1[2]))
            c0, c1 = base + 12, base + 13
            for k in range(6):
                k2 = (k + 1) % 6
                SF.append((base + k, base + k2, base + 6 + k2, base + 6 + k))
                SF.append((c0, base + k2, base + k))
                SF.append((c1, base + 6 + k, base + 6 + k2))
            x += 1.4
    parts["placket_topstitch"] = (SV, SF, None)
    return parts


def _duvet_fabric(fabric):
    """duvet_cover-only washed slub linen "Interior/duvet_slub_linen" (pbr.py and every other
    linen user are untouched). r14 (review: flat beige plastic, barely visible weave, stripey moire
    on a regular coarse weave): a fine plain weave (~2.5 mm, too fine to beat into moire) under
    irregular slub streaks along warp and weft (3-5 mm wide, 3-10 cm long) and a soft heathered
    flax tone, with a matching bump and a matte sheen. cotton / velvet are used as they are."""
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
    out = ns.new("ShaderNodeOutputMaterial"); out.location = (900, 0)
    p = ns.new("ShaderNodeBsdfPrincipled"); p.location = (650, 0)
    lk.new(p.outputs["BSDF"], out.inputs["Surface"])
    p.inputs["Roughness"].default_value = .86
    p.inputs["Sheen Weight"].default_value = .22
    p.inputs["Sheen Tint"].default_value = rgba("#E9DCC6")
    p.inputs["Sheen Roughness"].default_value = .5
    pos = ns.new("ShaderNodeNewGeometry").outputs["Position"]
    # heather first: the exporter sizes the texture tile from the first noise (-> .6 m tile)
    heather = ns.new("ShaderNodeTexNoise")
    heather.inputs["Scale"].default_value = 22.0
    heather.inputs["Detail"].default_value = 3.0
    heather.inputs["Roughness"].default_value = .55
    lk.new(pos, heather.inputs["Vector"])

    def streak(stretch, sc, seedshift):
        vm = ns.new("ShaderNodeVectorMath"); vm.operation = "MULTIPLY"
        vm.inputs[1].default_value = stretch
        lk.new(pos, vm.inputs[0])
        sh = ns.new("ShaderNodeVectorMath"); sh.operation = "ADD"
        sh.inputs[1].default_value = seedshift
        lk.new(vm.outputs["Vector"], sh.inputs[0])
        nz = ns.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = sc
        nz.inputs["Detail"].default_value = 1.5
        lk.new(sh.outputs["Vector"], nz.inputs["Vector"])
        rp = ns.new("ShaderNodeValToRGB")
        rp.color_ramp.elements[0].position = .64; rp.color_ramp.elements[0].color = (0, 0, 0, 1)
        rp.color_ramp.elements[1].position = .70; rp.color_ramp.elements[1].color = (1, 1, 1, 1)
        lk.new(nz.outputs["Fac"], rp.inputs["Fac"])
        return rp.outputs["Color"]

    warp = streak((1.0, .03, 1.0), 160.0, (0.0, 0.0, 0.0))
    weft = streak((.03, 1.0, 1.0), 150.0, (3.7, 1.9, 0.0))
    slub = ns.new("ShaderNodeMath"); slub.operation = "MAXIMUM"
    lk.new(warp, slub.inputs[0]); lk.new(weft, slub.inputs[1])
    waves = []
    for axis, sc in (("X", 130.0), ("Y", 137.0)):
        wv = ns.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = axis
        wv.inputs["Scale"].default_value = sc
        wv.inputs["Distortion"].default_value = .4
        wv.inputs["Detail"].default_value = 1.0
        lk.new(pos, wv.inputs["Vector"])
        waves.append(wv.outputs["Fac"])
    weave = ns.new("ShaderNodeMath"); weave.operation = "MULTIPLY"
    lk.new(waves[0], weave.inputs[0]); lk.new(waves[1], weave.inputs[1])

    tone = ns.new("ShaderNodeValToRGB")
    tone.color_ramp.elements[0].position = .32; tone.color_ramp.elements[0].color = rgba("#C6B392")
    tone.color_ramp.elements[1].position = .70; tone.color_ramp.elements[1].color = rgba("#CEBEA0")
    lk.new(heather.outputs["Fac"], tone.inputs["Fac"])
    wr = ns.new("ShaderNodeValToRGB")
    wr.color_ramp.elements[0].position = 0.0; wr.color_ramp.elements[0].color = rgba("#CFCFCF")
    wr.color_ramp.elements[1].position = .6; wr.color_ramp.elements[1].color = (1, 1, 1, 1)
    lk.new(weave.outputs[0], wr.inputs["Fac"])
    m1 = ns.new("ShaderNodeMix"); m1.data_type = "RGBA"; m1.blend_type = "MULTIPLY"
    m1.inputs["Factor"].default_value = 1.0
    lk.new(tone.outputs["Color"], m1.inputs[6]); lk.new(wr.outputs["Color"], m1.inputs[7])
    sf = ns.new("ShaderNodeMath"); sf.operation = "MULTIPLY"; sf.inputs[1].default_value = .45
    lk.new(slub.outputs[0], sf.inputs[0])
    m2 = ns.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MIX"
    m2.inputs[7].default_value = rgba("#94805F")
    lk.new(sf.outputs[0], m2.inputs["Factor"]); lk.new(m1.outputs[2], m2.inputs[6])
    lk.new(m2.outputs[2], p.inputs["Base Color"])
    hw = ns.new("ShaderNodeMath"); hw.operation = "MULTIPLY_ADD"
    hw.inputs[1].default_value = .4
    lk.new(weave.outputs[0], hw.inputs[0]); lk.new(slub.outputs[0], hw.inputs[2])
    bump = ns.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .8
    bump.inputs["Distance"].default_value = .0006
    lk.new(hw.outputs[0], bump.inputs["Height"])
    lk.new(bump.outputs["Normal"], p.inputs["Normal"])
    m.diffuse_color = rgba("#C9B796")
    return m


def generate(p):
    """2026-11-19 repair r16 (r14 lost the registered turn-down and read as a flat board):
    - one closed filled envelope built flat in unfolded coordinates, then folded: the head end
      wraps round a soft roll (outer radius h + 5 cm, no crease, no bar) and lies back over the
      cover, resting on it (never intersecting it);
    - billows / pinched creases / edge pull wrinkles of about 3-4 cm on the top and on the
      turned-down flap; lens-shaped sewn edges, rounded corners;
    - contrast piping cord in the perimeter seam, buttoned placket with larger wood buttons and
      contrast topstitching at the foot end;
    - linen = the duvet-only washed slub linen; UVs from the unfolded fabric.
    width / depth = outer plan size (piping / roll included); height = the filled loft."""
    w, d, h = p["width"], p["depth"], p["height"]
    fabric = p["fabric"]
    o = root("bed_linen_duvet_cover")
    cloth = _duvet_fabric(fabric)
    accent = {"linen": "fabric_clay", "cotton": "fabric_ink", "velvet": "linen_oat"}[fabric]
    for part, (V, F, uv) in _parts(w, d, h).items():
        if part == "placket_buttons":
            mesh_object(o, part, V, F, ["walnut"], smooth=True)
            continue
        if part in ("placket_topstitch", "piped_seam"):
            mesh_object(o, part, V, F, [accent], smooth=True)      # contrast piping + thread
            continue
        ob = mesh_object(o, part, V, F, [fabric], smooth=True)
        ob.data.materials[0] = cloth
        if uv:
            # flat-fabric UVs (metres, unfolded): the weave runs straight over dome and roll
            uvl = ob.data.uv_layers.new(name="authored_m")
            for poly in ob.data.polygons:
                for li in poly.loop_indices:
                    vi = ob.data.loops[li].vertex_index
                    uvl.data[li].uv = (uv[vi][0] / 100, uv[vi][1] / 100)
    set_dynamic(o, component_rules={"topology": "filled_sewn_envelope_turned_down_roll_piped_button_placket",
        "material_slots": {"shell": fabric, "buttons": "walnut", "piping": accent},
        "stretch_zone": ["width", "depth"], "not_physical_simulation": True})
    return o

def install(register):
    # 2026-11-17 review r3: 10 cm default loft (6 cm read as a board)
    w,d,h=200,220,10
    ps={"width":number("width",w,140,260,"Duvet cover outer width cm"),
        "depth":number("depth",d,180,260,"Duvet cover length cm"),
        "height":number("height",h,4,12,"Filled envelope thickness cm"),
        "fabric":choice("linen",["linen","cotton","velvet"],"Shell fabric PBR material")}
    # bbox = computed default build (r16): cover with the head end turned down in a soft roll;
    # piping outer edge = width, roll / foot piping = depth.
    md={"bbox_cm":{"min":[-100.0,-110.0,0],"max":[100.0,110.0,30.38],"size":[200.0,220.0,30.38]},
        "mount":"surface","role":"bedding","clearance_cm":{"front":0,"side":0,"behind":0},
        "support_surfaces":[],"description":"Filled duvet cover lying on the bed with the head end turned down: a plump, softly billowed envelope with rounded sewn edges, folded back over itself in one soft roll."}
    register("bed_linen","duvet_cover",generate,ps,md,
        [{"relation":"surface","description":"Place on mattress, not a load-bearing support."}],
        catalog_label_params=["width","depth","height","fabric"])
