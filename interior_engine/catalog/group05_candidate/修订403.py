"""齐平门槛：浅色实木橡木门槛板（方正垂直侧面、1.5 mm 倒圆棱边、三道铣削防滑槽、端面真实端纹）+ 底面止槽内隐藏的带肋拉丝透明阳极氧化铝卡扣底轨。

INT-B-403 threshold / flush. One solid light-oak threshold board, 90 x 15 x 1.4 cm by default, laid
in a door opening level with the finished floor on both sides. Width along X (across the opening),
depth along Y (through the door), height Z; the underside stands on the floor screed at z = 0 and
the contract box is [-W/2, -D/2, 0] .. [W/2, D/2, H].

Profile (one closed solid, no stacked or overlapping parts): a true FLUSH threshold, i.e. a square
board that is let into the floor between the two floor finishes, so its top is level with both of
them and its long sides butt square against their edges:
  - top: one flat tread plane at full height H over the whole depth, with three routed anti-slip
    grooves along the length (about 3.8 mm wide and 2.2 mm deep, U-shaped with a rounded bottom);
  - long sides: VERTICAL faces, full height, so the board closes against the floor finishes without
    a V-shaped trough. The earlier revisions sloped the contract's 2 cm edge band (layout detail
    边部过渡带宽) down to a 2.5 mm toe, which reviewers rightly read as a reducer / saddle; that band
    is now just the plain flat margin between each side and the groove field (the grooves stay in
    the middle third of the depth), with no slope;
  - underside: flat on the floor, with one 2.4 cm x 4 mm STOPPED channel for the concealed base
    rail. The channel stops 3 cm short of each board end, so both end faces show the full, solid
    oak section. The channel ends are square router stops whose walls show end grain.
Every exposed convex arris carries a small real-scale eased round (2 segments): 1.5 mm on the two
long top arrises and the end arrises of the tread and sides, 0.75 mm on the groove lips, 0.45 mm on
the floor-side arrises and the channel lips. Inner corners stay sharp, as on a machined profile.

Fixing: a concealed clear-anodised aluminium click rail (the contract's material slot 过门压条,
clear_anodized_aluminum) sits in the stopped channel. It is a small extrusion whose underside
carries a central screw-locating groove and two fine grip grooves, with a lengthwise brushed finish
in colour AND relief (a generated tangent normal map), so from below it reads as a machined,
satin-metal rail and not as a flat grey strip. It stands on the floor, keeps 0.3 mm clearance to
the channel walls and ceiling and 0.5 mm to the channel stops, so rail and board never share or
cross a face. It is visible only from below.

Timber: generated, original light oak (rift-sawn, nearly straight grain) with pore relief as a
tangent normal map, warm and pale (Nordic oiled oak). Ring widths vary in zones, single rings are a
little darker or paler than their neighbours, broad colour streaks run along the board and a few
ray flecks show, so the face does not read as printed parallel stripes. The export bakes each
material to one 1024 px tile with one roughness; an unconnected noise-scale probe sets a 0.30 m
tile for the face grain, i.e. about 34 px per cm at 45 cm. The image repeats every half tile (so
the export's half-tile crossfade leaves it unchanged) and the grain runs along the (1, 2) direction
of the periodic block, so along the board it repeats only every 33.5 cm. Across the grain it
repeats every 6.7 cm; every tread band between two grooves (with its side face) is narrower than
that and gets its own grain offset, switched at a sharp inner corner of a groove bottom, where no
bevel strip can stretch it. The rings wander only slowly along the board (one cycle per 33.5 cm),
so the grain stays straight, as on rift-sawn oak, even in near end-on views.
End faces (and the router stops of the channel) carry a separate end-grain finish: growth rings
crossing the section at about 36 degrees with slight curvature, earlywood pore rows, oak rays as fine
pale radial lines, a little darker than the face grain as oiled end grain is; 0.16 m tile, 64 px/cm.

All lengths are centimetres in the finished frame and are mapped back through the contract
calibration, so the default fit and the calibrated fit used for edited parameters both land exactly
on the contract box. width_cm sets the length, depth_cm the board depth (the groove spacing follows
it), height_cm the thickness; grooves, channel, channel stops, rail and roundings keep real size.
"""
import json
import math
from pathlib import Path

