"""直踢脚线：白蜡木实木踢脚板（顶缘倒角、装饰线槽、底缘小倒角、背面卸力槽与卡扣槽）、隐藏式安装卡扣。

INT-B-400 skirting / straight. One straight run of solid oiled-ash skirting board, 215 x 2 x 10 cm by
default, as it stands on the floor against the wall: front = local -Y (the room side), back plane at
y = 0 (the wall face), the board centred on x and z, as the contract's wall mount (datum: back) says.

Profile (a real extruded cross-section, one closed solid, nothing stacked or overlapping):
  - top: a 45-degree chamfer on the front arris whose leg is the contract's 顶缘倒角宽 (layout
    detail, 0.4 cm), then a flat top to the wall;
  - front: one routed decorative groove (V-sided with a narrow flat bottom, 2 mm deep) about a
    quarter of the height below the top, as the accepted earlier recipe had;
  - bottom: a 1.5 mm chamfer on the front floor arris, which reads as a fine shadow line on the floor
    (it replaces the earlier separate, saturated dark "fillet" strip that overlapped the board);
  - back: a shallow relief kerf high up (stops the board cupping) and, lower down, a square clip
    channel for the concealed fixing clips.
Every exposed convex arris, including the four end arrises of each cut end, carries a small real
1.2 mm eased bevel (the groove lips 0.6 mm so the groove stays crisp); inner corners stay sharp, as
on a machined moulding. The ends are square cuts with eased arrises, which is how a straight run is
finished where it butts against a door casing or wall return; the grain continues round them.

Fixing: concealed polymer skirting clips, screwed to the wall in practice. Each clip's back face lies
on the wall plane y = 0 and it sits in the board's rear channel with 0.3 mm running clearance on its
other faces, so clip and board never share or cross a face. They are seen only from behind. Spacing
is about 50 cm, the end clips 12 cm in from each end; the count follows the length.

Timber: one generated, original pale-ash image (rift-sawn, nearly straight grain: uneven growth-ring
spacing, a dark open-pored earlywood band at each ring, short pore streaks along the grain, fibre
and only a very faint tonal drift, so the surface reads as continuous grain, not blotches) plus its
pore relief as a tangent normal map. The export bakes each material to one 1024 px tile with one
roughness; this finish sets a 0.40 m tile through a noise-scale probe, i.e. 25.6 px per cm, enough
for crisp grain in the 45 cm material shot. The image repeats every half tile (so the export's
half-tile crossfade leaves it unchanged); the grain runs along the block diagonal, so along the board
it repeats only every 28 cm and across every 14 cm (more than the board height). Grain coordinates are
authored (authored_m layer) as one continuous wrap round the profile: U along the board, V up the
front, over the chamfer and top and down the back; the end faces get their own mapping.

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
ASH_SRGB = (0.855, 0.778, 0.625)     # pale oiled ash, warm but light
CLIP_SRGB = 'c9c6bd'
ASH_ROUGHNESS = .55
CLIP_ROUGHNESS = .62
WOOD_TILE_M = 0.40                   # export bake tile of the ash finish (noise-scale probe)
WOOD_PX = 512                        # one period of the grain image = half a tile
RINGS = 40                           # growth rings per grain strand (14.1 cm across -> 3.5 mm)
GRAIN_ANGLE = math.pi / 4            # grain runs along the (1, 1) diagonal of the periodic block

BEVEL_CM = 0.12                      # eased arris
GROOVE_LIP_WEIGHT = .5               # groove lips: 0.6 mm
FINE_WEIGHT = .3                     # bottom chamfer edges: 0.36 mm (the chamfer face is 2.1 mm)
BOTTOM_CHAMFER_CM = 0.15
CLIP_LEN_CM = 4.0
CLIP_CLEAR_CM = 0.03
CLIP_BEVEL_CM = 0.08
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
        cv, cf = box(lo, hi)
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


def board_weights(verts, faces, roles):
    """Bevel weight per convex edge: 1 on arrises, less on groove/kerf lips and on the two edges
    of the narrow bottom chamfer (whose 2 mm face would otherwise be eaten from both sides)."""
    n = len(roles)
    weights = {}
    for edge in convex_edges(verts, faces):
        a, b = sorted(edge)
        if b == a + n:                       # long edge along the board
            weights[edge] = ROLE_WEIGHT[roles[a]]
        else:                                # end-face arris
            weights[edge] = min(ROLE_WEIGHT[roles[a % n]], ROLE_WEIGHT[roles[b % n]])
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
    # Rift-sawn ash is nearly straight-grained: uneven ring spacing across the strand, and the
    # rings drift by well under a ring width along the board.
    phase = (RINGS * s + 1.10 * np.sin(TAU * s + ph[0]) + .35 * np.sin(TAU * 2 * s + ph[1])
             + .08 * np.sin(TAU * t + ph[2]) + .04 * np.sin(TAU * V + ph[3])
             + .03 * np.sin(TAU * (3 * V - U) + ph[4]) + .025 * np.sin(TAU * (3 * U - V) + ph[9]))
    # Uneven growth: ring widths drawn from a log-normal spread (normalised so the strand still
    # holds exactly RINGS rings and stays periodic). The earlywood pore band has a near-constant
    # absolute width, so narrow rings read darker and wide rings show more pale latewood.
    widths = rng.lognormal(0, .45, RINGS)
    widths *= RINGS / widths.sum()
    starts = np.concatenate([[0.0], np.cumsum(widths)[:-1]])
    q = np.mod(phase, RINGS)
    ring = np.clip(np.searchsorted(starts, q.ravel(), side='right') - 1, 0, RINGS - 1).reshape(q.shape)
    into = q - starts[ring]
    left = widths[ring] - into
    amp = rng.uniform(.6, 1.35, RINGS)[ring]
    early = np.exp(-into / .17) * amp
    late = np.exp(-np.maximum(left, 0) / .05) * (.6 + .4 * amp)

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
    drift = (.010 * np.sin(TAU * t + ph[5]) + .010 * np.sin(TAU * s + ph[6])
             + .005 * np.sin(TAU * (2 * U + V) + ph[7]))
    shade = 1 - .30 * early - .12 * late - .13 * np.minimum(pores, 1.2) + .03 * fibre + drift

    def down(x):
        return x.reshape(n, ss, n, ss).mean(axis=(1, 3))
    shade = down(shade)
    relief = down(-(12e-6 * np.minimum(early, 1) + 20e-6 * np.minimum(pores, 1)))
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


def clip_material():
    import bpy
    if bpy.data.materials.get(CLIP):
        return CLIP
    mat = bpy.data.materials.new(CLIP)
    mat.use_nodes = True
    p = next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    lin = [int(CLIP_SRGB[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in lin]
    p.inputs['Base Color'].default_value = (*lin, 1)
    p.inputs['Metallic'].default_value = 0.0
    p.inputs['Roughness'].default_value = CLIP_ROUGHNESS
    mat.diffuse_color = (*lin, 1)
    mat.roughness = CLIP_ROUGHNESS
    return CLIP


# --------------------------------------------------------------------------- grain coordinates
def _uv(along_m, across_m):
    ca, sa = math.cos(GRAIN_ANGLE), math.sin(GRAIN_ANGLE)
    return (along_m * ca - across_m * sa, along_m * sa + across_m * ca)


def grain_coords(p, normal, d, h):
    """(along, across) in metres for a point p (cm) on a face with this normal.

    Long faces share one linear wrap: across = height above the floor minus the distance behind
    the front face, so the grain runs on unbroken from the front over the top and down the back.
    The square ends take their own (y, z) mapping, so their coordinates never degenerate."""
    x, y, z = p
    across = (z + h / 2) - (y + d)
    nl = math.sqrt(_dot(normal, normal)) or 1.0
    if abs(normal[0]) / nl > .5:
        along = .137 + (-y if normal[0] > 0 else y) / 100 * 3.1
        return along, across / 100 + .061
    return x / 100 + .137, across / 100 + .061


def grain_uv(me, verts_cm, d, h):
    layer = me.uv_layers.get(AUTHORED_UV) or me.uv_layers.new(name=AUTHORED_UV)
    for poly in me.polygons:
        loop_verts = [me.loops[li].vertex_index for li in poly.loop_indices]
        nrm = face_normal(verts_cm, loop_verts)
        for li, vi in zip(poly.loop_indices, loop_verts):
            layer.data[li].uv = _uv(*grain_coords(verts_cm[vi], nrm, d, h))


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
        assert signed_volume(verts, faces) > 0, name
        ob = b.create(name, [raw(v) for v in verts], faces, mat, False, recalc=False)
        me = ob.data
        mod = ob.modifiers.new('eased_arris', 'BEVEL')
        mod.segments = 2
        mod.profile = .7
        mod.use_clamp_overlap = True
        if kind == 'board':
            grain_uv(me, verts, D, H)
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
        else:
            mod.width = CLIP_BEVEL_CM / 100 / max(scale)
            mod.limit_method = 'ANGLE'
            mod.angle_limit = math.radians(30)
