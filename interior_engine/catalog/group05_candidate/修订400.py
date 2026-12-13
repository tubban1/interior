"""直踢脚线：白蜡木实木踢脚板（顶缘倒角、装饰线槽、底缘小倒角、背面卸力槽与卡扣槽）、隐藏式安装卡扣。

INT-B-400 skirting / straight. One straight run of solid oiled-ash skirting board, 215 x 2 x 10 cm by
default, as it stands on the floor against the wall: front = local -Y (the room side), back plane at
y = 0 (the wall face), the board centred on x and z, as the contract's wall mount (datum: back) says.

Profile (a real extruded cross-section, one closed solid, nothing stacked or overlapping):
  - top: a 45-degree chamfer on the front arris whose leg is the contract's 顶缘倒角宽 (layout
    detail, 0.4 cm), then a flat top to the wall;
  - front: one routed decorative groove (V-sided with a narrow flat bottom, 2 mm deep) about a
    quarter of the height below the top, as the accepted earlier recipe had;
  - bottom: a 2.5 mm chamfer on the front floor arris, which reads as a fine shadow line on the floor
    (it replaces the earlier separate, saturated dark "fillet" strip that overlapped the board);
  - back: a shallow relief kerf high up (stops the board cupping) and, lower down, a square clip
    channel for the concealed fixing clips.
Every exposed convex arris, including the end arrises of each cut end, carries a small real eased
bevel: 2 mm nominal (the bevel modifier's overlap clamp leaves about 1.6 mm), the groove lips half
that so the groove stays crisp, the two edges of the bottom chamfer 0.6 mm; inner corners stay
sharp, as on a machined moulding. Each end arris takes the weight of the long face it bounds (c13:
before, the end arris of the big front face took the fine 0.36 mm weight of its bottom vertex and
the cut ends read as sharp). The ends are square cuts with eased arrises, which is how a straight
run is finished where it butts against a door casing or wall return.

c13 review fixes: the clips were plain light-grey blocks that read as bright untextured placeholders
in the rear view; they are now graphite moulded-nylon clips (generated stipple texture) with a 4 mm
screw hole through each. The ash is a touch deeper in tone (the palette's oiled ash) with about a
third more grain contrast (c13-r3: about half again over c12). The end faces show straight 45-degree end-grain lines instead of wavy
face figure.

Fixing: concealed graphite nylon skirting clips, each with a 4 mm screw hole for its wall screw (the
screw itself is site hardware and not modelled, it would run into the wall). Each clip's back face lies
on the wall plane y = 0 and it sits in the board's rear channel with 0.3 mm running clearance on its
other faces, so clip and board never share or cross a face. They are seen only from behind. Spacing
is about 50 cm, the end clips 12 cm in from each end; the count follows the length.

Timber: one generated, original pale-ash image (rift-sawn, nearly straight grain) plus its pore
relief as a tangent normal map. The figure is deliberately low in contrast: growth rings come in
tight and wide zones with log-normal scatter, each ring's earlywood band has its own prominence
(some barely show), the rings wander gently and independently along the board, and pores, fibre
and a faint tonal drift sit on top, so the face reads as natural oiled ash veneer rather than a
printed, evenly ruled stripe pattern. The export bakes each material to one 1024 px tile with one
roughness; this finish sets a 0.40 m tile through a noise-scale probe, i.e. 25.6 px per cm, enough
for crisp grain in the 45 cm material shot. The image repeats every half tile (so the export's
half-tile crossfade leaves it unchanged); the grain runs along the block diagonal, so along the board
it repeats only every 28 cm and across every 14 cm (more than the board height).
Grain coordinates are authored (authored_m layer) as one continuous wrap round the profile: U along
the board, V the true arc length round the section, from the hidden back-bottom arris up the back,
over the top, the chamfered nosing and its eased arrises, down the front and along the underside.
Every face therefore gets grain at its real width (the earlier linear wrap collapsed the 45-degree
nosing chamfer to a single texel row, which rendered as smeared cross-bands); the end faces keep
their own mapping (the image's along-grain axis stretched across the thickness, so the rings show as
straight parallel end-grain lines).

All lengths are centimetres in the finished frame and are mapped back through the contract
calibration, so the default fit and the calibrated fit used for edited parameters both land exactly
on the contract box [-W/2, -D, -H/2] .. [W/2, 0, H/2]. width_cm / wall_length_cm set the run length,
depth_cm the board thickness, height_cm the board height; the profile details keep real size (the
groove, kerf and channel positions follow the height; their depths follow the thickness).
"""
import json
import math
from pathlib import Path