TAU = 2 * math.pi
AUTHORED_UV = 'authored_m'

OAK = 'threshold_light_oak'
OAK_END = 'threshold_light_oak_endgrain'
RAIL = 'threshold_clear_anodized_rail'
OAK_SRGB = (0.765, 0.628, 0.440)     # light, warm oiled oak (golden, not bleached or washed out)
END_SRGB = (0.690, 0.545, 0.365)     # oiled end grain soaks up more finish: a little darker/warmer
RAIL_SRGB = (0.729, 0.753, 0.737)    # clear anodised aluminium (palette bac0bc)
OAK_ROUGHNESS = .52
END_ROUGHNESS = .62
RAIL_ROUGHNESS = .42                 # satin anodised, brushed
WOOD_TILE_M = 0.30                   # export bake tile of the face grain (noise-scale probe)
END_TILE_M = 0.16                    # end grain
RAIL_TILE_M = 0.12                   # brushed rail
WOOD_PX = 512                        # one period of every image = half a tile
RINGS = 19                           # growth rings per across period (6.7 cm -> 3.5 mm mean)
GRAIN_DIR = (1, 2)                   # grain direction in the periodic block (integer lattice)
GRAIN_ANGLE = math.atan2(GRAIN_DIR[1], GRAIN_DIR[0])

GROOVE_HALF = .19                    # half width of a groove at the top
GROOVE_DEPTH = .22
GROOVE_PITCH = .17                   # groove spacing as a fraction of the depth (as the old recipe)
CHANNEL_W = 2.4
CHANNEL_D = .4
CHANNEL_STOP = 3.0                   # solid oak between the channel stop and each board end
RAIL_CLEAR = .03
RAIL_END = .05
# Grooves under the rail: (centre as a fraction of the rail half width, half width, depth) in cm.
# The middle one is the screw-locating groove, the outer two are fine grip grooves.
RAIL_GROOVES = ((-.55, .06, .045), (0.0, .08, .06), (.55, .06, .045))

BEVEL_CM = 0.15                      # eased arris: 1.5 mm
LIP_WEIGHT = .5                      # groove lips: 0.75 mm
FINE_WEIGHT = .3                     # floor-side arrises: 0.45 mm
RAIL_BEVEL_CM = 0.04

# Grain offsets (m) per tread band (left side + band 0 ... band 3 + right side) and for the
# underside: (along, across). The across period is 6.7 cm, the along period 33.5 cm.
BAND_OFFSET = {0: (.137, .061), 1: (.229, .083), 2: (.071, .109), 3: (.311, .047),
               'under': (.173, .029)}
END_OFFSET = {-1: (.031, .017), 1: (.057, .043)}


# --------------------------------------------------------------------------- dimensions
def channel_size(h):
    return CHANNEL_W / 2, min(CHANNEL_D, .4 * h)


def profile(d, h):
    """Closed outer cross-section (y, z) in cm, counter-clockwise seen from +X.

    Square flush section: flat floor face, vertical long sides, flat tread with three grooves.
    Returns the points, a role per point (for the long edges through it), a kind per segment
    i -> i + 1 (for the end-face arrises along it) and a grain band per segment."""
    a = d / 2
    g = GROOVE_PITCH * d
    gh, gd = GROOVE_HALF, min(GROOVE_DEPTH, .18 * h)
    cw, _ = channel_size(h)
    pts = [((-a, 0.0), 'fine', 'bottom'),
           ((-cw, 0.0), 'fine', 'bottom'),
           ((cw, 0.0), 'fine', 'bottom'),
           ((a, 0.0), 'fine', 'side'),
           ((a, h), 'arris', 'top')]
    centres = (g, 0.0, -g)
    for yc in centres:                   # right to left along the tread
        pts += [((yc + gh, h), 'lip', 'groove'),
                ((yc + .75 * gh, h - .78 * gd), 'inner', 'groove'),
                ((yc + .38 * gh, h - gd), 'inner', 'groove'),
                ((yc - .38 * gh, h - gd), 'inner', 'groove'),
                ((yc - .75 * gh, h - .78 * gd), 'inner', 'groove'),
                ((yc - gh, h), 'lip', 'top')]
    pts += [((-a, h), 'arris', 'side')]
    poly = [p for p, _, _ in pts]
    kinds = [k for _, _, k in pts]
    n = len(poly)
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1])) / 2
    assert area > 0, area
    bands = []
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        if kinds[i] == 'bottom':
            bands.append('under')
            continue
        ym = (p[0] + q[0]) / 2
        # A band switches at the sharp inner corner (yc - .38 gh) of a groove bottom.
        bands.append(sum(1 for yc in centres if ym > yc - .38 * gh))
    return poly, [r for _, r, _ in pts], kinds, bands


