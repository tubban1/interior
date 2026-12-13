"""玻璃楼梯栏板（立柱式夹具）：短梯段顺坡斜切钢化玻璃 + 平台段直玻璃、浅色橡木压顶扶手（开槽嵌玻璃，斜接转折，圆头收口）、缎面不锈钢玻璃夹座与方底板、黑色 EPDM 胶条。

A frameless glass stair balustrade, width W (X) x depth D (Y) x height H (Z), front = local -Y.
It is host-mounted on a short flight that arrives on a landing (a raised floor, mezzanine or
platform edge): the flight rises along +X from the lower floor (z = 0, the lowest base plate) and
the landing runs level to the +X end, where the top of the handrail is z = H.

Why a flight + landing and not one long rake: the contract box is 210 x 12 x 131 cm (H at most
146.72 cm). A real stair pitch of 30-35 degrees over the full 204 cm glass run would need a rise of
about 118-143 cm plus a guard of at least 86-90 cm, i.e. H of about 205-233 cm. Within the box a
single rake can only be about 10-12 degrees (a ramp). So the guard follows a real stair where the
stair actually is: n risers (2 at the default) on a Blondel tread (2r + g = 63 cm; default
r = 17.35 cm, g = 28.3 cm, pitch 31.5 degrees), then the landing.

Built the way such balustrades are built:

* Toughened glass panels, panel_thickness_cm thick, plumb vertical edges, 1.2 cm open joints.
  The flight panel is a raked parallelogram whose bottom edge runs 3 cm above the nosing line and
  whose top edge is parallel to the rail; the landing panels are rectangles 8.6 cm above the
  landing (bottom clearance under 10 cm). Glass: clear low-iron body with a clear coat and soft
  diagonal reflection streaks mapped once across the run (AUTHORED_UV), and polished 0.8 mm
  arrises in the green of float-glass edges (a second material on the edge faces).
* Identical round glass spigots (5 cm satin stainless): one per tread on the flight, each the
  same distance (0.32 g) behind its nosing so every spigot holds the glass at the same height, and
  two per landing panel. Each has a flat 9 x D cm, 1 cm base plate with four domed fixing screws,
  a turned body, two D-shaped clamp jaws gripping both glass faces through black EPDM strips, and
  a rubber setting block under the glass.
* A light-oak cap handrail (5.6 x 4.4 cm, flat sides under a half-oval grip, chamfered underside)
  routed with a slot that takes the glass top in a U-shaped EPDM glazing gasket, carried by the
  glass along its whole length. It is swept as one true-section profile along the stair line and
  the landing, with a mitred knee over the landing nosing (the knee sits in a glass joint). The
  slot runs out before each end and both ends are rounded over (pillow ends, about 1.8 cm), so
  there is no open channel or bare cut. Grain runs along the rail, folds round the profile and
  breaks at the mitre like a real joint (AUTHORED_UV), from an original procedural rift-oak image
  (one 30 cm period per 1024 px export tile = 34 px/cm) and a matching pore normal map.

Parts never share a face: every resting contact keeps a 0.04 mm air joint, and nothing passes
through anything else. Hard arrises carry real-scale bevels (glass 0.8 mm, plates 1.5 mm, rail
slot and chamfers 0.8 mm, jaw tops 2 mm chamfer).

Reproducible bytes: the bevels are applied in this module and the authored texture coordinates of
the rail and the panes are then written again from the final (bevelled) vertex positions only,
never kept from the bevel's interpolation, which can differ by one float bit between builds (see
regrain_rail / reglaze).

Parameters: width_cm sets the run (the landing length and the number of landing panels; the
flight keeps its real tread); depth_cm sets the base-plate depth (the plates are the full depth
envelope); height_cm sets the rise of the flight (2 or 3 risers of 13.5-19 cm) and the guard
height (H minus the rise, about 88-102 cm); the glass thickness follows panel_thickness_cm, and
the spigot slot and the rail slot follow it.

All lengths are centimetres in the finished frame and are mapped back through the contract
calibration; a last per-axis fit (hundredths of a millimetre, for bevel trimming of the extreme
corners) makes both the default fit and the calibrated fit used for edited parameters land exactly
on the contract box [-W/2, -D/2, 0] .. [W/2, D/2, H].
"""
import hashlib
import json
import math
from pathlib import Path

AUTHORED_UV = 'authored_m'
AIR = 0.004            # resting contacts: 0.04 mm air joint, never a shared plane

# ------------------------------------------------------------------ real-scale sizes (cm)
END_GAP = 3.5          # glass run stops this far inside each end of the box
PANEL_GAP = 1.2        # open joint between panels
PANEL_NOM = 55.0       # nominal landing panel width
MIN_PANEL = 24.0       # narrowest landing panel allowed before the centre joint
GUARD_NOM = 96.3       # rail top above the nosing line / landing at the default
RISER_NOM, RISER_MIN, RISER_MAX = 17.5, 13.5, 19.0
GOING_MIN, GOING_MAX, BLONDEL = 26.5, 32.0, 63.0
F_SPIG = 0.32          # spigot centre behind its tread nosing, fraction of the going
C_RAKE = 3.0           # flight glass bottom above the nosing line
SPIGOT_R = 2.5         # 50 mm spigot
JAW_H = 8.5            # clamp jaws above the slot floor
JAW_CH = 0.2           # chamfer on the jaw tops
BLOCK_T = 0.6          # setting block under the glass
BLOCK_X = 1.5          # half length of the setting block
GASKET = 0.2           # EPDM gasket thickness
PLATE_X = 9.0          # base plate length along the run
PLATE_T = 1.0          # base plate thickness
PLATE_BEVEL = 0.15
SPIGOT_INSET = (7.0, 14.0)   # spigot centre from a landing panel end (min, max)
SCREW_R = 0.62
SCREW_H = 0.32
SCREW_IN = 1.5         # screw centre from the plate edges
RAIL_W = 5.6
RAIL_H = 4.4
RAIL_SIDE = 2.0        # flat side height under the half-oval grip
RAIL_CH = 0.3          # underside chamfer
SLOT_D = 2.2           # routed slot depth
SLOT_RELIEF = 0.15     # shallow relief where the slot has run out (keeps the end n-gon clean)
REND = 1.8             # rounded-over rail ends
DOME_STEPS = 6
DOME_PHI = math.radians(72.0)
DOME_NC = 2.1          # rounding centre height in the rail section

