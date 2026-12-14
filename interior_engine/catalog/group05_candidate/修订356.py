"""INT-B-356 bar stool: solid ash round seat, four splayed turned legs, a satin-brass foot ring held
off the legs by brass collars and stand-offs, and a low curved crest rail on short spindles.

Front = local -Y, the backrest is at the rear (+Y). Width X, height Z; the stool stands on z = 0.

Construction (centimetres, real scale; section sizes do not stretch with the envelope):

* Seat: one solid disc, seat_depth_cm across (round: the contract keeps the plan square and the
  solver keeps the seat inside the depth), 3.6 cm thick, top at seat_height_cm. The top arris is
  rounded (1.1 cm radius); the underside has a 1.2 cm chamfer so the edge reads thin. Its flat
  faces are filled with concentric rings (128 -> 64 -> 32 -> 16 segments), not a triangle fan.
* Legs: four turned legs (3.6 cm at the seat, 2.8 cm at the floor), on the diagonals, splayed
  outward so the feet stand at the corners of the contract footprint (anti-tip base). They are
  built from horizontal sections of the tilted, tapered leg, so the foot is cut level with the
  floor; a small round-over eases the foot arris. Each leg is socketed 1.6 cm into the seat
  underside (round tenon).
* Foot ring: a 2.1 cm satin-brass tube bent into a ring INSIDE the legs, 44 cm below the seat
  (clamped to at least 18 cm above the floor). It touches no leg: at every leg a brass collar
  (2.8 cm band) clamps round the leg and a short 1.1 cm stand-off tube carries the ring 1.2 cm
  clear of the collar, the way a metal foot rest is screwed to wooden legs.
* Back: the height above the seat (height_cm - seat_height_cm) is a low back. When there is room
  (>= 4.5 cm) a curved crest rail (2.2 cm thick solid ash, following the seat's rear edge over
  110 degrees) stands on three short turned spindles socketed into the seat; the rail top is the
  contract top. With less room the rail sits directly on the seat as a rear lip (let in 3 mm).
  Rail ends are cut square with a 3 mm chamfer; long edges are rounded (6 mm).

Materials: one generated ash/oak long-grain finish per frame_finish_ref (colour, ring-porous grain
and a relief that the export bakes to a normal map). One period of the grain is half the export
tile (12.5 cm of a 25 cm, 1024 px tile: about 41 px per cm), so the export's seamless pass leaves
it unchanged and the grain stays crisp at 45 cm. The brass is a soft champagne satin brass, not a
saturated yellow, to suit the warm white and light wood palette.

All points are authored in final centimetres and mapped back through the contract calibration, so
both the default fit and the calibrated fit for edited parameters land exactly on the contract
box: the feet reach the plan extents, the leg soles lie on z = 0 and the crest rail (or the seat
when there is no back) is the top.
"""
import json
import math
from pathlib import Path

CONTRACT = Path(__file__).resolve().parent / 'contracts' / 'INT-B-356.json'
AUTHORED_UV = 'authored_m'    # interior_engine.export.gltf_materials.AUTHORED_UV (metres)
HALF = 512                     # texture period in px (one half of the 1024 px export tile)

SEAT_T = 3.6                   # seat thickness
SEAT_ROUND = 1.1               # top arris radius
LEG_TOP_R, LEG_FOOT_R = 1.8, 1.4
LEG_SOCKET = 1.6               # leg tenon depth into the seat
LEG_IN = 0.70                  # leg top centre on the diagonal, share of the seat radius
RING_BELOW_SEAT = 44.0
RING_MIN_Z = 18.0
TUBE_R = 1.05                  # foot ring tube radius
STUB_R, STUB_VIS = 0.55, 1.2   # stand-off radius and its visible length
COLLAR_T, COLLAR_H = 0.3, 2.8
RAIL_T, RAIL_CR = 2.2, 0.6
RAIL_SPAN = math.radians(55)   # half the angle the crest rail covers, about the +Y axis
SPINDLE_R0, SPINDLE_R1 = 0.85, 0.75

SEG_SEAT, SEG_LEG, SEG_RING, SEG_TUBE = 128, 48, 160, 20


def wood_key(p):
    return str(p.get('frame_finish_ref', 'oiled_ash')) + '_stool_grain'