TAU = 2 * math.pi
AUTHORED_UV = 'authored_m'

ASH = 'skirting_oiled_ash'
CLIP = 'skirting_clip_polymer'
ASH_SRGB = (0.835, 0.745, 0.590)     # light oiled ash (the palette's oiled_ash, d3bc95), warm
CLIP_SRGB = '4f5355'                 # graphite moulded nylon, as real skirting clips are
ASH_ROUGHNESS = .55
CLIP_ROUGHNESS = .66
CLIP_TILE_M = 0.10                   # export bake tile of the clip finish (noise-scale probe)
WOOD_TILE_M = 0.40                   # export bake tile of the ash finish (noise-scale probe)
WOOD_PX = 512                        # one period of the grain image = half a tile
RINGS = 34                           # growth rings per grain strand (14.1 cm across -> 4.2 mm mean)
GRAIN_ANGLE = math.pi / 4            # grain runs along the (1, 1) diagonal of the periodic block
END_ALONG = 0.4                      # end faces: the grain image's along-grain axis is stretched
                                     # 2.5x across the board thickness, so the rings read as straight,
                                     # parallel end-grain lines at 45 degrees (rift-sawn), not as wavy
                                     # face figure

BEVEL_CM = 0.20                      # eased arris (2 mm)
GROOVE_LIP_WEIGHT = .5               # groove lips: 1 mm
FINE_WEIGHT = .3                     # bottom chamfer edges: 0.6 mm (the chamfer face is 3.5 mm)
BOTTOM_CHAMFER_CM = 0.25
CLIP_LEN_CM = 4.0
CLIP_CLEAR_CM = 0.03
CLIP_BEVEL_CM = 0.05
CLIP_HOLE_R_CM = 0.20                # 4 mm screw hole through each clip
CLIP_HOLE_SEG = 16
CLIP_PITCH_CM = 50.0
CLIP_END_CM = 12.0


# --------------------------------------------------------------------------- dimensions
def chamfer_leg(layout, d):
    e = 0.4
    try:
        e = float(layout['detail']['default'])
    except Exception:
        pass
    return max(.15, min(e, .3 * d))


def profile(d, h, e):
    """Closed cross-section (y, z) in cm, counter-clockwise seen from +X, plus per-vertex roles."""
    F, K = -d, 0.0
    B, T = -h / 2.0, h / 2.0
    cb = BOTTOM_CHAMFER_CM
    g0, g1 = .72 * h, .777 * h           # decorative groove (from the floor)
    gd, gs = min(.2, .1 * d), .17
    k0, k1 = .617 * h, .66 * h           # rear relief kerf
    kd, ks = .1 * d, .13
    c0, c1 = .26 * h, .38 * h            # rear clip channel
    cd = .35 * d
    pts = [
        ((K, B), 'arris'),
        ((F + cb, B), 'fine'),
        ((F, B + cb), 'fine'),
        ((F, B + g0), 'lip'),
        ((F + gd, B + g0 + gs), 'inner'),
        ((F + gd, B + g1 - gs), 'inner'),
        ((F, B + g1), 'lip'),
        ((F, T - e), 'arris'),
        ((F + e, T), 'arris'),
        ((K, T), 'arris'),
        ((K, B + k1), 'lip'),
        ((K - kd, B + k1 - ks), 'inner'),
        ((K - kd, B + k0 + ks), 'inner'),
        ((K, B + k0), 'lip'),
        ((K, B + c1), 'arris'),
        ((K - cd, B + c1), 'inner'),
        ((K - cd, B + c0), 'inner'),
        ((K, B + c0), 'arris'),
    ]
    poly = [p for p, _ in pts]
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2
    if area < 0:
        pts = pts[::-1]
    return [p for p, _ in pts], [r for _, r in pts], (c0, c1, cd)


def extrude(poly, x0, x1):
    """Closed prism along X: verts (x, y, z) cm, faces outward (CCW seen from outside)."""
    n = len(poly)
    verts = [(x0, y, z) for y, z in poly] + [(x1, y, z) for y, z in poly]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return verts, faces


def box(lo, hi):
    verts = [(x, y, z) for z in (lo[2], hi[2]) for y in (lo[1], hi[1]) for x in (lo[0], hi[0])]
    faces = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return verts, faces