OAK = 'stair_rail_light_oak'
OAK_SRGB = 'bc9561'
OAK_ROUGH = .46
OAK_TILE_CM = 30.0     # one 1024 px export tile = one texture period (34 px/cm)
STEEL = 'stair_rail_satin_stainless'
STEEL_SRGB = 'bdbbb4'
STEEL_ROUGH = .27
EPDM = 'stair_rail_black_epdm'
EPDM_SRGB = '222527'
GLASS = 'clear_glass'             # contract material slot 栏板 (proposed default)
GLASS_EDGE = 'clear_glass_edge'   # polished edges of the same panes
GLASS_BODY = (.050, .068, .066)
GLASS_SHEEN = (.80, .84, .83)
GLASS_ALPHA = .27
EDGE_TINT = (.10, .27, .20)
EDGE_ALPHA = .72
TEX_PX = 1024
TILE_DEFAULT = .25


# ------------------------------------------------------------------ helpers
def calibration(n, dims):
    scale, shift = [1., 1., 1.], [0., 0., 0.]
    try:
        ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
        scale = list(ref['fit_scale'])
        shift = [o * v / 100 for o, v in zip(ref['fit_offset_relative'], dims)]
    except (OSError, KeyError, ValueError):
        pass
    return scale, shift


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


def prism_xz(profile, y0, y1):
    """Closed prism: (x, z) profile extruded along Y from y0 to y1."""
    n = len(profile)
    verts = [(x, y, z) for y in (y0, y1) for x, z in profile]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return verts, faces


def lathe(profile, cx, cy, seg):
    """Turned solid from an (r, z) profile, bottom to top. A flat end with r = 0 becomes one n-gon,
    a curved end closes on a single pole vertex."""
    verts, faces, rings = [], [], []
    pts = list(profile)
    flat_bottom = pts[0][0] == 0 and abs(pts[1][1] - pts[0][1]) < 1e-9
    flat_top = pts[-1][0] == 0 and abs(pts[-2][1] - pts[-1][1]) < 1e-9
    body = pts[1 if flat_bottom else 0:len(pts) - (1 if flat_top else 0)]
    for r, z in body:
        if r == 0:
            rings.append([len(verts)])
            verts.append((cx, cy, z))
            continue
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            ring.append(len(verts))
            verts.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for j in range(seg):
            k = (j + 1) % seg
            f = [a[j % len(a)], a[k % len(a)], b[k % len(b)], b[j % len(b)]]
            f = list(dict.fromkeys(f))
            if len(f) >= 3:
                faces.append(tuple(f))
    if flat_bottom:
        faces.append(tuple(reversed(rings[0])))
    if flat_top:
        faces.append(tuple(rings[-1]))
    return verts, faces


def d_ring(R, g, sgn, n):
    """D-shaped section of one clamp jaw: arc of radius R beyond the chord |y| = g, side sgn."""
    a0 = math.asin(min(.999, g / R))
    return [(R * math.cos(a0 + (math.pi - 2 * a0) * i / n), sgn * R * math.sin(a0 + (math.pi - 2 * a0) * i / n))
            for i in range(n + 1)]


def stack(rings_xy, zs, cx):
    """Closed solid from equal-count planar rings (x, y) at heights zs, capped by n-gons."""
    m = len(rings_xy[0])
    verts = [(cx + x, y, z) for ring, z in zip(rings_xy, zs) for x, y in ring]
    faces = []
    for r in range(len(zs) - 1):
        for i in range(m):
            k = (i + 1) % m
            faces.append((r * m + i, r * m + k, (r + 1) * m + k, (r + 1) * m + i))
    faces.append(tuple(reversed(range(m))))
    faces.append(tuple(range((len(zs) - 1) * m, len(zs) * m)))
    return verts, faces


def _crown():
    a = RAIL_W / 2
    ry = RAIL_H - RAIL_SIDE
    return [(a * math.cos(math.pi * i / 16), RAIL_SIDE + ry * math.sin(math.pi * i / 16)) for i in range(17)]


def rail_profile(t):
    """Cap-rail section (y, n = normal offset above the rail underside), with the glazing slot."""
    a = RAIL_W / 2
    g = t / 2 + GASKET + 2 * AIR
    p = [(-a + RAIL_CH, 0.0), (-g, 0.0), (-g, SLOT_D), (g, SLOT_D), (g, 0.0), (a - RAIL_CH, 0.0), (a, RAIL_CH)]
    p += _crown()                              # (a, RAIL_SIDE) .. over the crown .. (-a, RAIL_SIDE)
    p.append((-a, RAIL_CH))
    return p


def solid_profile(t):
    """Same point count as rail_profile, slot run out (a shallow relief keeps the points distinct)."""
    a = RAIL_W / 2
    g = t / 2 + GASKET + 2 * AIR
    p = [(-a + RAIL_CH, 0.0), (-g, 0.0), (-g / 3, SLOT_RELIEF), (g / 3, SLOT_RELIEF), (g, 0.0), (a - RAIL_CH, 0.0),
         (a, RAIL_CH)]
    p += _crown()
    p.append((-a, RAIL_CH))
    return p