def stations(w):
    s = min(CHANNEL_STOP, .1 * w)
    return [-w / 2, -w / 2 + s, w / 2 - s, w / 2]


def board_mesh(w, d, h):
    """Board with a stopped underside channel: verts (cm), faces (outward), per-face tags.

    The outer profile is laid at four stations along X (both ends and both channel stops); the
    middle underside strip between the stops is replaced by the channel pocket."""
    poly, roles, kinds, bands = profile(d, h)
    n = len(poly)
    xs = stations(w)
    cw, cd = channel_size(h)
    verts = [(x, y, z) for x in xs for (y, z) in poly]
    vid = lambda s, i: s * n + i
    faces, tags = [], []
    for s in range(3):
        for i in range(n):
            j = (i + 1) % n
            if s == 1 and i == 1:
                continue                 # channel mouth: replaced by the pocket below
            faces.append((vid(s, i), vid(s, j), vid(s + 1, j), vid(s + 1, i)))
            tags.append(('long', i))
    faces.append(tuple(vid(0, i) for i in reversed(range(n))))
    tags.append(('end', -1))
    faces.append(tuple(vid(3, i) for i in range(n)))
    tags.append(('end', 1))
    base = len(verts)
    verts += [(xs[1], -cw, cd), (xs[1], cw, cd), (xs[2], -cw, cd), (xs[2], cw, cd)]
    pa, pb, pc, pd = base, base + 1, base + 2, base + 3
    v11, v12, v21, v22 = vid(1, 1), vid(1, 2), vid(2, 1), vid(2, 2)
    faces += [(v11, v12, pb, pa), (v22, v21, pc, pd),       # channel stops (end grain)
              (v21, v11, pa, pc), (v12, v22, pd, pb),       # channel side walls
              (pa, pb, pd, pc)]                             # channel ceiling
    tags += [('stop', 1), ('stop', -1), ('wall', -1), ('wall', 1), ('ceiling', 0)]
    return dict(verts=verts, faces=faces, tags=tags, poly=poly, roles=roles, kinds=kinds,
                bands=bands, n=n)


def rail_mesh(w, h):
    """Click rail: an extrusion with a screw-locating groove and two grip grooves underneath."""
    cw, cd = channel_size(h)
    xs = stations(w)
    x0, x1 = xs[1] + RAIL_END, xs[2] - RAIL_END
    rw, rh = cw - RAIL_CLEAR, cd - RAIL_CLEAR
    poly, slot = [(-rw, 0.0)], set()
    for f, sh, sd in RAIL_GROOVES:
        yc = f * rw
        slot.update(range(len(poly), len(poly) + 4))
        poly += [(yc - sh, 0.0), (yc - .45 * sh, sd), (yc + .45 * sh, sd), (yc + sh, 0.0)]
    poly += [(rw, 0.0), (rw, rh), (-rw, rh)]
    n = len(poly)
    verts = [(x0, y, z) for y, z in poly] + [(x1, y, z) for y, z in poly]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    tags = [('end', -1), ('end', 1)]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
        tags.append(('long', i))
    return dict(verts=verts, faces=faces, tags=tags, poly=poly, slot=slot, n=n, seam=n - 2)


# --------------------------------------------------------------------------- mesh helpers
def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def face_normal(verts, f):
    nx = ny = nz = 0.0
    for a, b in zip(f, f[1:] + f[:1]):
        p, q = verts[a], verts[b]
        nx += (p[1] - q[1]) * (p[2] + q[2])
        ny += (p[2] - q[2]) * (p[0] + q[0])
        nz += (p[0] - q[0]) * (p[1] + q[1])
    return (nx, ny, nz)