def clip_mesh(lo, hi, r=CLIP_HOLE_R_CM, seg=CLIP_HOLE_SEG):
    """A moulded skirting clip: a block lo..hi (cm) with a round screw hole through it along Y.

    Closed solid of genus one. Each Y face is a ring of quads/pentagons between the hole polygon
    and the block outline (the outline carries one point per hole vertex, projected radially, plus
    the four corners); the outline is joined front to back by a quad strip and the hole by a quad
    tube. Faces are oriented outward (checked by the caller)."""
    cx, cz = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2
    ax, az = (hi[0] - lo[0]) / 2, (hi[2] - lo[2]) / 2
    assert r < .8 * min(ax, az), (r, ax, az)
    hole = [TAU * (k + .5) / seg for k in range(seg)]
    corner = [math.atan2(sz * az, sx * ax) % TAU for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    ring = [(a, 'p', k) for k, a in enumerate(hole)] + [(a, 'c', 0) for a in corner]
    ring.sort(key=lambda t: t[0])
    for (a0, _, _), (a1, _, _) in zip(ring, ring[1:]):
        assert a1 - a0 > 1e-3, 'hole vertex on a corner ray'

    def outline(a):
        c, s = math.cos(a), math.sin(a)
        t = min(ax / abs(c) if abs(c) > 1e-12 else 1e9, az / abs(s) if abs(s) > 1e-12 else 1e9)
        return cx + t * c, cz + t * s

    m = len(ring)
    verts = []
    for y in (lo[1], hi[1]):
        verts += [(cx + r * math.cos(a), y, cz + r * math.sin(a)) for a in hole]
        verts += [(x, y, z) for x, z in (outline(a) for a, _, _ in ring)]
    H0, O0 = 0, seg                      # front (room-side) cap
    H1, O1 = seg + m, 2 * seg + m        # back (wall-side) cap
    pos = {k: j for j, (_, kind, k) in enumerate(ring) if kind == 'p'}
    faces = []
    for k in range(seg):
        k1 = (k + 1) % seg
        j0, j1 = pos[k], pos[k1]
        span = [(j0 + i) % m for i in range(((j1 - j0) % m) + 1)]
        for H, O, sign in ((H0, O0, -1), (H1, O1, 1)):
            f = [H + k] + [O + j for j in span] + [H + k1]
            n = face_normal(verts, f)
            faces.append(tuple(f) if n[1] * sign > 0 else tuple(reversed(f)))
    for j in range(m):
        j1 = (j + 1) % m
        f = (O0 + j, O0 + j1, O1 + j1, O1 + j)
        n = face_normal(verts, list(f))
        mid = verts[O0 + j]
        out = (mid[0] - cx) * n[0] + (mid[2] - cz) * n[2]
        faces.append(f if out > 0 else tuple(reversed(f)))
    for k in range(seg):
        k1 = (k + 1) % seg
        f = (H0 + k, H0 + k1, H1 + k1, H1 + k)
        n = face_normal(verts, list(f))
        p = verts[H0 + k]
        inward = (cx - p[0]) * n[0] + (cz - p[2]) * n[2]
        faces.append(f if inward > 0 else tuple(reversed(f)))
    return verts, faces


def clip_centres(w):
    span = max(0.0, w - 2 * CLIP_END_CM)
    count = max(3, int(round(span / CLIP_PITCH_CM)) + 1)
    return [-span / 2 + span * k / (count - 1) for k in range(count)]


def parts(w, d, h, e):
    """[(name, verts cm, faces, material, kind)] for the board and the clips."""
    poly, roles, (c0, c1, cd) = profile(d, h, e)
    verts, faces = extrude(poly, -w / 2, w / 2)
    out = [('skirting.board.oiled_ash', verts, faces, ASH, ('board', roles))]
    B = -h / 2
    for k, cx in enumerate(clip_centres(w)):
        lo = (cx - CLIP_LEN_CM / 2, -cd + CLIP_CLEAR_CM, B + c0 + CLIP_CLEAR_CM)
        hi = (cx + CLIP_LEN_CM / 2, 0.0, B + c1 - CLIP_CLEAR_CM)
        cv, cf = clip_mesh(lo, hi)
        out.append((f'skirting.concealed.clip.{k}', cv, cf, CLIP, ('clip', None)))
    return out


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


ROLE_WEIGHT = {'arris': 1.0, 'lip': GROOVE_LIP_WEIGHT, 'inner': GROOVE_LIP_WEIGHT, 'fine': FINE_WEIGHT}


def segment_weight(roles, i):
    """Bevel weight of the end arris that bounds long face i (profile edge i -> i + 1).

    c13: the end arrises take the weight of the face they bound, not the smaller of their two end
    vertices' roles. Before, the end arris of the big front face below the groove (between the
    'fine' bottom-chamfer vertex and the groove 'lip') got the fine 0.36 mm weight and the cut end
    looked sharp; now every plain face's end arris is the full eased 2 mm arris, the groove, kerf
    and channel flanks keep the 1 mm lip weight and the narrow bottom chamfer the fine weight."""
    a, b = roles[i], roles[(i + 1) % len(roles)]
    if 'inner' in (a, b):
        return GROOVE_LIP_WEIGHT
    if a == 'fine' and b == 'fine':
        return FINE_WEIGHT
    return 1.0


def board_weights(verts, faces, roles):
    """Bevel weight per convex edge: 1 on arrises, less on groove/kerf lips and on the two edges
    of the narrow bottom chamfer (whose face would otherwise be eaten from both sides)."""
    n = len(roles)
    weights = {}
    for edge in convex_edges(verts, faces):
        a, b = sorted(edge)
        if b == a + n:                       # long edge along the board
            weights[edge] = ROLE_WEIGHT[roles[a]]
        else:                                # end-face arris along profile edge ia -> ib
            ia, ib = a % n, b % n
            weights[edge] = segment_weight(roles, ia if (ia + 1) % n == ib else ib)
    return weights


# --------------------------------------------------------------------------- timber image
def ash_maps(seed=400, n=WOOD_PX, ss=2):
    """One periodic block of pale rift-sawn ash: shade colour (n, n, 3) sRGB and relief (m).

    Rows are V, columns U. Grain runs along the (1, 1) diagonal; every term is periodic on the
    block, so the tiled image has no seams and survives the export's half-tile crossfade. The
    block is computed at ss x ss supersampling and box-filtered, so the diagonal ring lines and
    pore streaks are anti-aliased instead of stair-stepped."""
    import numpy as np
    rng = np.random.default_rng(seed)
    N = n * ss
    c = (np.arange(N, dtype=np.float64) + .5) / N
    U, V = np.meshgrid(c, c)
    s = V - U            # across the grain (one strand per unit)
    t = U + V            # along the grain
    ph = rng.uniform(0, TAU, 16)
    # Rift-sawn ash is nearly straight-grained, but the rings are not ruled lines: they wander
    # gently along the board (a few tenths of a ring over a tile) and differ in spacing.
    phase = (RINGS * s + 1.10 * np.sin(TAU * s + ph[0]) + .35 * np.sin(TAU * 2 * s + ph[1])
             + .14 * np.sin(TAU * t + ph[2]) + .10 * np.sin(TAU * (U + 2 * V) + ph[10])
             + .08 * np.sin(TAU * (2 * U + V) + ph[14]) + .06 * np.sin(TAU * V + ph[3])
             + .04 * np.sin(TAU * (3 * V - U) + ph[4]) + .04 * np.sin(TAU * (3 * U - V) + ph[9]))
    # Uneven growth: ring widths come in slow-grown (tight) and fast-grown (wide) zones with a
    # log-normal scatter on top (normalised so the strand still holds exactly RINGS rings and stays
    # periodic). The earlywood pore band has a near-constant absolute width, so tight zones read a
    # little darker and wide zones show more plain pale latewood.
    k = np.arange(RINGS)
    zones = np.exp(.55 * np.sin(TAU * 2 * k / RINGS + ph[11]) + .30 * np.sin(TAU * 5 * k / RINGS + ph[12]))
    widths = zones * rng.lognormal(0, .55, RINGS)
    widths *= RINGS / widths.sum()
    starts = np.concatenate([[0.0], np.cumsum(widths)[:-1]])
    q = np.mod(phase, RINGS)
    ring = np.clip(np.searchsorted(starts, q.ravel(), side='right') - 1, 0, RINGS - 1).reshape(q.shape)
    into = q - starts[ring]
    left = widths[ring] - into
    # Ring prominence varies a lot from ring to ring (some earlywood bands barely show).
    amp = (rng.uniform(.15, 1.0, RINGS) ** 1.3)[ring]
    early = np.exp(-into / .24) * amp
    late = np.exp(-np.maximum(left, 0) / .06) * (.4 + .6 * amp)

    def streak(field, length):
        acc = np.zeros_like(field)
        for j in range(length):
            acc += np.roll(field, (j, j), axis=(0, 1))
        return acc

    def widen(field):
        # Pores are about two texels wide across the grain (the (1, -1) diagonal).
        return np.maximum(field, np.roll(field, (1, -1), axis=(0, 1)))

    hits = (rng.random((N, N)) < (.0012 + .012 * np.minimum(early, 1))).astype(np.float64)
    pores = (np.minimum(widen(streak(hits, 14 * ss)), 1.0)
             + .5 * np.minimum(widen(streak((rng.random((N, N)) < .0004).astype(np.float64), 36 * ss)), 1.0))
    fibre = streak(rng.standard_normal((N, N)), 24 * ss) / math.sqrt(24 * ss)
    fibre = (fibre + np.roll(fibre, 1, axis=1)) * .5
    # Soft tonal drift: a slightly lighter and darker zone across the strand and a faint
    # along-grain variation, low enough to read as natural colour, not as blotches.
    drift = (.012 * np.sin(TAU * t + ph[5]) + .016 * np.sin(TAU * s + ph[6])
             + .010 * np.sin(TAU * 2 * s + ph[13]) + .005 * np.sin(TAU * (2 * U + V) + ph[7]))
    # Low-contrast figure: earlywood and pores are a gentle tone step on pale oiled ash, so the
    # board reads as fine natural veneer rather than a printed stripe pattern.
    # (c13: earlywood, latewood and pore steps raised about a third over the c12 figure, which the
    # review found so faint that the long shots read close to a painted or vinyl finish; c13-r3 a
    # further fifth or so, since the bright review lighting still washed the figure out at 2 m.)
    shade = 1 - .31 * early - .085 * late - .115 * np.minimum(pores, 1.2) + .036 * fibre + 1.35 * drift

    def down(x):
        return x.reshape(n, ss, n, ss).mean(axis=(1, 3))
    shade = down(shade)
    relief = down(-(9e-6 * np.minimum(early, 1) + 14e-6 * np.minimum(pores, 1)))
    shade = shade / shade.mean()
    warm = (1 - shade)[:, :, None] * np.array([-.12, 0.0, .06])[None, None, :]
    col = np.clip(np.array(ASH_SRGB)[None, None, :] * shade[:, :, None] - warm, 0, 1)
    return col.astype(np.float32), relief


def ash_material():
    import bpy
    import numpy as np
    if bpy.data.materials.get(ASH):
        return ASH
    col, relief = ash_maps()
    n = col.shape[0]
    S = 2 * n
    tex = np.ones((S, S, 4), np.float32)
    tex[:, :, :3] = np.tile(col, (2, 2, 1))
    img = bpy.data.images.new('Texture_' + ASH, width=S, height=S, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    du = (WOOD_TILE_M / 2) / n
    su = (np.roll(relief, -1, axis=1) - np.roll(relief, 1, axis=1)) / (2 * du)
    sv = (np.roll(relief, -1, axis=0) - np.roll(relief, 1, axis=0)) / (2 * du)
    nrm = np.stack([-su, -sv, np.ones_like(su)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    tex[:, :, :3] = np.tile((nrm * .5 + .5).astype(np.float32), (2, 2, 1))
    bump = bpy.data.images.new('Relief_' + ASH, width=S, height=S, alpha=False, is_data=True)
    bump.colorspace_settings.name = 'Non-Color'
    bump.pixels.foreach_set(tex.ravel())
    bump.pack()
    mat = bpy.data.materials.new(ASH)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = next(nd for nd in tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    # The export sizes its bake tile from the first noise node (tile = 300 / scale m); this
    # unconnected probe sets 0.40 m. It feeds nothing and is dropped when the material is rebuilt.
    probe = tree.nodes.new('ShaderNodeTexNoise')
    probe.inputs['Scale'].default_value = 300.0 / WOOD_TILE_M
    colour = tree.nodes.new('ShaderNodeTexImage')
    colour.image = img
    colour.extension = 'REPEAT'
    tree.links.new(colour.outputs['Color'], shader.inputs['Base Color'])
    relief_node = tree.nodes.new('ShaderNodeTexImage')
    relief_node.image = bump
    relief_node.extension = 'REPEAT'
    nmap = tree.nodes.new('ShaderNodeNormalMap')
    nmap.inputs['Strength'].default_value = 1.0
    tree.links.new(relief_node.outputs['Color'], nmap.inputs['Color'])
    tree.links.new(nmap.outputs['Normal'], shader.inputs['Normal'])
    shader.inputs['Metallic'].default_value = 0.0
    shader.inputs['Roughness'].default_value = ASH_ROUGHNESS
    lin = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in ASH_SRGB]
    mat.diffuse_color = (*lin, 1)
    mat.roughness = ASH_ROUGHNESS
    return ASH


def clip_maps(seed=4001, n=512):
    """Periodic moulded-nylon surface for the clips: graphite base with a fine spark-eroded mould
    stipple and a faint broader flow mottle. Built from FFT-filtered noise, so it tiles exactly."""
    import numpy as np
    rng = np.random.default_rng(seed)
    f = np.fft.fftfreq(n)
    r2 = f[:, None] ** 2 + f[None, :] ** 2

    def band(sigma_px):
        noise = np.fft.fft2(rng.standard_normal((n, n)))
        out = np.real(np.fft.ifft2(noise * np.exp(-2 * (math.pi * sigma_px) ** 2 * r2)))
        return out / out.std()
    stipple = band(1.2)
    mottle = band(18.0)
    shade = 1 + .07 * np.tanh(stipple) + .035 * mottle
    shade = shade / shade.mean()
    base = np.array([int(CLIP_SRGB[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.clip(base[None, None, :] * shade[:, :, None], 0, 1).astype(np.float32)


def clip_material():
    """Graphite moulded-nylon clip finish: a generated base-colour image (one export tile of
    CLIP_TILE_M, set through a noise-scale probe), scalar roughness, no metal."""
    import bpy
    import numpy as np
    if bpy.data.materials.get(CLIP):
        return CLIP
    col = clip_maps()
    n = col.shape[0]
    tex = np.ones((n, n, 4), np.float32)
    tex[:, :, :3] = col
    img = bpy.data.images.new('Texture_' + CLIP, width=n, height=n, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    mat = bpy.data.materials.new(CLIP)
    mat.use_nodes = True
    tree = mat.node_tree
    p = next(nd for nd in tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    probe = tree.nodes.new('ShaderNodeTexNoise')
    probe.inputs['Scale'].default_value = 300.0 / CLIP_TILE_M
    colour = tree.nodes.new('ShaderNodeTexImage')
    colour.image = img
    colour.extension = 'REPEAT'
    tree.links.new(colour.outputs['Color'], p.inputs['Base Color'])
    lin = [int(CLIP_SRGB[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in lin]
    p.inputs['Metallic'].default_value = 0.0
    p.inputs['Roughness'].default_value = CLIP_ROUGHNESS
    mat.diffuse_color = (*lin, 1)
    mat.roughness = CLIP_ROUGHNESS
    return CLIP


# --------------------------------------------------------------------------- grain coordinates
def _uv(along_m, across_m):
    ca, sa = math.cos(GRAIN_ANGLE), math.sin(GRAIN_ANGLE)
    return (along_m * ca - across_m * sa, along_m * sa + across_m * ca)


def profile_arc(poly, h):
    """Arc length (cm) round the closed profile, for the wrap of the long faces.

    The wrap starts at the back-bottom arris (y = 0, z = -h/2), which stands in the floor/wall
    corner and is never seen, and runs once round the section in profile order. Returns
    start[i] = arc length at profile vertex i and seg[i] = length of the edge i -> i + 1, so every
    long face spans exactly its own true width in grain space: the narrow top chamfer and its
    eased arrises get as much grain as their real width (no degenerate, stretched strip), and the
    grain runs on unbroken from the front face over the nosing onto the top and down the back."""
    n = len(poly)
    seam = min(range(n), key=lambda i: abs(poly[i][0]) + abs(poly[i][1] + h / 2))
    seg = [math.hypot(poly[(i + 1) % n][0] - poly[i][0], poly[(i + 1) % n][1] - poly[i][1])
           for i in range(n)]
    start = [0.0] * n
    acc = 0.0
    for k in range(n):
        i = (seam + k) % n
        start[i] = acc
        acc += seg[i]
    return start, seg


def end_coords(p, normal_x, d, h):
    """(along, across) in metres on a square-cut end face (the accepted earlier end mapping)."""
    x, y, z = p
    across = (z + h / 2) - (y + d)
    along = .137 + (-y if normal_x > 0 else y) / 100 * END_ALONG
    return along, across / 100 + .061


def grain_uv(me, verts_cm, poly, d, h):
    """Author the grain coordinates: U along the board, V = true arc length round the profile."""
    layer = me.uv_layers.get(AUTHORED_UV) or me.uv_layers.new(name=AUTHORED_UV)
    n = len(poly)
    start, seg = profile_arc(poly, h)
    for mp in me.polygons:
        loop_verts = [me.loops[li].vertex_index for li in mp.loop_indices]
        nrm = face_normal(verts_cm, loop_verts)
        nl = math.sqrt(_dot(nrm, nrm)) or 1.0
        if abs(nrm[0]) / nl > .5:
            for li, vi in zip(mp.loop_indices, loop_verts):
                layer.data[li].uv = _uv(*end_coords(verts_cm[vi], nrm[0], d, h))
            continue
        ids = {vi % n for vi in loop_verts}
        assert len(ids) == 2, ids
        i = next(j for j in ids if (j + 1) % n in ids)
        for li, vi in zip(mp.loop_indices, loop_verts):
            across = start[i] + (seg[i] if vi % n != i else 0.0)
            layer.data[li].uv = _uv(verts_cm[vi][0] / 100 + .137, across / 100 + .061)


def arc_at(poly, start, seg, y, z):
    """Arc length (cm) of the point of the closed profile nearest to (y, z): the grain V of a
    point on (or, inside a bevel, just within) the board's long surface. Ties keep the first
    segment in profile order, so the answer is a pure function of the coordinates."""
    n = len(poly)
    best = None
    for i in range(n):
        (y0, z0), (y1, z1) = poly[i], poly[(i + 1) % n]
        dy, dz = y1 - y0, z1 - z0
        ll = dy * dy + dz * dz
        t = 0.0 if ll <= 0 else max(0.0, min(1.0, ((y - y0) * dy + (z - z0) * dz) / ll))
        dist = (y0 + t * dy - y) ** 2 + (z0 + t * dz - z) ** 2
        if best is None or dist < best[0] - 1e-12:
            best = (dist, start[i] + t * seg[i])
    total = sum(seg)
    return 0.0 if best[1] >= total - 1e-9 else best[1]     # the seam itself is arc 0


def regrain_frozen(me, to_cm, poly, d, h):
    """Re-author the grain coordinates on the bevelled (frozen) board from vertex positions only.

    Reproducibility: the bevel modifier interpolates and averages the corner UVs of its vertex
    patches, and that average can come out one float bit different from build to build (two
    builds of the same source differed in 4 TEXCOORD_0 floats, 1.19e-7, on this board). The
    bevelled positions themselves are bit-stable, so every grain coordinate is recomputed here as
    a pure function of its vertex position and its face's orientation; nothing interpolated by
    the bevel is kept. The mapping is the same as before the bevel: square-cut end faces (and the
    half of each end-arris bevel that faces the end) keep the end mapping, every other face gets
    U along the board and V = arc length of the nearest point of the profile, i.e. the same
    continuous wrap, now also exact across the eased arrises. Returns, as a look check, the
    largest change from the bevel's interpolated coordinates (m) on long faces and on end faces,
    and how many face corners moved by more than 0.1 mm."""
    layer = me.uv_layers[AUTHORED_UV]
    start, seg = profile_arc(poly, h)
    total = sum(seg)
    co = [to_cm(v.co) for v in me.vertices]
    arc_cache = {}
    drift = [0.0, 0.0]
    moved = 0
    for mp in me.polygons:
        lis = list(mp.loop_indices)
        vids = [me.loops[li].vertex_index for li in lis]
        nrm = face_normal(co, vids)
        nl = math.sqrt(_dot(nrm, nrm)) or 1.0
        end = abs(nrm[0]) / nl > .5
        if end:
            uvs = [_uv(*end_coords(co[vi], nrm[0], d, h)) for vi in vids]
        else:
            arcs = []
            for vi in vids:
                if vi not in arc_cache:
                    arc_cache[vi] = arc_at(poly, start, seg, co[vi][1], co[vi][2])
                arcs.append(arc_cache[vi])
            if max(arcs) - min(arcs) > total / 2:      # face straddles the hidden wrap seam
                # Unwrap towards the side most of its corners lie on (ties: the back face's).
                low = sum(a < total / 2 for a in arcs)
                if 2 * low > len(arcs):
                    arcs = [a - total if a >= total / 2 else a for a in arcs]
                else:
                    arcs = [a + total if a < total / 2 else a for a in arcs]
            uvs = [_uv(co[vi][0] / 100 + .137, a / 100 + .061) for vi, a in zip(vids, arcs)]
        for li, uv in zip(lis, uvs):
            old = layer.data[li].uv
            change = max(abs(old[0] - uv[0]), abs(old[1] - uv[1]))
            drift[end] = max(drift[end], change)
            moved += change > 1e-4
            layer.data[li].uv = uv
    me.update()
    return drift[0], drift[1], moved


def weld_bevel_collisions(me, dist_m=1e-6):
    """Weld vertices the bevel left at the very same point, then check the frozen board.

    c14: at each cut end the eased end arrises (clamped to about 1.6 mm) and the two 0.6 mm edges
    of the narrow bottom chamfer meet in one corner of the end face; the overlap clamp lands two
    distinct bevel vertices exactly on top of each other there, so the triangulated end face held a
    zero-length edge and two zero-area fan triangles per end (QA: 4 degenerate triangles, and their
    undefined facet normals gave 6 opposed corner normals). Welding the coincident pair collapses
    that zero-length edge (nothing moves; the two zero-area triangles fold away and the faces round
    them keep their shape). Afterwards the board must still be a closed, consistently oriented
    solid with no zero-area face, or the build stops. Returns the number of vertices welded."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    before = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=dist_m)
    welded = before - len(bm.verts)
    bad = [f.index for f in bm.faces if f.calc_area() < 1e-12]
    assert not bad, ('zero-area faces left on the board', bad[:8])
    for ed in bm.edges:
        assert len(ed.link_faces) == 2, ('board not closed after weld', ed.index, len(ed.link_faces))
    bm.to_mesh(me)
    bm.free()
    me.update()
    co = [tuple(v.co) for v in me.vertices]
    check_closed(co, [tuple(p.vertices) for p in me.polygons])
    return welded


def freeze(ob):
    """Apply the object's modifiers into a plain mesh that keeps the original mesh name."""
    import bpy
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(graph), depsgraph=graph,
                                           preserve_all_data_layers=True)
    old = ob.data
    keep = old.name
    ob.modifiers.clear()
    ob.data = mesh
    bpy.data.meshes.remove(old)
    mesh.name = keep
    return mesh


# --------------------------------------------------------------------------- build
def fit_of(n, dims):
    """Scale and shift (metres) the runtime applies to this item when a parameter is edited."""
    ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
    return list(ref['fit_scale']), [r * v / 100 for r, v in zip(ref['fit_offset_relative'], dims)]


def _edge_attr(me, name, kind, values):
    attr = me.attributes.get(name) or me.attributes.new(name, kind, 'EDGE')
    attr.data.foreach_set('value', values)
    me.update()


def _triangulate_ngons(ob):
    tri = ob.modifiers.new('ngon_triangles', 'TRIANGULATE')
    tri.min_vertices = 5
    for attr, value in (('quad_method', 'BEAUTY'), ('ngon_method', 'BEAUTY')):
        if hasattr(tri, attr):
            setattr(tri, attr, value)


def build(n, b):
    W, D, H = [float(v) for v in b.dims]
    e = chamfer_leg(b.layout, D)
    scale, shift = fit_of(n, (W, D, H))
    raw = lambda q: tuple((q[k] / 100 - shift[k]) / scale[k] for k in range(3))
    ash_material()
    clip_material()
    for name, verts, faces, mat, (kind, roles) in parts(W, D, H, e):
        check_closed(verts, faces)
        assert signed_volume(verts, faces) > 0, name
        ob = b.create(name, [raw(v) for v in verts], faces, mat, False, recalc=False)
        me = ob.data
        mod = ob.modifiers.new('eased_arris', 'BEVEL')
        mod.segments = 2
        mod.profile = .7
        mod.use_clamp_overlap = True
        if kind == 'board':
            grain_uv(me, verts, profile(D, H, e)[0], D, H)
            weights = board_weights(verts, faces, roles)
            mod.width = BEVEL_CM / 100 / max(scale)
            _edge_attr(me, 'bevel_weight_edge', 'FLOAT',
                       [weights.get(frozenset((ed.vertices[0], ed.vertices[1])), 0.0) for ed in me.edges])
            mod.limit_method = 'WEIGHT'
            if hasattr(mod, 'edge_weight'):
                mod.edge_weight = 'bevel_weight_edge'
            # The end faces are concave n-gons; the glTF exporter cannot compute normal-map
            # tangents on n-gons, so they leave the build as triangles (quads stay quads).
            _triangulate_ngons(ob)
            # Freeze the bevel here and re-author the grain from the bevelled positions, so
            # the exported coordinates are identical on every build (see regrain_frozen).
            mesh = freeze(ob)
            welded = weld_bevel_collisions(mesh)
            print(f'INT-B-400 welded {welded} coincident bevel vertices on the board')
            to_cm = lambda q: tuple((q[k] * scale[k] + shift[k]) * 100 for k in range(3))
            long_mm, end_mm, moved = regrain_frozen(mesh, to_cm, profile(D, H, e)[0], D, H)
            print(f'INT-B-400 grain re-authored after bevel: {len(mesh.vertices)} verts, '
                  f'{len(mesh.polygons)} faces, {len(mesh.loops)} corners; max change long faces '
                  f'{long_mm * 1000:.4f} mm, end faces {end_mm * 1000:.4f} mm; {moved} corners moved > 0.1 mm')
        else:
            mod.width = CLIP_BEVEL_CM / 100 / max(scale)
            mod.limit_method = 'ANGLE'
            # 40 degrees: the block's 90-degree arrises and hole rims are eased, the 22.5-degree
            # facets of the 16-sided screw hole stay one smooth-reading tube.
            mod.angle_limit = math.radians(40)
            # Pentagon cap faces next to the block corners leave the build as triangles.
            _triangulate_ngons(ob)