# ------------------------------------------------------------------ layout (cm)
def layout(w, d, h, t):
    raw = h - GUARD_NOM
    nr = max(2, int(math.floor(raw / RISER_NOM + .5)))
    r = min(RISER_MAX, max(RISER_MIN, raw / nr))
    G = h - nr * r
    g = min(GOING_MAX, max(GOING_MIN, BLONDEL - 2 * r))
    s = r / g
    th = math.atan(s)
    c = math.cos(th)
    x0g, x1g = -w / 2 + END_GAP, w / 2 - END_GAP
    xp0 = x0g                                  # nosing line meets the lower floor here
    zl = nr * r                                # landing level
    xn = xp0 + nr * g                          # landing nosing
    zp = lambda x: (x - xp0) * s               # nosing (pitch) line
    zur = lambda x: zp(x) + G - RAIL_H / c     # rail underside over the flight
    zul = zl + G - RAIL_H                      # rail underside over the landing
    knee = lambda nn: xn + (RAIL_H - nn) * (1 / c - 1) / s   # knee x of the offset-nn line
    ngt = SLOT_D - GASKET - 2 * AIR            # glass top, as a normal offset in the rail
    xkg = knee(ngt)
    hg = PANEL_GAP / 2

    def split(a, b):
        k = max(1, int(math.floor((b - a) / PANEL_NOM + .5)))
        pw = (b - a - (k - 1) * PANEL_GAP) / k
        return [(a + i * (pw + PANEL_GAP), a + i * (pw + PANEL_GAP) + pw, 'landing') for i in range(k)]

    panels = [(x0g, xkg - hg, 'flight')]
    ls = xkg + hg
    if -hg - ls >= MIN_PANEL:                  # a joint on the centre line
        panels += [(ls, -hg, 'landing')] + split(hg, x1g)
    else:
        panels += split(ls, x1g)
    c_land = C_RAKE + F_SPIG * r

    def zgb(x, kind):
        return zp(x) + C_RAKE if kind == 'flight' else zl + c_land

    def zgt(x, kind):
        return zur(x) + ngt / c if kind == 'flight' else zul + ngt

    spigots = [(xp0 + (k + F_SPIG) * g, k * r, 'flight') for k in range(nr)]
    for a, b, kind in panels[1:]:
        inset = min(SPIGOT_INSET[1], max(SPIGOT_INSET[0], .2 * (b - a)))
        spigots += [(a + inset, zl, kind), (b - inset, zl, kind)]
    L = dict(w=w, d=d, h=h, t=t, G=G, nr=nr, r=r, g=g, s=s, th=th, c=c, tq=math.tan(th / 2), x0g=x0g, x1g=x1g,
             xp0=xp0, zl=zl, xn=xn, xku=knee(0.0), xkg=xkg, zul=zul, panels=panels, spigots=spigots)
    L['zp'], L['zur'], L['zgb'], L['zgt'] = zp, zur, zgb, zgt
    L['kind_at'] = lambda x: 'flight' if x < xkg else 'landing'
    return L


def rail_point(L, x, seg, y, nn, knee=False):
    """A profile point (y, nn) at a station on the swept rail path (seg 0 = flight, 1 = landing)."""
    if knee:
        return (L['xku'] - nn * L['tq'], y, L['zul'] + nn)
    if seg == 0:
        return (x, y, L['zur'](x) + nn / L['c'])
    return (x, y, L['zul'] + nn)


def sweep(L, stations):
    """Closed solid swept through stations; each station = dict(x, seg, prof, knee, sc, ex, out).
    Returns verts, faces and, per face, the segment its grain belongs to (None for end faces)."""
    verts, rows = [], []
    c, sn = L['c'], math.sin(L['th'])
    for st in stations:
        sc, ex = st.get('sc', 1.0), st.get('ex', 0.0)
        if st.get('out') == 'left':
            dx, dz = -c * ex, -sn * ex
        elif st.get('out') == 'right':
            dx, dz = ex, 0.0
        else:
            dx = dz = 0.0
        row = []
        for y, nn in st['prof']:
            px, py, pz = rail_point(L, st['x'], st['seg'], y * sc, DOME_NC + (nn - DOME_NC) * sc, st.get('knee', False))
            row.append(len(verts))
            verts.append((px + dx, py, pz + dz))
        rows.append(row)
    n = len(stations[0]['prof'])
    faces, fseg = [], []
    for i in range(len(rows) - 1):
        seg = stations[i]['seg'] if not stations[i].get('knee') else stations[i + 1]['seg']
        for j in range(n):
            k = (j + 1) % n
            faces.append((rows[i][j], rows[i][k], rows[i + 1][k], rows[i + 1][j]))
            fseg.append((seg, j))
    faces.append(tuple(reversed(rows[0])))
    fseg.append(None)
    faces.append(tuple(rows[-1]))
    fseg.append(None)
    return verts, faces, fseg