BRASS = 'stool_satin_brass'
WOOD_SRGB = {'oiled_ash': 'dcc7a1', 'smoked_oak': '86694a'}


# ---------------------------------------------------------------- mesh helper (cm)
class Mesh:
    def __init__(self):
        self.v, self.f = [], []
        self.uv = None          # optional per-face corner coordinates (cm), parallel to f

    def face_uv(self, face, uv):
        if self.uv is None:
            self.uv = [None] * len(self.f)
        self.uv.extend([None] * (len(self.f) - len(self.uv)))
        self.f.append(face)
        self.uv.append(uv)

    def bridge_uv(self, a, b, ua, ub):
        """Like bridge, with per-column coordinates (n + 1 entries each, the last closes the seam)."""
        n = len(a)
        for j in range(n):
            k = (j + 1) % n
            self.face_uv((a[j], a[k], b[k], b[j]), (ua[j], ua[j + 1], ub[j + 1], ub[j]))

    def fan_uv(self, ring, centre):
        c = len(self.v)
        self.v.append(centre)
        n = len(ring)
        for j in range(n):
            face = (ring[j], ring[(j + 1) % n], c)
            self.face_uv(face, tuple((self.v[i][0], self.v[i][1]) for i in face))

    def add_ring(self, pts):
        start = len(self.v)
        self.v.extend(pts)
        return list(range(start, start + len(pts)))

    def bridge(self, a, b):
        n = len(a)
        assert n == len(b)
        for j in range(n):
            k = (j + 1) % n
            self.f.append((a[j], a[k], b[k], b[j]))

    def halve(self, outer, inner):
        """Stitch a ring of 2n vertices to a concentric ring of n vertices."""
        n = len(inner)
        assert len(outer) == 2 * n
        for j in range(n):
            a0, a1, a2 = outer[2 * j], outer[2 * j + 1], outer[(2 * j + 2) % (2 * n)]
            b0, b1 = inner[j], inner[(j + 1) % n]
            self.f.append((a0, a1, b0))
            self.f.append((a1, a2, b1, b0))

    def fan(self, ring, centre):
        c = len(self.v)
        self.v.append(centre)
        n = len(ring)
        for j in range(n):
            self.f.append((ring[j], ring[(j + 1) % n], c))

    def cap(self, ring):
        self.f.append(tuple(ring))


def circle(cx, cy, z, rx, ry, n, phase=0.0):
    return [(cx + rx * math.cos(phase + 2 * math.pi * j / n), cy + ry * math.sin(phase + 2 * math.pi * j / n), z)
            for j in range(n)]


# ---------------------------------------------------------------- layout
def layout(w, d, h, sh, sd):
    R = sd / 2.0
    z_top = sh - SEAT_T + LEG_SOCKET            # leg top (inside the seat)
    dt = LEG_IN * R                             # leg top centre, distance along the diagonal
    # Feet: the outermost point of each level-cut foot reaches the plan extents.
    df = math.sqrt(2) * (min(w, d) / 2 - LEG_FOOT_R)
    for _ in range(8):
        tan_t = (df - dt) / z_top
        cos_t = 1 / math.sqrt(1 + tan_t * tan_t)
        a, b2 = LEG_FOOT_R / cos_t, LEG_FOOT_R
        ext = math.sqrt((a * a + b2 * b2) / 2)
        df = math.sqrt(2) * (min(w, d) / 2 - ext)
    tan_t = (df - dt) / z_top
    cos_t = 1 / math.sqrt(1 + tan_t * tan_t)
    z_ring = max(RING_MIN_Z, sh - RING_BELOW_SEAT)
    rho = df - (df - dt) * z_ring / z_top       # leg axis distance from the centre at ring height
    rl = LEG_FOOT_R + (LEG_TOP_R - LEG_FOOT_R) * z_ring / z_top
    ring_r = rho - (rl + COLLAR_T) / cos_t - STUB_VIS - TUBE_R
    back = h - sh
    if back >= 4.5:
        mode = 'spindles'
        rail_h = min(6.5, max(3.5, .5 * back))
    elif back >= .6:
        mode = 'lip'
        rail_h = back + .3
    else:
        mode, rail_h = 'none', 0.0
    return dict(R=R, z_top=z_top, dt=dt, df=df, tan_t=tan_t, cos_t=cos_t, z_ring=z_ring, rho=rho,
                rl=rl, ring_r=ring_r, back=back, mode=mode, rail_h=rail_h)