def check_closed(verts, faces):
    """Every edge used exactly once in each direction (closed, consistently oriented 2-manifold)."""
    directed = {}
    for fi, f in enumerate(faces):
        for a, b in zip(f, f[1:] + f[:1]):
            assert (a, b) not in directed, ('edge used twice in one direction', a, b)
            directed[(a, b)] = fi
    for (a, b) in directed:
        assert (b, a) in directed, ('open edge', a, b)
    return directed


def convex_edges(verts, faces):
    directed = check_closed(verts, faces)
    normals = [face_normal(verts, list(f)) for f in faces]
    out = set()
    for (a, b), f1 in directed.items():
        f2 = directed[(b, a)]
        inward2 = _cross(normals[f2], _sub(verts[a], verts[b]))
        if _dot(inward2, normals[f1]) < -1e-9:
            out.add(frozenset((a, b)))
    return out


def signed_volume(verts, faces):
    vol = 0.0
    for f in faces:
        p0 = verts[f[0]]
        for i in range(1, len(f) - 1):
            vol += _dot(p0, _cross(verts[f[i]], verts[f[i + 1]])) / 6.0
    return vol


ROLE_WEIGHT = {'arris': 1.0, 'lip': LIP_WEIGHT, 'inner': LIP_WEIGHT, 'fine': FINE_WEIGHT}
KIND_WEIGHT = {'top': 1.0, 'side': 1.0, 'groove': LIP_WEIGHT, 'bottom': FINE_WEIGHT}


def board_weights(part):
    """Bevel weight per convex edge: long edges by the profile vertex they pass through, end-face
    arrises by the profile segment they run along, channel lips fine."""
    verts, faces, n = part['verts'], part['faces'], part['n']
    roles, kinds = part['roles'], part['kinds']
    outer = 4 * n
    weights = {}
    for edge in convex_edges(verts, faces):
        a, b = sorted(edge)
        if b >= outer:
            weights[edge] = FINE_WEIGHT
            continue
        sa, ia, sb, ib = a // n, a % n, b // n, b % n
        if ia == ib:                         # long edge along the board
            weights[edge] = ROLE_WEIGHT[roles[ia]]
        elif sa == sb and sa in (0, 3):      # end-face arris along a profile segment
            seg = ia if (ia + 1) % n == ib else ib
            weights[edge] = KIND_WEIGHT[kinds[seg]]
        else:                                # channel mouth at a stop
            weights[edge] = FINE_WEIGHT
    return weights


def rail_weights(part):
    verts, faces, n, slot = part['verts'], part['faces'], part['n'], part['slot']
    weights = {}
    for edge in convex_edges(verts, faces):
        a, b = edge
        weights[edge] = .5 if (a % n in slot or b % n in slot) else 1.0
    return weights


# --------------------------------------------------------------------------- generated images
def _streak(np, field, length, step):
    """Periodic box filter of `field` along the integer pixel step (dV, dU)."""
    acc = np.zeros_like(field)
    for j in range(length):
        acc += np.roll(field, (j * step[0], j * step[1]), axis=(0, 1))
    return acc