def parts(w, d, h, t):
    """Every part: dict(name, verts (cm), faces, mats, kind, bevel spec ...)."""
    L = layout(w, d, h, t)
    zgb, zgt = L['zgb'], L['zgt']
    out = []

    # glass panels
    for i, (a, b, kind) in enumerate(L['panels']):
        prof = [(a, zgb(a, kind)), (b, zgb(b, kind)), (b, zgt(b, kind)), (a, zgt(a, kind))]
        v, f = prism_xz(prof, -t / 2, t / 2)
        out.append(dict(name=f'toughened_glass_panel.{i}', verts=v, faces=f, mats=[GLASS, GLASS_EDGE],
                        kind='glass', bevel=(0.08, 1, 30, 1)))

    # oak cap rail: slot from just outside the glass run, run out and rounded over at both ends
    slot, solid = rail_profile(t), solid_profile(t)
    x0g, x1g = L['x0g'], L['x1g']
    xcl = -w / 2 + REND * math.sin(DOME_PHI) * L['c']
    xcr = w / 2 - REND * math.sin(DOME_PHI)
    st = []
    for k in range(DOME_STEPS, 0, -1):
        ph = DOME_PHI * k / DOME_STEPS
        st.append(dict(x=xcl, seg=0, prof=solid, sc=math.cos(ph), ex=REND * math.sin(ph), out='left'))
    st += [dict(x=xcl, seg=0, prof=solid), dict(x=x0g - 1.0, seg=0, prof=solid), dict(x=x0g - .5, seg=0, prof=slot),
           dict(x=L['xku'], seg=None, prof=slot, knee=True),
           dict(x=x1g + .5, seg=1, prof=slot), dict(x=x1g + 1.0, seg=1, prof=solid), dict(x=xcr, seg=1, prof=solid)]
    for k in range(1, DOME_STEPS + 1):
        ph = DOME_PHI * k / DOME_STEPS
        st.append(dict(x=xcr, seg=1, prof=solid, sc=math.cos(ph), ex=REND * math.sin(ph), out='right'))
    v, f, fseg = sweep(L, st)
    out.append(dict(name='oak_cap_handrail', verts=v, faces=f, mats=[OAK], kind='rail', bevel=(0.08, 2, 40, -1),
                    profile=slot, fseg=fseg, shade=16.0, stations=st))

    # glazing gasket in the slot, swept the same way
    ao, ai = t / 2 + GASKET + AIR, t / 2 + AIR
    ztop, zin, zbot = SLOT_D - AIR, SLOT_D - AIR - GASKET, SLOT_D - 1.8
    u = [(-ao, zbot), (-ai, zbot), (-ai, zin), (ai, zin), (ai, zbot), (ao, zbot), (ao, ztop - .15), (ao - .15, ztop),
         (-ao + .15, ztop), (-ao, ztop - .15)]
    v, f, _ = sweep(L, [dict(x=x0g - .4, seg=0, prof=u), dict(x=L['xku'], seg=None, prof=u, knee=True),
                        dict(x=x1g + .4, seg=1, prof=u)])
    out.append(dict(name='rail_glazing_gasket', verts=v, faces=f, mats=[EPDM], kind='plain', bevel=None))

    # spigots: flat base plate, screws, turned body, two jaws, gaskets, setting block
    g = t / 2 + GASKET + 2 * AIR
    R = SPIGOT_R
    for k, (xc, seat, kind) in enumerate(L['spigots']):
        lo_x, hi_x = xc - PLATE_X / 2, xc + PLATE_X / 2
        ptop = seat + PLATE_T
        v, f = prism_xz([(lo_x, seat), (hi_x, seat), (hi_x, ptop), (lo_x, ptop)], -d / 2, d / 2)
        out.append(dict(name=f'base_plate.{k}', verts=v, faces=f, mats=[STEEL], kind='plain',
                        bevel=(PLATE_BEVEL, 2, 30, -1)))
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy = xc + sx * (PLATE_X / 2 - SCREW_IN), sy * (d / 2 - SCREW_IN)
                z0 = ptop + AIR
                prof = [(0.0, z0), (SCREW_R, z0), (SCREW_R, z0 + .08)]
                prof += [(SCREW_R * math.cos(math.pi / 2 * j / 4), z0 + .08 + (SCREW_H - .08) * math.sin(math.pi / 2 * j / 4))
                         for j in range(1, 4)]
                prof.append((0.0, z0 + SCREW_H))
                v, f = lathe(prof, cx, cy, 16)
                out.append(dict(name=f'domed_fixing_screw.{k}.{sx:+d}{sy:+d}', verts=v, faces=f, mats=[STEEL],
                                kind='plain', bevel=None))
        zf = zgb(xc - BLOCK_X, kind) - BLOCK_T             # slot floor
        z0 = ptop + AIR
        prof = [(0.0, z0), (R - .15, z0), (R, z0 + .15), (R, zf), (0.0, zf)]
        v, f = lathe(prof, xc, 0.0, 32)
        out.append(dict(name=f'spigot_body.{k}', verts=v, faces=f, mats=[STEEL], kind='plain', bevel=None))
        zj = zf + JAW_H
        for sgn, tag in ((-1, 'front'), (1, 'rear')):
            outer = d_ring(R, g, sgn, 12)
            inner = d_ring(R - JAW_CH, g + JAW_CH, sgn, 12)
            v, f = stack([outer, outer, inner], [zf + AIR, zj - JAW_CH, zj], xc)
            out.append(dict(name=f'spigot_clamp_jaw.{k}.{tag}', verts=v, faces=f, mats=[STEEL], kind='plain', bevel=None))
            half = math.sqrt(R * R - g * g) - .03
            y0, y1 = sorted((sgn * (t / 2 + AIR), sgn * (t / 2 + AIR + GASKET)))
            v, f = prism_xz([(xc - half, zf + 2 * AIR), (xc + half, zf + 2 * AIR), (xc + half, zj - .25),
                             (xc - half, zj - .25)], y0, y1)
            out.append(dict(name=f'spigot_gasket.{k}.{tag}', verts=v, faces=f, mats=[EPDM], kind='plain', bevel=None))
        a, b = xc - BLOCK_X, xc + BLOCK_X
        v, f = prism_xz([(a, zf + 2 * AIR), (b, zf + 2 * AIR), (b, zgb(b, kind) - AIR), (a, zgb(a, kind) - AIR)],
                        -(t / 2 - .1), t / 2 - .1)
        out.append(dict(name=f'setting_block.{k}', verts=v, faces=f, mats=[EPDM], kind='plain', bevel=None))
    return out, L