# ---------------------------------------------------------------- parts (cm)
def seat(L, sh):
    R = L['R']
    m = Mesh()
    top, bot = sh, sh - SEAT_T
    prof = []                                    # (radius, z, segments) from the top centre outward
    for share, n in ((.2, 16), (.45, 32), (.72, 64)):
        prof.append((share * R, top, n))
    for k in range(6):
        a = math.radians(18 * k)
        prof.append((R - SEAT_ROUND + SEAT_ROUND * math.sin(a), top - SEAT_ROUND + SEAT_ROUND * math.cos(a), SEG_SEAT))
    prof += [(R, top - 2.3, SEG_SEAT), (R - .1, top - 2.5, SEG_SEAT), (R - 1.3, bot + .15, SEG_SEAT),
             (R - 1.6, bot, SEG_SEAT)]
    for share, n in ((.72, 64), (.45, 32), (.2, 16)):
        prof.append((share * R, bot, n))
    rings = [m.add_ring(circle(0, 0, z, r, r, n)) for r, z, n in prof]
    m.fan(rings[0], (0.0, 0.0, top))
    for a, b in zip(rings, rings[1:]):
        if len(a) == len(b):
            m.bridge(a, b)
        elif len(b) == 2 * len(a):
            m.halve(b, a)
        else:
            m.halve(a, b)
    m.fan(rings[-1], (0.0, 0.0, bot))
    return m


def leg_axis(L, sx, sy, z):
    s = L['df'] - (L['df'] - L['dt']) * z / L['z_top']
    return sx * s / math.sqrt(2), sy * s / math.sqrt(2)


def leg_section(L, sx, sy, z, dr, n):
    """Horizontal section of the tilted, tapered leg at height z, radius offset dr."""
    cx, cy = leg_axis(L, sx, sy, z)
    r = LEG_FOOT_R + (LEG_TOP_R - LEG_FOOT_R) * z / L['z_top'] + dr
    e1 = (sx / math.sqrt(2), sy / math.sqrt(2))   # horizontal tilt direction (outward)
    e2 = (-e1[1], e1[0])
    a1 = r / L['cos_t']
    out = []
    for j in range(n):
        t = math.pi + 2 * math.pi * j / n
        c, s = math.cos(t), math.sin(t)
        out.append((cx + a1 * c * e1[0] + r * s * e2[0], cy + a1 * c * e1[1] + r * s * e2[1], z))
    return out


def leg(L, sx, sy):
    m = Mesh()
    zt = L['z_top']
    levels = [(0.0, -.30), (.09, -.09), (.30, 0.0), (zt * .25, 0.0), (zt * .5, 0.0), (zt * .75, 0.0), (zt, 0.0)]
    rings = [m.add_ring(leg_section(L, sx, sy, z, dr, SEG_LEG)) for z, dr in levels]
    # Grain coordinates along the leg axis and round its circumference (seam on the inner side).
    circ = (LEG_TOP_R + LEG_FOOT_R) / 2
    cols = [[(z / L['cos_t'], circ * 2 * math.pi * j / SEG_LEG) for j in range(SEG_LEG + 1)] for z, _ in levels]
    for (a, b), (ua, ub) in zip(zip(rings, rings[1:]), zip(cols, cols[1:])):
        m.bridge_uv(a, b, ua, ub)
    cx, cy = leg_axis(L, sx, sy, 0.0)
    m.fan_uv(rings[0], (cx, cy, 0.0))
    cx, cy = leg_axis(L, sx, sy, zt)
    m.fan_uv(rings[-1], (cx, cy, zt))
    return m


def collar(L, sx, sy):
    m = Mesh()
    zr, hh = L['z_ring'], COLLAR_H / 2
    prof = [(-hh, -.15), (-hh, .15), (-hh + .12, COLLAR_T), (hh - .12, COLLAR_T), (hh, .15), (hh, -.15)]
    rings = [m.add_ring(leg_section(L, sx, sy, zr + dz, dr, SEG_LEG)) for dz, dr in prof]
    for a, b in zip(rings, rings[1:] + rings[:1]):
        m.bridge(a, b)
    return m