def oak_maps(seed=403, n=WOOD_PX, ss=2):
    """One periodic block of pale rift-sawn oak: shade colour (n, n, 3) sRGB and relief (m).

    Rows are V, columns U. The grain runs along GRAIN_DIR = (1, 2); every term is periodic on the
    block, so the tiled image has no seams and survives the export's half-tile crossfade. Computed
    at ss x ss supersampling and box-filtered (anti-aliased oblique lines)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    N = n * ss
    c = (np.arange(N, dtype=np.float64) + .5) / N
    U, V = np.meshgrid(c, c)
    p, q = GRAIN_DIR
    s = q * U - p * V                    # across the grain: one ring set per unit (6.7 cm)
    ph = rng.uniform(0, TAU, 24)
    # Rift-sawn oak runs nearly straight. The rings wander only slowly along the board: every
    # harmonic here has ONE cycle per 33.5 cm along the grain (m + 2 l = +-1), with different
    # across frequencies and random phases, and the total wander is about 0.1 ring (0.35 mm).
    # Shorter along-grain harmonics were dropped: in near end-on views the board is foreshortened
    # many times and they turned into regular sine-like wiggles (review c10b, view_side).
    waves = [(1, 0, .036), (-1, 1, .028), (1, -1, .018), (-3, 2, .014), (3, -1, .010)]
    phase = RINGS * s + 1.05 * np.sin(TAU * s + ph[0]) + .38 * np.sin(TAU * 2 * s + ph[1])
    for k, (m, l, amp) in enumerate(waves):
        phase += amp * np.sin(TAU * (m * U + l * V) + ph[2 + k])
    k = np.arange(RINGS)
    zones = np.exp(.45 * np.sin(TAU * k / RINGS + ph[12]) + .25 * np.sin(TAU * 3 * k / RINGS + ph[13]))
    widths = zones * rng.lognormal(0, .45, RINGS)
    widths *= RINGS / widths.sum()
    starts = np.concatenate([[0.0], np.cumsum(widths)[:-1]])
    qr = np.mod(phase, RINGS)
    ring = np.clip(np.searchsorted(starts, qr.ravel(), side='right') - 1, 0, RINGS - 1).reshape(qr.shape)
    into = qr - starts[ring]
    left = widths[ring] - into
    amp = (rng.uniform(.25, 1.0, RINGS) ** 1.2)[ring]
    # Single rings a little darker or paler than their neighbours (natural, not printed stripes).
    tone = rng.normal(0, .045, RINGS)[ring]
    # Oak is ring-porous: a distinct earlywood pore band, then pale latewood that darkens slightly
    # towards the next ring.
    early = np.exp(-into / .20) * amp
    late = np.exp(-np.maximum(left, 0) / .10) * (.4 + .6 * amp)
    step = (q, p)                        # one pixel step along the grain is (dV, dU) = (2, 1)

    def widen(field):
        return np.maximum(field, np.roll(field, 1, axis=1))

    hits = (rng.random((N, N)) < (.0010 + .020 * np.minimum(early, 1))).astype(np.float64)
    pores = (np.minimum(widen(_streak(np, hits, 8 * ss, step)), 1.0)
             + .5 * np.minimum(widen(_streak(np, (rng.random((N, N)) < .0004).astype(np.float64), 28 * ss, step)), 1.0))
    # Ray flecks: sparse short pale flakes along the grain (rift-sawn oak shows a few).
    rays = np.minimum(widen(widen(_streak(np, (rng.random((N, N)) < .00012).astype(np.float64), 15 * ss, step))), 1.0)
    fibre = _streak(np, rng.standard_normal((N, N)), 22 * ss, step) / math.sqrt(22 * ss)
    fibre = (fibre + np.roll(fibre, 1, axis=1)) * .5
    # Broad colour streaks along the board (heartwood / mineral tone) and a slow tone drift.
    drift = (.020 * np.sin(TAU * (U + V) + ph[14]) + .030 * np.sin(TAU * s + ph[15])
             + .018 * np.sin(TAU * 2 * s + ph[16]) + .012 * np.sin(TAU * 3 * s + ph[18])
             + .008 * np.sin(TAU * (2 * U + V) + ph[17]))
    shade = (1 - .42 * early - .16 * late - .16 * np.minimum(pores, 1.2) + .06 * rays
             + .030 * fibre + drift + tone)

    def down(x):
        return x.reshape(n, ss, n, ss).mean(axis=(1, 3))
    shade = down(shade)
    relief = down(-(10e-6 * np.minimum(early, 1) + 18e-6 * np.minimum(pores, 1)))
    shade = shade / shade.mean()
    warm = (1 - shade)[:, :, None] * np.array([-.10, 0.0, .07])[None, None, :]
    col = np.clip(np.array(OAK_SRGB)[None, None, :] * shade[:, :, None] - warm, 0, 1)
    return col.astype(np.float32), relief


def end_maps(seed=4031, n=WOOD_PX, ss=2):
    """Periodic block (8 cm) of oak END grain, U along the board depth, V up the thickness.

    Growth rings cross the section at about 36 degrees (rift-sawn) with a gentle curvature; each
    ring opens with a row of large earlywood pores (dark dots, 0.2-0.4 mm) and closes with denser,
    slightly darker latewood; oak rays show as fine pale radial lines across the rings."""
    import numpy as np
    rng = np.random.default_rng(seed)
    N = n * ss
    c = (np.arange(N, dtype=np.float64) + .5) / N
    U, V = np.meshgrid(c, c)
    ph = rng.uniform(0, TAU, 12)
    A, B = 16, 22                        # rings per block along U and V -> 2.9 mm spacing
    phase = (A * U + B * V + .85 * np.sin(TAU * U + ph[0]) + .30 * np.sin(TAU * (U + V) + ph[1])
             + .20 * np.sin(TAU * V + ph[3]) + .06 * np.sin(TAU * (2 * U - V) + ph[2]))
    frac = np.mod(phase, 1.0)
    prom = .55 + .45 * (.5 + .5 * np.sin(TAU * (U - V) + ph[5])) * (.6 + .4 * np.sin(TAU * 2 * U + ph[6]))
    early = np.exp(-frac / .14)
    late = np.exp(-(1 - frac) / .22) * prom
    hits = (rng.random((N, N)) < (.002 + .11 * early * prom)).astype(np.float64)

    def dilate(f):
        return np.maximum.reduce([f, np.roll(f, 1, 0), np.roll(f, -1, 0), np.roll(f, 1, 1), np.roll(f, -1, 1)])
    pores = dilate(dilate(hits))
    fine_pores = dilate((rng.random((N, N)) < .0035 * (1 - early)).astype(np.float64))
    radial = (B / math.hypot(A, B), A / math.hypot(A, B))     # (dV, dU) across the rings
    seeds = (rng.random((N, N)) < .0016).astype(np.float64)
    acc = np.zeros_like(seeds)
    for j in range(36 * ss):
        acc += np.roll(seeds, (int(round(j * radial[0])), int(round(j * radial[1]))), axis=(0, 1))
    rays = np.minimum(acc, 1.0)
    rays = np.maximum(rays, .5 * np.roll(rays, 1, axis=1))
    noise = rng.standard_normal((N, N))
    noise = (noise + np.roll(noise, 1, 0) + np.roll(noise, 1, 1) + np.roll(noise, (1, 1), (0, 1))) / 4
    shade = (1 - .30 * np.minimum(pores, 1) - .10 * fine_pores - .07 * early - .13 * late
             + .07 * rays + .03 * noise + .02 * np.sin(TAU * (U + 2 * V) + ph[7]))
    shade = shade.reshape(n, ss, n, ss).mean(axis=(1, 3))
    shade = shade / shade.mean()
    warm = (1 - shade)[:, :, None] * np.array([-.08, 0.0, .06])[None, None, :]
    col = np.clip(np.array(END_SRGB)[None, None, :] * shade[:, :, None] - warm, 0, 1)
    return col.astype(np.float32)


def rail_maps(seed=4032, n=WOOD_PX):
    """Periodic block (6 cm) of fine lengthwise-brushed clear anodised aluminium, U along the rail."""
    import numpy as np
    rng = np.random.default_rng(seed)
    rows = rng.standard_normal(n)
    rows = (rows + .6 * np.roll(rows, 1) + .6 * np.roll(rows, -1)) / 2.2
    field = rng.standard_normal((n, n))
    streaks = _streak(np, field, 96, (0, 1)) / math.sqrt(96)
    fine = _streak(np, rng.standard_normal((n, n)), 12, (0, 1)) / math.sqrt(12)
    shade = 1 + .070 * rows[:, None] + .035 * streaks + .018 * fine
    shade = shade / shade.mean()
    col = np.clip(np.array(RAIL_SRGB)[None, None, :] * shade[:, :, None], 0, 1)
    # Brushing relief (m): fine lengthwise scratches, a few microns deep.
    relief = -(9e-6 * rows[:, None] + 5e-6 * streaks + 2e-6 * fine)
    return col.astype(np.float32), relief


def _lin(v):
    return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4


def _image(name, block, data=False):
    import bpy
    import numpy as np
    n = block.shape[0]
    S = 2 * n
    tex = np.ones((S, S, 4), np.float32)
    tex[:, :, :3] = np.tile(block, (2, 2, 1))
    img = bpy.data.images.new(name, width=S, height=S, alpha=False, is_data=data)
    if data:
        img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    return img


def _material(name, tile, img, srgb, roughness, metallic, normal_img=None):
    import bpy
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = next(nd for nd in tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    # The export sizes its bake tile from the first noise node (tile = 300 / scale m); this
    # unconnected probe sets the tile. It feeds nothing and is dropped when the material is rebuilt.
    probe = tree.nodes.new('ShaderNodeTexNoise')
    probe.inputs['Scale'].default_value = 300.0 / tile
    colour = tree.nodes.new('ShaderNodeTexImage')
    colour.image = img
    colour.extension = 'REPEAT'
    tree.links.new(colour.outputs['Color'], shader.inputs['Base Color'])
    if normal_img is not None:
        relief_node = tree.nodes.new('ShaderNodeTexImage')
        relief_node.image = normal_img
        relief_node.extension = 'REPEAT'
        nmap = tree.nodes.new('ShaderNodeNormalMap')
        nmap.inputs['Strength'].default_value = 1.0
        tree.links.new(relief_node.outputs['Color'], nmap.inputs['Color'])
        tree.links.new(nmap.outputs['Normal'], shader.inputs['Normal'])
    shader.inputs['Metallic'].default_value = metallic
    shader.inputs['Roughness'].default_value = roughness
    lin = [_lin(v) for v in srgb]
    mat.diffuse_color = (*lin, 1)
    mat.roughness = roughness
    return mat


def normal_block(relief, tile_m):
    """Tangent-space normal map block (0..1) of a periodic relief block (m) spanning tile_m / 2."""
    import numpy as np
    n = relief.shape[0]
    du = (tile_m / 2) / n
    su = (np.roll(relief, -1, axis=1) - np.roll(relief, 1, axis=1)) / (2 * du)
    sv = (np.roll(relief, -1, axis=0) - np.roll(relief, 1, axis=0)) / (2 * du)
    nrm = np.stack([-su, -sv, np.ones_like(su)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    return (nrm * .5 + .5).astype(np.float32)


def oak_material():
    import bpy
    if bpy.data.materials.get(OAK):
        return OAK
    col, relief = oak_maps()
    _material(OAK, WOOD_TILE_M, _image('Texture_' + OAK, col), OAK_SRGB, OAK_ROUGHNESS, 0.0,
              _image('Relief_' + OAK, normal_block(relief, WOOD_TILE_M), data=True))
    return OAK


def end_material():
    import bpy
    if bpy.data.materials.get(OAK_END):
        return OAK_END
    _material(OAK_END, END_TILE_M, _image('Texture_' + OAK_END, end_maps()), END_SRGB, END_ROUGHNESS, 0.0)
    return OAK_END


def rail_material():
    import bpy
    if bpy.data.materials.get(RAIL):
        return RAIL
    col, relief = rail_maps()
    _material(RAIL, RAIL_TILE_M, _image('Texture_' + RAIL, col), RAIL_SRGB, RAIL_ROUGHNESS, 1.0,
              _image('Relief_' + RAIL, normal_block(relief, RAIL_TILE_M), data=True))
    return RAIL


# --------------------------------------------------------------------------- grain coordinates
def _uv(along_m, across_m):
    ca, sa = math.cos(GRAIN_ANGLE), math.sin(GRAIN_ANGLE)
    return (along_m * ca - across_m * sa, along_m * sa + across_m * ca)


def profile_arc(poly, seam):
    """Arc length (cm) round the closed profile, starting at vertex `seam`."""
    n = len(poly)
    seg = [math.hypot(poly[(i + 1) % n][0] - poly[i][0], poly[(i + 1) % n][1] - poly[i][1])
           for i in range(n)]
    start = [0.0] * n
    acc = 0.0
    for k in range(n):
        i = (seam + k) % n
        start[i] = acc
        acc += seg[i]
    return start, seg


def board_uv(part):
    """Authored grain coordinates (m) per face corner, in face order.

    Long faces: U along the board (grain continuous along the length), V the true arc length round
    the section (seam at the right toe's floor arris), each tread band with its own offset; the
    whole underside is one continuous band.
    Ends and channel stops: end-grain coordinates (y across, z up). Channel ceiling/walls: face grain."""
    verts, faces, tags, n = part['verts'], part['faces'], part['tags'], part['n']
    start, seg = profile_arc(part['poly'], 3)
    out = []
    for f, (kind, key) in zip(faces, tags):
        corners = []
        for vi in f:
            x, y, z = verts[vi]
            if kind == 'long':
                ao, co = BAND_OFFSET[part['bands'][key]]
                across = start[key] + (seg[key] if vi % n != key else 0.0)
                corners.append(_uv(x / 100 + ao, across / 100 + co))
            elif kind in ('end', 'stop'):
                ou, ov = END_OFFSET[key]
                corners.append((key * y / 100 + ou + (.021 if kind == 'stop' else 0.0), z / 100 + ov))
            elif kind == 'ceiling':
                ao, co = BAND_OFFSET['under']
                corners.append(_uv(x / 100 + ao, y / 100 + co))
            else:
                ao, co = BAND_OFFSET['under']
                corners.append(_uv(x / 100 + ao, z / 100 + co + .013 * key))
        out.append(corners)
    return out


def rail_uv(part):
    verts, faces, tags, n = part['verts'], part['faces'], part['tags'], part['n']
    start, seg = profile_arc(part['poly'], part['seam'])
    out = []
    for f, (kind, key) in zip(faces, tags):
        corners = []
        for vi in f:
            x, y, z = verts[vi]
            if kind == 'long':
                across = start[key] + (seg[key] if vi % n != key else 0.0)
                corners.append((x / 100 + .019, across / 100 + .007))
            else:
                corners.append((y / 100 + .011, z / 100 + .005))
        out.append(corners)
    return out


# --------------------------------------------------------------------------- build
def fit_of(n, dims):
    """Scale and shift (metres) the runtime applies to this item when a parameter is edited."""
    ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
    return list(ref['fit_scale']), [r * v / 100 for r, v in zip(ref['fit_offset_relative'], dims)]


def parts(w, d, h):
    board = board_mesh(w, d, h)
    board.update(name='threshold.board.light_oak', mat=OAK,
                 mat_index=[1 if t[0] in ('end', 'stop') else 0 for t in board['tags']],
                 weights=board_weights(board), uv=board_uv(board), bevel=BEVEL_CM)
    rail = rail_mesh(w, h)
    rail.update(name='threshold.concealed.click_rail', mat=RAIL, mat_index=None,
                weights=rail_weights(rail), uv=rail_uv(rail), bevel=RAIL_BEVEL_CM)
    return [board, rail]


def _edge_attr(me, name, kind, values):
    attr = me.attributes.get(name) or me.attributes.new(name, kind, 'EDGE')
    attr.data.foreach_set('value', values)
    me.update()


def build(n, b):
    import bpy
    W, D, H = [float(v) for v in b.dims]
    scale, shift = fit_of(n, (W, D, H))
    raw = lambda q: tuple((q[k] / 100 - shift[k]) / scale[k] for k in range(3))
    oak_material()
    end_material()
    rail_material()
    for part in parts(W, D, H):
        verts, faces = part['verts'], part['faces']
        assert signed_volume(verts, faces) > 0, part['name']
        ob = b.create(part['name'], [raw(v) for v in verts], faces, part['mat'], False, recalc=False)
        me = ob.data
        if part['mat_index'] is not None:
            me.materials.append(bpy.data.materials[OAK_END])
            me.polygons.foreach_set('material_index', part['mat_index'])
        layer = me.uv_layers.get(AUTHORED_UV) or me.uv_layers.new(name=AUTHORED_UV)
        k = 0
        for mp, corners in zip(me.polygons, part['uv']):
            assert mp.loop_total == len(corners)
            for li, uv in zip(mp.loop_indices, corners):
                layer.data[li].uv = uv
                k += 1
        weights = part['weights']
        _edge_attr(me, 'bevel_weight_edge', 'FLOAT',
                   [weights.get(frozenset((ed.vertices[0], ed.vertices[1])), 0.0) for ed in me.edges])
        mod = ob.modifiers.new('eased_arris', 'BEVEL')
        mod.segments = 2
        mod.profile = .7
        mod.use_clamp_overlap = True
        mod.width = part['bevel'] / 100 / max(scale)
        mod.limit_method = 'WEIGHT'
        if hasattr(mod, 'edge_weight'):
            mod.edge_weight = 'bevel_weight_edge'
        # The end faces are concave n-gons; the glTF exporter cannot compute normal-map tangents
        # on n-gons, so they leave the build as triangles (quads stay quads).
        tri = ob.modifiers.new('ngon_triangles', 'TRIANGULATE')
        tri.min_vertices = 5
        for attr, value in (('quad_method', 'BEAUTY'), ('ngon_method', 'BEAUTY')):
            if hasattr(tri, attr):
                setattr(tri, attr, value)