# ------------------------------------------------------------------ textures
def oak_block(seed=401, n=TEX_PX, rings=64):
    """One periodic n x n period of rift-sawn light oak: linear colour and relief (m).
    Columns run along the grain (U), rows across it (V)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    tau = 2 * math.pi
    c = (np.arange(n, dtype=np.float64) + .5) / n
    U, V = np.meshgrid(c, c)
    ph = rng.uniform(0, tau, 12)
    wander = (.0060 * np.sin(tau * (U + .25 * np.sin(tau * V + ph[0])) + ph[1])
              + .0025 * np.sin(tau * (2 * U + V) + ph[2]) + .0010 * np.sin(tau * (5 * U - 3 * V) + ph[3]))
    width = rng.lognormal(0, .38, rings)
    width /= width.sum()
    start = np.concatenate([[0], np.cumsum(width)[:-1]])
    late_dark = rng.uniform(.6, 1.1, rings)
    q = np.mod(V + wander, 1.0)
    idx = np.clip(np.searchsorted(start, q.ravel(), side='right') - 1, 0, rings - 1).reshape(q.shape)
    into = (q - start[idx]) / width[idx]
    early = np.exp(-into / .22) * late_dark[idx]
    late = np.exp(-(1 - into) / .12) * .45

    def streaks(prob, length):
        hit = (rng.random((n, n)) < prob).astype(np.float64)
        run = np.zeros_like(hit)
        for k in range(length):
            run += np.roll(hit, k, axis=1)
        return np.minimum(run, 1.0)
    pores = np.minimum(streaks(.0010 + .018 * np.minimum(early, 1), 14)
                       + .6 * streaks(.0003 + .004 * np.minimum(early, 1), 36), 1.3)
    m = 16
    coarse = rng.standard_normal((n, n // m))
    tt = np.arange(m) / m
    tt = tt * tt * (3 - 2 * tt)
    fibre = np.repeat(coarse, m, axis=1)
    fibre = fibre + (np.repeat(np.roll(coarse, -1, axis=1), m, axis=1) - fibre) * np.tile(tt, n // m)[None, :]
    fibre = (fibre + np.roll(fibre, 1, axis=0)) * .5
    # medullary rays of rift oak: short, slightly lighter flecks across the grain
    rays = streaks(.00030, 7) * (rng.random((n, n)) < .5)
    # broader colour bands that follow the rings (heartwood streaks), so the grain still reads
    # at catalogue distance and not only at 45 cm
    tone = (.070 * np.sin(tau * q + ph[4]) + .055 * np.sin(tau * 4 * q + ph[5]) + .035 * np.sin(tau * 9 * q + ph[7])
            + .012 * np.sin(tau * U + ph[6]))
    shade = 1 - .62 * early - .24 * late - .42 * pores + .03 * fibre + .06 * rays + tone
    shade = np.maximum(shade / shade.mean(), .42)     # deepest pores stay brown, never black
    tint = np.array(_lin(OAK_SRGB))
    dark = np.clip(1 - shade, -.3, 1)[:, :, None]
    col = tint[None, None, :] * shade[:, :, None] * (1 + dark * np.array([.05, -.03, -.40])[None, None, :])
    relief = -(14e-6 * np.minimum(early, 1) + 30e-6 * pores)
    return np.clip(col, 0, 1), relief


def sheen_image(px=TEX_PX):
    """Glass colour (linear): low-iron body plus a soft reflection band. The whole glass run is
    mapped onto the central half of the tile (0.25..0.75), which the export's seamless cross-fade
    leaves untouched; outside it the pattern is edge-extended. s runs along the run, t up the pane."""
    import numpy as np
    c = (np.arange(px, dtype=np.float32) + .5) / px
    s = np.clip((c - .25) / .5, 0, 1)[None, :]
    t = np.clip((c - .25) / .5, 0, 1)[:, None]
    X, Z = s * 204.0, t * 85.0
    q = .62 * X + .78 * Z
    g = lambda c, wd: np.exp(-((q - c) / wd) ** 2)
    sheen = (.14 * g(96, 22) + .10 * g(40, 14) + .05 * t
             + .80 * g(113, 2.4) + .45 * g(104.5, 1.2)
             + .60 * g(46, 2.0) + .32 * g(52.5, 1.0)
             + .55 * g(160, 2.2) + .28 * g(166, 1.0))
    sheen = np.clip(sheen, 0, 1)
    body = np.array(GLASS_BODY, np.float32)[None, None, :]
    lift = np.array(GLASS_SHEEN, np.float32)[None, None, :]
    return body + lift * sheen[:, :, None]


def _principled(mat):
    return next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')


def _put(p, key, value):
    if key in p.inputs:
        p.inputs[key].default_value = value


def _image(name, rgb, data=False):
    import bpy
    import numpy as np
    img = bpy.data.images.get(name)
    if img is not None:
        bpy.data.images.remove(img)
    h, w = rgb.shape[:2]
    tex = np.ones((h, w, 4), np.float32)
    tex[:, :, :3] = rgb
    img = bpy.data.images.new(name, width=w, height=h, alpha=False, is_data=data)
    if data:
        img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    return img


def _plain(name, srgb, rough, metallic):
    import bpy
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    p = _principled(mat)
    tint = _lin(srgb)
    _put(p, 'Base Color', (*tint, 1)); _put(p, 'Metallic', metallic); _put(p, 'Roughness', rough)
    for key in ('Coat Weight', 'Sheen Weight', 'Transmission Weight', 'Emission Strength'):
        _put(p, key, 0.0)
    mat.diffuse_color = (*tint, 1)
    return mat


def make_materials():
    import bpy
    import numpy as np
    if bpy.data.materials.get(STEEL) is None:
        steel = _plain(STEEL, STEEL_SRGB, STEEL_ROUGH, 1.0)
        _put(_principled(steel), 'Specular IOR Level', .5)
    if bpy.data.materials.get(EPDM) is None:
        _plain(EPDM, EPDM_SRGB, .72, 0.0)
    if bpy.data.materials.get(OAK) is None:
        mat = _plain(OAK, OAK_SRGB, OAK_ROUGH, 0.0)
        col, relief = oak_block()
        n = col.shape[0]
        nt = mat.node_tree
        p = _principled(mat)
        node = nt.nodes.new('ShaderNodeTexImage')
        node.image = _image('Texture_' + OAK, _to_srgb(col))
        node.extension = 'REPEAT'
        nt.links.new(node.outputs['Color'], p.inputs['Base Color'])
        dx = OAK_TILE_CM / 100 / n
        su = (np.roll(relief, -1, axis=1) - np.roll(relief, 1, axis=1)) / (2 * dx)
        sv = (np.roll(relief, -1, axis=0) - np.roll(relief, 1, axis=0)) / (2 * dx)
        nrm = np.stack([-su, -sv, np.ones_like(su)], axis=2)
        nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
        nnode = nt.nodes.new('ShaderNodeTexImage')
        nnode.image = _image('Relief_' + OAK, nrm * .5 + .5, data=True)
        nnode.extension = 'REPEAT'
        nmap = nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(nnode.outputs['Color'], nmap.inputs['Color'])
        nt.links.new(nmap.outputs['Normal'], p.inputs['Normal'])
        mean = [float(v) for v in col.reshape(-1, 3).mean(0)]
        mat.diffuse_color = (*mean, 1)
    # Glass without a transmission lobe (the web viewer drops transmissive panes seen through
    # another one): a dark low-iron body at low alpha, a clear coat, and green polished edges.
    for key, tint, alpha, rough in ((GLASS, GLASS_BODY, GLASS_ALPHA, .015), (GLASS_EDGE, EDGE_TINT, EDGE_ALPHA, .08)):
        if bpy.data.materials.get(key) is not None:
            continue
        mat = bpy.data.materials.new(key)
        mat.use_nodes = True
        p = _principled(mat)
        _put(p, 'Base Color', (*tint, 1)); _put(p, 'Metallic', 0.0); _put(p, 'Roughness', rough)
        _put(p, 'Transmission Weight', 0.0); _put(p, 'IOR', 1.52); _put(p, 'Specular IOR Level', 1.0)
        _put(p, 'Alpha', alpha)
        if key == GLASS:
            _put(p, 'Coat Weight', 1.0); _put(p, 'Coat Roughness', .02); _put(p, 'Coat IOR', 1.52)
            node = mat.node_tree.nodes.new('ShaderNodeTexImage')
            node.image = _image('Texture_' + GLASS, _to_srgb(sheen_image()))
            node.extension = 'EXTEND'
            mat.node_tree.links.new(node.outputs['Color'], p.inputs['Base Color'])
        mat.diffuse_color = (*tint, alpha)
        if hasattr(mat, 'surface_render_method'):
            mat.surface_render_method = 'BLENDED'
        mat.use_backface_culling = False


def export_tile(mat):
    try:
        from interior_engine.export import gltf_materials
        return float(gltf_materials.tile_size_m(mat))
    except Exception:
        return TILE_DEFAULT


def export_offset(obname):
    h = hashlib.sha256(f'{obname}:0'.encode('utf-8')).digest()
    return h[0] / 255 * 2, h[1] / 255 * 2


# ------------------------------------------------------------------ texture coordinates
def glass_uv(me, to_cm, L, tile, shift):
    """Whole glass run mapped once onto the central half of the export tile."""
    layer = me.uv_layers.get(AUTHORED_UV) or me.uv_layers.new(name=AUTHORED_UV)
    run = L['x1g'] - L['x0g']
    for poly in me.polygons:
        kind = L['kind_at'](_poly_x(me, poly, to_cm))
        for li in poly.loop_indices:
            x, y, z = to_cm(me.vertices[me.loops[li].vertex_index].co)
            lo, hi = L['zgb'](x, kind), L['zgt'](x, kind)
            s = min(1., max(0., (x - L['x0g']) / run))
            t = min(1., max(0., (z - lo) / (hi - lo)))
            U, V = .25 + .5 * s, .25 + .5 * t
            layer.data[li].uv = ((U - shift[0]) * tile, (V - shift[1]) * tile)


def _poly_x(me, poly, to_cm):
    """Mean x (cm) of a polygon: decides which panel (flight or landing) it belongs to."""
    xs = [to_cm(me.vertices[i].co)[0] for i in poly.vertices]
    return sum(xs) / len(xs)


def rail_uv(me, part, L, tile):
    """Grain along the rail (true length along the stair line, then the landing), folded round the
    section perimeter; it breaks at the mitre like a real joint. Authored before any bevel."""
    layer = me.uv_layers.get(AUTHORED_UV) or me.uv_layers.new(name=AUTHORED_UV)
    prof = part['profile']
    n = len(prof)
    per = [0.0]
    for i in range(n):
        a, b = prof[i], prof[(i + 1) % n]
        per.append(per[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    k = tile / (OAK_TILE_CM / 100)
    c = L['c']
    x_ref = -L['w'] / 2
    u_knee = (L['xku'] - x_ref) / c
    verts = part['verts']
    for fi, poly in enumerate(me.polygons):
        tag = part['fseg'][fi]
        f = part['faces'][fi]
        if tag is None:
            for li in poly.loop_indices:
                _, y, z = verts[me.loops[li].vertex_index]
                layer.data[li].uv = (y / 100 * k, z / 100 * k)
            continue
        seg, j = tag
        pos = {f[0]: j, f[1]: j + 1, f[2]: j + 1, f[3]: j}
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            x = verts[vi][0]
            u = (x - x_ref) / c if seg == 0 else u_knee + (x - L['xku'])
            layer.data[li].uv = (u / 100 * k, per[pos[vi]] / 100 * k)


# ------------------------------------------------------------------ face data from final positions
# Byte-reproducibility (release gate): the BEVEL modifier interpolates the authored UVs at its new
# vertices and averages them at its corner patches, and that average is not bit-stable: two builds
# of the same source exported one rail TEXCOORD_0 float 1 ulp apart (mesh oak_cap_handrail, near
# the slot run-out rows). The bevelled positions themselves are bit-stable. So after the bevel has
# been applied, every exported texture coordinate of the rail and the panes is written again as a
# pure function of the final vertex positions (and of the face's own orientation); nothing that the
# bevel interpolated is kept. The mapping is the same one authored before the bevel (look check:
# the largest change is printed in build.log), now evaluated exactly on the bevel faces as well.

def _rail_rows(L, stations, seg):
    """(x of the row, base profile, scale) of every straight/dome station of one rail segment,
    sorted along x. The knee row is left out: on both sides of it the section is the full slot."""
    c = L['c']
    rows = []
    for st in stations:
        if st.get('knee') or st['seg'] != seg:
            continue
        ex = st.get('ex', 0.0)
        x = st['x'] - c * ex if st.get('out') == 'left' else st['x'] + ex if st.get('out') == 'right' else st['x']
        rows.append((x, st['prof'], st.get('sc', 1.0)))
    rows.sort(key=lambda r: r[0])
    return rows


def _local_section(rows, x):
    """Base (unscaled) profile and dome scale of the swept surface at x: rows are joined by straight
    quads, so between two rows both are linear in x (the dome rows share one profile, the slot
    run-out rows share one scale)."""
    if x <= rows[0][0]:
        return rows[0][1], rows[0][2]
    if x >= rows[-1][0]:
        return rows[-1][1], rows[-1][2]
    i = 0
    while rows[i + 1][0] < x:
        i += 1
    (xa, pa, sa), (xb, pb, sb) = rows[i], rows[i + 1]
    f = (x - xa) / (xb - xa)
    if pa is pb:
        return pa, sa + (sb - sa) * f
    return [(ya + (yb - ya) * f, na + (nb - na) * f) for (ya, na), (yb, nb) in zip(pa, pb)], sa + (sb - sa) * f


def _profile_arc(prof, per, y, nn):
    """Perimeter coordinate (cm, on the slot profile's perimeter scale, as authored) of the point
    of the closed section polyline nearest to (y, nn). Ties keep the first segment, so the result
    is a pure function of the coordinates."""
    n = len(prof)
    best = None
    for j in range(n):
        (y0, n0), (y1, n1) = prof[j], prof[(j + 1) % n]
        dy, dn = y1 - y0, n1 - n0
        ll = dy * dy + dn * dn
        t = 0.0 if ll <= 0 else max(0.0, min(1.0, ((y - y0) * dy + (nn - n0) * dn) / ll))
        dist = (y0 + t * dy - y) ** 2 + (n0 + t * dn - nn) ** 2
        if best is None or dist < best[0]:
            best = (dist, per[j] + t * (per[j + 1] - per[j]))
    return best[1]


def _uv_report(me, layer, old, tile, keep=None):
    """Look check and degeneracy check of a re-authored layer: largest change from the bevel's
    interpolated value (export-texture pixels), corners moved by more than half a pixel, and
    triangles (as the exporter splits the faces) with zero UV area."""
    px = TEX_PX / tile
    drift, moved = 0.0, 0
    for li, (u0, v0) in enumerate(old):
        if keep is not None and li not in keep:
            continue
        u1, v1 = layer.data[li].uv
        dd = max(abs(u1 - u0), abs(v1 - v0)) * px
        drift = max(drift, dd)
        moved += dd > .5
    me.calc_loop_triangles()
    flat = 0
    for tri in me.loop_triangles:
        (a, b, c) = [layer.data[li].uv for li in tri.loops]
        area = abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) * px * px
        flat += area < 1e-6
    return drift, moved, flat, len(me.loop_triangles)


def regrain_rail(me, to_cm, L, part, tile):
    """Grain of the bevelled (final) cap rail from vertex positions only; same mapping as rail_uv.

    U: true length along the stair line on the flight side of the mitre, then along the landing
    (from the vertex x, as authored). V: position round the section, read as the nearest point of
    the rail's own section at that x (slot, solid run-out, or the scaled pillow-end section) and
    measured on the slot profile's perimeter, as authored per profile point. End caps: the same
    flat (y, z) projection as authored. A face across the hidden V seam (underside chamfer corner)
    is unwrapped to the side most of its corners lie on."""
    layer = me.uv_layers.get(AUTHORED_UV) or me.uv_layers.new(name=AUTHORED_UV)
    old = [tuple(d.uv) for d in layer.data]
    prof = part['profile']
    n = len(prof)
    per = [0.0]
    for i in range(n):
        a, b = prof[i], prof[(i + 1) % n]
        per.append(per[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total = per[-1]
    k = tile / (OAK_TILE_CM / 100)
    c, tq, xku, zul, zur = L['c'], L['tq'], L['xku'], L['zul'], L['zur']
    x_ref = -L['w'] / 2
    u_knee = (xku - x_ref) / c
    rows = {s: _rail_rows(L, part['stations'], s) for s in (0, 1)}
    co = [to_cm(v.co) for v in me.vertices]
    half = L['w'] / 2
    cache = {}

    def coords(vi, seg):
        key = (vi, seg)
        if key not in cache:
            x, y, z = co[vi]
            if seg == 0:
                nn, u = (z - zur(x)) * c, (x - x_ref) / c
            else:
                nn, u = z - zul, u_knee + (x - xku)
            base, sc = _local_section(rows[seg], x)
            v = _profile_arc(base, per, y / sc, DOME_NC + (nn - DOME_NC) / sc)
            cache[key] = (u, v)
        return cache[key]

    for poly in me.polygons:
        lis = list(poly.loop_indices)
        vids = [me.loops[li].vertex_index for li in lis]
        xs = [co[vi][0] for vi in vids]
        if all(abs(x + half) < 1e-3 for x in xs) or all(abs(x - half) < 1e-3 for x in xs):
            for li, vi in zip(lis, vids):          # rounded-over end: flat cap
                layer.data[li].uv = (co[vi][1] / 100 * k, co[vi][2] / 100 * k)
            continue
        cx = sum(xs) / len(xs)
        cz = sum(co[vi][2] for vi in vids) / len(vids)
        seg = 0 if cx + (cz - zul) * tq < xku else 1   # side of the mitre plane
        uv = [coords(vi, seg) for vi in vids]
        vs = [q[1] for q in uv]
        if max(vs) - min(vs) > total / 2:
            # Corners lying on the seam itself (0 or total) do not vote; with no vote the face takes
            # the start of the wrap (the underside), as the authored face j = 0 did.
            votes = [v < total / 2 for v in vs if 1e-6 < v < total - 1e-6]
            if 2 * sum(votes) >= len(votes):
                uv = [(u, v - total if v >= total / 2 else v) for u, v in uv]
            else:
                uv = [(u, v + total if v < total / 2 else v) for u, v in uv]
        for li, (u, v) in zip(lis, uv):
            layer.data[li].uv = (u / 100 * k, v / 100 * k)
    me.update()
    return _uv_report(me, layer, old, tile)


def reglaze(me, to_cm, L, tile, shift):
    """Panes after the bevel: material index from the face normal (broad faces glass, the rest the
    green edge), glass faces the run mapped once (glass_uv, already a function of position), edge
    faces (flat colour) a plain metre projection on the two axes the face does not look along, so
    none of them has a zero-area UV triangle."""
    layer = me.uv_layers.get(AUTHORED_UV) or me.uv_layers.new(name=AUTHORED_UV)
    old = [tuple(d.uv) for d in layer.data]
    idx = [0 if abs(p.normal[1]) > .9 else 1 for p in me.polygons]
    me.polygons.foreach_set('material_index', idx)
    run = L['x1g'] - L['x0g']
    for poly, mi in zip(me.polygons, idx):
        if mi == 0:
            kind = L['kind_at'](_poly_x(me, poly, to_cm))
        axis = max(range(3), key=lambda q: abs(poly.normal[q]))
        a, b = [q for q in range(3) if q != axis]
        for li in poly.loop_indices:
            p = to_cm(me.vertices[me.loops[li].vertex_index].co)
            if mi == 0:
                lo, hi = L['zgb'](p[0], kind), L['zgt'](p[0], kind)
                s = min(1., max(0., (p[0] - L['x0g']) / run))
                t = min(1., max(0., (p[2] - lo) / (hi - lo)))
                layer.data[li].uv = ((.25 + .5 * s - shift[0]) * tile, (.25 + .5 * t - shift[1]) * tile)
            else:
                layer.data[li].uv = (p[a] / 100, p[b] / 100)
    me.update()
    keep = {li for poly, mi in zip(me.polygons, idx) if mi == 0 for li in poly.loop_indices}
    return _uv_report(me, layer, old, tile, keep)


# ------------------------------------------------------------------ build
def _bevel_and_shade(ob, bevel, scale, limit_deg=35.0):
    import bpy
    import bmesh
    if bevel:
        width, segments, angle, material = bevel
        mod = ob.modifiers.new('eased_arris', 'BEVEL')
        mod.width = width / 100 / max(scale)
        mod.segments = segments
        mod.limit_method = 'ANGLE'
        mod.angle_limit = math.radians(angle)
        mod.use_clamp_overlap = True
        mod.material = material
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(graph), depsgraph=graph, preserve_all_data_layers=True)
        ob.modifiers.clear()
        old = ob.data
        ob.data = mesh
        mesh.name = old.name
        bpy.data.meshes.remove(old)
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    lim = math.radians(limit_deg)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) != 2 or e.calc_face_angle(math.pi) > lim)
    bm.to_mesh(me)
    bm.free()
    me.update()


def build(n, b):
    import bpy
    w, d, h = [float(v) for v in b.dims]
    t = float(b.params.get('panel_thickness_cm', 1.3))
    scale, shift = calibration(n, (w, d, h))
    to_m = lambda q: tuple((q[k] / 100 - shift[k]) / scale[k] for k in range(3))
    to_cm = lambda co: tuple((co[k] * scale[k] + shift[k]) * 100 for k in range(3))
    make_materials()
    plist, L = parts(w, d, h, t)
    for part in plist:
        ob = b.create(part['name'], [to_m(v) for v in part['verts']], part['faces'], part['mats'][0], recalc=True)
        me = ob.data
        for extra in part['mats'][1:]:
            me.materials.append(bpy.data.materials[extra])
        if part['kind'] == 'glass':
            idx = [0 if abs(p.normal[1]) > .9 else 1 for p in me.polygons]
            me.polygons.foreach_set('material_index', idx)
            me.update()
            glass_uv(me, to_cm, L, export_tile(bpy.data.materials[GLASS]), export_offset(ob.name))
        elif part['kind'] == 'rail':
            rail_uv(me, part, L, export_tile(bpy.data.materials[OAK]))
        _bevel_and_shade(ob, part['bevel'], scale, part.get('shade', 35.0))
        # Bevel applied: rewrite the exported face data from the final positions (reproducibility).
        if part['kind'] == 'glass':
            rep = reglaze(ob.data, to_cm, L, export_tile(bpy.data.materials[GLASS]), export_offset(ob.name))
        elif part['kind'] == 'rail':
            rep = regrain_rail(ob.data, to_cm, L, part, export_tile(bpy.data.materials[OAK]))
        else:
            continue
        print(f'INT-B-401 {ob.name}: UVs re-authored after bevel from final positions; max change '
              f'{rep[0]:.4f} px, {rep[1]} corners > 0.5 px, {rep[2]} zero-area UV triangles of {rep[3]}')
    # Final per-axis fit onto the contract box (bevels trim the extreme corners by < 0.1 mm).
    box_lo, box_hi = (-w / 2, -d / 2, 0.0), (w / 2, d / 2, h)
    lo, hi = [math.inf] * 3, [-math.inf] * 3
    for ob in b.objects:
        for v in ob.data.vertices:
            c = to_cm(v.co)
            for k in range(3):
                lo[k] = min(lo[k], c[k]); hi[k] = max(hi[k], c[k])
    fac = [(box_hi[k] - box_lo[k]) / (hi[k] - lo[k]) for k in range(3)]
    for ob in b.objects:
        me = ob.data
        for v in me.vertices:
            c = to_cm(v.co)
            v.co = to_m(tuple(box_lo[k] + (c[k] - lo[k]) * fac[k] for k in range(3)))
        me.update()