def stub(L, sx, sy):
    """Horizontal stand-off tube from inside the collar/leg to inside the ring tube."""
    m = Mesh()
    ux, uy = sx / math.sqrt(2), sy / math.sqrt(2)
    vx, vy = -uy, ux
    z = L['z_ring']
    r0 = L['rho'] - .5 * L['rl']
    r1 = L['ring_r'] + .4 * TUBE_R
    rings = []
    for dist in (r0, r1):
        pts = []
        for j in range(16):
            t = 2 * math.pi * j / 16
            c, s = math.cos(t), math.sin(t)
            pts.append((dist * ux + STUB_R * c * vx, dist * uy + STUB_R * c * vy, z + STUB_R * s))
        rings.append(m.add_ring(pts))
    m.bridge(rings[0], rings[1])
    m.cap(rings[0])
    m.cap(list(reversed(rings[1])))
    return m


def foot_ring(L):
    m = Mesh()
    R, z = L['ring_r'], L['z_ring']
    rings = []
    for i in range(SEG_RING):
        a = 2 * math.pi * i / SEG_RING + math.pi / 4
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for j in range(SEG_TUBE):
            t = 2 * math.pi * j / SEG_TUBE
            rr = R + TUBE_R * math.cos(t)
            pts.append((rr * ca, rr * sa, z + TUBE_R * math.sin(t)))
        rings.append(m.add_ring(pts))
    for a, b in zip(rings, rings[1:] + rings[:1]):
        m.bridge(a, b)
    return m


def rail_section(rb, z0, z1, t, cr, phi):
    """Rounded-rectangle section (radial x vertical) at angle phi, 16 points."""
    pts = []
    ht, hz = t / 2, (z1 - z0) / 2
    zc = (z0 + z1) / 2
    cr = min(cr, ht * .9, hz * .9)
    corners = [(ht - cr, hz - cr, 0), (-ht + cr, hz - cr, 90), (-ht + cr, -hz + cr, 180), (ht - cr, -hz + cr, 270)]
    for ox, oz, a0 in corners:
        for k in range(4):
            a = math.radians(a0 + 30 * k)
            pts.append((ox + cr * math.cos(a), oz + cr * math.sin(a)))
    c, s = math.cos(phi), math.sin(phi)
    return [((rb + u) * c, (rb + u) * s, zc + v) for u, v in pts]


def crest_rail(L, sh, h):
    m = Mesh()
    rb = L['R'] - 1.8
    z0 = h - L['rail_h'] if L['mode'] == 'spindles' else sh - .3
    t = RAIL_T + (.2 if L['mode'] == 'lip' else 0.0)
    ch = .3
    dphi = ch / rb
    lo, hi = math.pi / 2 - RAIL_SPAN, math.pi / 2 + RAIL_SPAN
    n = 44
    phis = [lo + (hi - lo) * k / n for k in range(n + 1)]
    stations = [(lo, True)] + [(lo + dphi, False)] + [(p, False) for p in phis[1:-1]] + [(hi - dphi, False), (hi, True)]
    rings = []
    for phi, inset in stations:
        if inset:
            rings.append(m.add_ring(rail_section(rb, z0 + ch, h - ch, t - 2 * ch, RAIL_CR * .5, phi)))
        else:
            rings.append(m.add_ring(rail_section(rb, z0, h, t, RAIL_CR, phi)))
    for a, b in zip(rings, rings[1:]):
        m.bridge(a, b)
    m.cap(rings[0])
    m.cap(list(reversed(rings[-1])))
    return m, rb, z0


def spindle(rb, phi, zb, zt):
    m = Mesh()
    cx, cy = rb * math.cos(phi), rb * math.sin(phi)
    # seam toward the back of the stool
    rings = [m.add_ring(circle(cx, cy, z, r, r, 24, phi)) for z, r in ((zb, SPINDLE_R0), (zt, SPINDLE_R1))]
    circ = (SPINDLE_R0 + SPINDLE_R1) / 2
    cols = [[(z, circ * 2 * math.pi * j / 24) for j in range(25)] for z in (zb, zt)]
    m.bridge_uv(rings[0], rings[1], cols[0], cols[1])
    m.fan_uv(rings[0], (cx, cy, zb))
    m.fan_uv(rings[1], (cx, cy, zt))
    return m


def parts(w, d, h, sh, sd):
    L = layout(w, d, h, sh, sd)
    out = [('round_seat', seat(L, sh), 'wood')]
    for idx, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        out.append((f'splayed_leg_{idx}', leg(L, sx, sy), 'wood'))
        out.append((f'ring_collar_{idx}', collar(L, sx, sy), 'brass'))
        out.append((f'ring_standoff_{idx}', stub(L, sx, sy), 'brass'))
    out.append(('brass_foot_ring', foot_ring(L), 'brass'))
    if L['mode'] != 'none':
        rail, rb, z0 = crest_rail(L, sh, h)
        out.append(('crest_rail', rail, 'wood'))
        if L['mode'] == 'spindles':
            for idx, off in enumerate((-.62 * RAIL_SPAN, 0.0, .62 * RAIL_SPAN)):
                out.append((f'back_spindle_{idx}', spindle(rb, math.pi / 2 + off, sh - 1.2, z0 + .8), 'wood'))
    return out, L


# ---------------------------------------------------------------- materials
def _field(rng, n, su, sv):
    import numpy as np
    fu = np.fft.fftfreq(n)[None, :]
    fv = np.fft.fftfreq(n)[:, None]
    spec = np.fft.fft2(rng.standard_normal((n, n)))
    spec *= np.exp(-2 * (math.pi * fu * su) ** 2 - 2 * (math.pi * fv * sv) ** 2)
    f = np.real(np.fft.ifft2(spec))
    return (f - f.mean()) / (f.std() + 1e-12)


def long_grain(seed, rings, n=HALF):
    """Flat-sawn long grain along u (columns); one period = 12.5 cm. Returns (rgb multiplier, relief)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    v, u = np.mgrid[:n, :n].astype(np.float64) / n
    tau = 2 * math.pi
    ring = (rings * v + .6 * np.sin(tau * 2 * v + .4) + .3 * np.sin(tau * 5 * v + 2.0)
            + .5 * _field(rng, n, 420, 110) + .12 * _field(rng, n, 90, 25))
    frac = ring - np.floor(ring)
    streak = _field(rng, n, 9, .8)
    fibre = _field(rng, n, 70, .7)
    early = (np.exp(-((frac - .12) / .10) ** 2) + np.exp(-((frac - 1.12) / .10) ** 2)) * (.75 + .25 * np.clip(fibre, -1.5, 1.5))
    late = np.clip((frac - .35) / .6, 0, 1) ** 2
    edge = np.exp(-((frac - .96) / .04) ** 2)
    pores = np.clip(streak - 1.0, 0, None) * (.2 + 1.5 * early)
    broad = _field(rng, n, 260, 140)
    lum = (1.04 - .12 * early - .04 * late - .05 * edge - .15 * np.clip(pores, 0, 1.4)
           + .016 * fibre + .03 * broad)
    dark = np.clip(1 - lum, 0, None)
    rgb = np.stack([lum + .10 * dark, lum, lum - .14 * dark], axis=2)
    relief = .55 + .03 * fibre - .45 * np.clip(pores, 0, 1) - .10 * early + .05 * late
    return rgb, np.clip(relief, 0, 1)


def _lin(c):
    return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4


def _principled(mat):
    return next(node for node in mat.node_tree.nodes if node.type == 'BSDF_PRINCIPLED')


def timber(b, key, srgb, seed, rings):
    import bpy
    import numpy as np
    mat = b.material(key)
    if mat.get('generated_356'):
        return
    rgb, relief = long_grain(seed, rings)
    base = np.array([int(srgb[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    colour = np.clip(base[None, None, :] * rgb, 0, 1)
    s = 2 * HALF
    tex = np.ones((s, s, 4), np.float32)
    tex[:, :, :3] = np.tile(colour, (2, 2, 1))
    img = bpy.data.images.new('Texture_' + key + '_grain', width=s, height=s, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    hgt = np.ones((s, s, 4), np.float32)
    hgt[:, :, :3] = np.tile(relief, (2, 2))[:, :, None]
    himg = bpy.data.images.new('Texture_' + key + '_relief', width=s, height=s, alpha=False)
    himg.colorspace_settings.name = 'Non-Color'
    himg.pixels.foreach_set(hgt.ravel())
    himg.pack()
    tree = mat.node_tree
    shader = _principled(mat)
    node = next((nd for nd in tree.nodes if nd.type == 'TEX_IMAGE'), None) or tree.nodes.new('ShaderNodeTexImage')
    node.image = img
    tree.links.new(node.outputs['Color'], shader.inputs['Base Color'])
    hnode = tree.nodes.new('ShaderNodeTexImage')
    hnode.image = himg
    bump = tree.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .22
    if 'Distance' in bump.inputs:
        bump.inputs['Distance'].default_value = .0005
    tree.links.new(hnode.outputs['Color'], bump.inputs['Height'])
    tree.links.new(bump.outputs['Normal'], shader.inputs['Normal'])
    shader.inputs['Metallic'].default_value = 0.0
    shader.inputs['Roughness'].default_value = .56
    mean = colour.reshape(-1, 3).mean(axis=0)
    mat.diffuse_color = (*(_lin(float(c)) for c in mean), 1)
    mat['generated_356'] = True


def brass(b):
    mat = b.material(BRASS)
    shader = _principled(mat)
    rgb = tuple(_lin(int('c9b48c'[i:i + 2], 16) / 255) for i in (0, 2, 4))
    shader.inputs['Base Color'].default_value = (*rgb, 1)
    shader.inputs['Metallic'].default_value = .85
    shader.inputs['Roughness'].default_value = .30
    mat.diffuse_color = (*rgb, 1)


def materials(b):
    finish = str(b.params.get('frame_finish_ref', 'oiled_ash'))
    srgb = WOOD_SRGB.get(finish, 'c8ad86')
    timber(b, wood_key(b.params), srgb, 356 if finish == 'oiled_ash' else 357, 30 if finish == 'oiled_ash' else 24)
    brass(b)


# ---------------------------------------------------------------- build
def fit_of(dims):
    ref = json.loads(CONTRACT.read_bytes())['calibration']
    return list(ref['fit_scale']), [r * v / 100 for r, v in zip(ref['fit_offset_relative'], dims)]


def build(n, b):
    import bpy
    w, d, h = b.dims
    p = b.params
    sh = float(p.get('seat_height_cm', 75.0))
    sd = float(p.get('seat_depth_cm', 38.0))
    plist, _ = parts(w, d, h, sh, sd)
    # Land exactly on the contract box (the feet's extreme points are computed analytically; this
    # removes the last fraction of a millimetre of rounding).
    lo = [min(v[k] for _, m, _ in plist for v in m.v) for k in range(3)]
    hi = [max(v[k] for _, m, _ in plist for v in m.v) for k in range(3)]
    tgt_lo, tgt_hi = (-w / 2, -d / 2, 0.0), (w / 2, d / 2, h)
    aff = [((tgt_hi[k] - tgt_lo[k]) / (hi[k] - lo[k]), tgt_lo[k] - lo[k] * (tgt_hi[k] - tgt_lo[k]) / (hi[k] - lo[k]))
           for k in range(3)]
    scale, shift = fit_of(b.dims)

    def to_m(q):
        return tuple(((q[k] * aff[k][0] + aff[k][1]) / 100 - shift[k]) / scale[k] for k in range(3))

    materials(b)
    keys = {'wood': wood_key(p), 'brass': BRASS}
    for name, m, mat in plist:
        ob = b.create(name, [to_m(v) for v in m.v], m.f, keys[mat], True, recalc=True)
        if m.uv is not None:
            me = ob.data
            # faces keyed by vertex set (normal recalculation may reverse a face's corner order)
            corner = {frozenset(f): dict(zip(f, uv)) for f, uv in zip(m.f, m.uv)}
            assert len(corner) == len(m.f) == len(me.polygons)
            layer = me.uv_layers.get(AUTHORED_UV) or me.uv_layers.new(name=AUTHORED_UV)
            for poly in me.polygons:
                cuv = corner[frozenset(poly.vertices)]
                for li in poly.loop_indices:
                    u, v = cuv[me.loops[li].vertex_index]
                    layer.data[li].uv = (u / 100, v / 100)
            me.update()
        try:
            ob.data.set_sharp_from_angle(angle=math.radians(40))
        except Exception:
            pass
    bpy.context.view_layer.update()
