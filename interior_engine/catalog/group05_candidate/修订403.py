"""齐平门槛：浅色实木橡木门槛板（两侧 2 cm 斜坡过渡、三道铣削防滑槽、倒圆棱边）+ 隐藏式透明阳极氧化铝卡扣底轨。

INT-B-403 threshold / flush. One solid light-oak threshold board, 90 x 15 x 1.4 cm by default, laid
in a door opening level with the finished floor on both sides. Width along X (across the opening),
depth along Y (through the door), height Z; the underside stands on the floor screed at z = 0 and
the contract box is [-W/2, -D/2, 0] .. [W/2, D/2, H].

Profile (one closed extruded section, no stacked or overlapping parts):
  - top: a flat tread, full height H, with three routed anti-slip grooves along the length (about
    3.8 mm wide and 2.2 mm deep, U-shaped with a rounded bottom). They are cut into the oak, so they
    read as real grooves with depth, not painted lines (the earlier recipe laid thin brushed-steel
    strips on the top, whose teal tint read as paint);
  - long edges: the contract's 2 cm edge transition band (layout detail 边部过渡带宽) is a straight
    ramp on each side, from the tread down to a 2.5 mm toe, so the board meets the floor finishes on
    both sides without a trip edge;
  - underside: flat on the floor, with one 2.4 cm x 4 mm channel along the length that takes the
    concealed base rail.
Every exposed convex arris carries a small real-scale eased bevel: 1.2 mm on the tread/ramp
transitions, the toe nose and the square-cut end arrises (the reviewers asked for softened ends and
top arrises), 0.6 mm on the groove lips and on the end arrises inside the grooves, 0.36 mm on the
floor-side arrises (so the toe meets the floor cleanly instead of with a hard black line). Inner
corners stay sharp, as on a machined profile.

Fixing: a concealed clear-anodised aluminium click rail (the contract's material slot 过门压条,
clear_anodized_aluminum) runs in the underside channel. Its underside stands on the floor; it keeps
0.3 mm running clearance to the channel walls and ceiling, so rail and board never share or cross a
face, and it stops 0.5 mm short of each board end. It shows only from below and as a small metal
section in the end faces.

Timber: one generated, original light oak image (rift-sawn, nearly straight grain) plus its pore
relief as a tangent normal map, warm and pale (Nordic oiled oak) to fit the warm-white / light-wood
brief. Oak figure: ring-porous earlywood bands with open pore dashes, darker latewood edges, faint
ray flecks, fibre and a slow tone drift; ring widths and ring prominence vary so it does not read
as a printed stripe. The export bakes each material to one 1024 px tile with one roughness; an
unconnected noise-scale probe sets a 0.46 m tile, i.e. about 22 px per cm. The image repeats every
half tile (so the export's half-tile crossfade leaves it unchanged) and the grain runs along the
block diagonal, so along the board it repeats only every 32.5 cm and across every 16.3 cm (the whole
tread and both ramps). Grain coordinates are authored (authored_m) as one continuous wrap round the
profile: U along the board (grain continuous along the 90 cm length), V the true arc length round
the section, so the ramps, nose and grooves get grain at their real width. End faces get the same
ring lines continued from the tread.

All lengths are centimetres in the finished frame and are mapped back through the contract
calibration, so the default fit and the calibrated fit used for edited parameters both land exactly
on the contract box. width_cm sets the length, depth_cm the board depth (the groove spacing follows
it), height_cm the thickness; the ramp band, toe, grooves, channel and bevels keep real size.
"""
import json
import math
from pathlib import Path

TAU = 2 * math.pi
AUTHORED_UV = 'authored_m'

OAK = 'threshold_light_oak'
RAIL = 'threshold_clear_anodized_rail'
OAK_SRGB = (0.785, 0.655, 0.468)     # light, warm oiled oak (golden, not bleached)
RAIL_SRGB = 'c3c6c1'
OAK_ROUGHNESS = .52
RAIL_ROUGHNESS = .36
WOOD_TILE_M = 0.46                   # export bake tile of the oak finish (noise-scale probe)
WOOD_PX = 512                        # one period of the grain image = half a tile
RINGS = 46                           # growth rings per grain strand (16.3 cm across -> 3.5 mm mean)
GRAIN_ANGLE = math.pi / 4            # grain runs along the (1, 1) diagonal of the periodic block

EDGE_BAND_CM = 2.0                   # contract detail 边部过渡带宽 (default)
TOE_CM = 0.25                        # height of the toe at the outer edge of each ramp
GROOVE_HALF = .19                    # half width of a groove at the top
GROOVE_DEPTH = .22
GROOVE_PITCH = .17                   # groove spacing as a fraction of the depth (as the old recipe)
CHANNEL_W = 2.4
CHANNEL_D = .4
RAIL_CLEAR = .03
RAIL_END = .05

BEVEL_CM = 0.12                      # eased arris
LIP_WEIGHT = .5                      # groove lips: 0.6 mm
FINE_WEIGHT = .3                     # floor-side arrises: 0.36 mm
RAIL_BEVEL_CM = 0.04


# --------------------------------------------------------------------------- dimensions
def edge_band(layout, d):
    e = EDGE_BAND_CM
    try:
        e = float(layout['detail']['default'])
    except Exception:
        pass
    return max(1.0, min(e, .2 * d))


def profile(d, h, e):
    """Closed cross-section (y, z) in cm, counter-clockwise seen from +X.

    Returns the points, a role per point (for the long edges through it) and a kind per segment
    i -> i + 1 (for the end-face arrises along it)."""
    a = d / 2
    toe = min(TOE_CM, .25 * h)
    cw, cd = CHANNEL_W / 2, min(CHANNEL_D, .4 * h)
    g = GROOVE_PITCH * d
    gh, gd = GROOVE_HALF, min(GROOVE_DEPTH, .18 * h)
    pts = [((-a, 0.0), 'fine', 'bottom'),
           ((-cw, 0.0), 'fine', 'channel'),
           ((-cw, cd), 'inner', 'channel'),
           ((cw, cd), 'inner', 'channel'),
           ((cw, 0.0), 'fine', 'bottom'),
           ((a, 0.0), 'fine', 'toe'),
           ((a, toe), 'arris', 'ramp'),
           ((a - e, h), 'arris', 'top')]
    for yc in (g, 0.0, -g):              # right to left along the tread
        pts += [((yc + gh, h), 'lip', 'groove'),
                ((yc + .75 * gh, h - .78 * gd), 'inner', 'groove'),
                ((yc + .38 * gh, h - gd), 'inner', 'groove'),
                ((yc - .38 * gh, h - gd), 'inner', 'groove'),
                ((yc - .75 * gh, h - .78 * gd), 'inner', 'groove'),
                ((yc - gh, h), 'lip', 'top')]
    pts += [((-a + e, h), 'arris', 'ramp'),
            ((-a, toe), 'arris', 'toe')]
    poly = [p for p, _, _ in pts]
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1])) / 2
    assert area > 0, area
    return poly, [r for _, r, _ in pts], [k for _, _, k in pts]


def extrude(poly, x0, x1):
    """Closed prism along X: verts (x, y, z) cm, faces outward."""
    n = len(poly)
    verts = [(x0, y, z) for y, z in poly] + [(x1, y, z) for y, z in poly]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return verts, faces


def box(lo, hi):
    verts = [(x, y, z) for z in (lo[2], hi[2]) for y in (lo[1], hi[1]) for x in (lo[0], hi[0])]
    faces = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return verts, faces


def parts(w, d, h, e):
    """[(name, verts cm, faces, material, kind)] for the board and the rail."""
    poly, roles, kinds = profile(d, h, e)
    verts, faces = extrude(poly, -w / 2, w / 2)
    out = [('threshold.board.light_oak', verts, faces, OAK, ('board', (poly, roles, kinds)))]
    cw, cd = CHANNEL_W / 2, min(CHANNEL_D, .4 * h)
    lo = (-w / 2 + RAIL_END, -cw + RAIL_CLEAR, 0.0)
    hi = (w / 2 - RAIL_END, cw - RAIL_CLEAR, cd - RAIL_CLEAR)
    rv, rf = box(lo, hi)
    out.append(('threshold.concealed.click_rail', rv, rf, RAIL, ('rail', None)))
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


ROLE_WEIGHT = {'arris': 1.0, 'lip': LIP_WEIGHT, 'inner': LIP_WEIGHT, 'fine': FINE_WEIGHT}
KIND_WEIGHT = {'top': 1.0, 'ramp': 1.0, 'toe': .5, 'groove': LIP_WEIGHT, 'bottom': FINE_WEIGHT,
               'channel': FINE_WEIGHT}


def board_weights(verts, faces, roles, kinds):
    """Bevel weight per convex edge: long edges by the profile vertex they pass through, end-face
    arrises by the profile segment they run along."""
    n = len(roles)
    weights = {}
    for edge in convex_edges(verts, faces):
        a, b = sorted(edge)
        if b == a + n:                       # long edge along the board
            weights[edge] = ROLE_WEIGHT[roles[a]]
        else:                                # end-face arris along segment i -> i + 1
            i, j = a % n, b % n
            seg = i if (i + 1) % n == j else j
            weights[edge] = KIND_WEIGHT[kinds[seg]]
    return weights


# --------------------------------------------------------------------------- timber image
def oak_maps(seed=403, n=WOOD_PX, ss=2):
    """One periodic block of pale rift-sawn oak: shade colour (n, n, 3) sRGB and relief (m).

    Rows are V, columns U. Grain runs along the (1, 1) diagonal; every term is periodic on the
    block, so the tiled image has no seams and survives the export's half-tile crossfade. The block
    is computed at ss x ss supersampling and box-filtered (anti-aliased diagonal lines)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    N = n * ss
    c = (np.arange(N, dtype=np.float64) + .5) / N
    U, V = np.meshgrid(c, c)
    s = V - U            # across the grain (one strand per unit)
    t = U + V            # along the grain
    ph = rng.uniform(0, TAU, 16)
    phase = (RINGS * s + 1.20 * np.sin(TAU * s + ph[0]) + .40 * np.sin(TAU * 2 * s + ph[1])
             + .16 * np.sin(TAU * t + ph[2]) + .10 * np.sin(TAU * (U + 2 * V) + ph[10])
             + .08 * np.sin(TAU * (2 * U + V) + ph[14]) + .06 * np.sin(TAU * V + ph[3])
             + .04 * np.sin(TAU * (3 * V - U) + ph[4]) + .04 * np.sin(TAU * (3 * U - V) + ph[9]))
    k = np.arange(RINGS)
    zones = np.exp(.50 * np.sin(TAU * 2 * k / RINGS + ph[11]) + .28 * np.sin(TAU * 5 * k / RINGS + ph[12]))
    widths = zones * rng.lognormal(0, .5, RINGS)
    widths *= RINGS / widths.sum()
    starts = np.concatenate([[0.0], np.cumsum(widths)[:-1]])
    q = np.mod(phase, RINGS)
    ring = np.clip(np.searchsorted(starts, q.ravel(), side='right') - 1, 0, RINGS - 1).reshape(q.shape)
    into = q - starts[ring]
    left = widths[ring] - into
    amp = (rng.uniform(.25, 1.0, RINGS) ** 1.2)[ring]
    # Oak is ring-porous: a distinct earlywood pore band, then pale latewood that darkens slightly
    # towards the next ring.
    early = np.exp(-into / .20) * amp
    late = np.exp(-np.maximum(left, 0) / .10) * (.4 + .6 * amp)

    def streak(field, length):
        acc = np.zeros_like(field)
        for j in range(length):
            acc += np.roll(field, (j, j), axis=(0, 1))
        return acc

    def widen(field):
        return np.maximum(field, np.roll(field, (1, -1), axis=(0, 1)))

    hits = (rng.random((N, N)) < (.0010 + .020 * np.minimum(early, 1))).astype(np.float64)
    pores = (np.minimum(widen(streak(hits, 10 * ss)), 1.0)
             + .5 * np.minimum(widen(streak((rng.random((N, N)) < .0004).astype(np.float64), 30 * ss)), 1.0))
    # Ray flecks: sparse short pale flakes along the grain (rift-sawn oak shows a few).
    rays = np.minimum(widen(widen(streak((rng.random((N, N)) < .00012).astype(np.float64), 16 * ss))), 1.0)
    fibre = streak(rng.standard_normal((N, N)), 24 * ss) / math.sqrt(24 * ss)
    fibre = (fibre + np.roll(fibre, 1, axis=1)) * .5
    drift = (.014 * np.sin(TAU * t + ph[5]) + .018 * np.sin(TAU * s + ph[6])
             + .010 * np.sin(TAU * 2 * s + ph[13]) + .006 * np.sin(TAU * (2 * U + V) + ph[7]))
    shade = (1 - .34 * early - .10 * late - .13 * np.minimum(pores, 1.2) + .04 * rays
             + .024 * fibre + drift)

    def down(x):
        return x.reshape(n, ss, n, ss).mean(axis=(1, 3))
    shade = down(shade)
    relief = down(-(10e-6 * np.minimum(early, 1) + 18e-6 * np.minimum(pores, 1)))
    shade = shade / shade.mean()
    warm = (1 - shade)[:, :, None] * np.array([-.10, 0.0, .07])[None, None, :]
    col = np.clip(np.array(OAK_SRGB)[None, None, :] * shade[:, :, None] - warm, 0, 1)
    return col.astype(np.float32), relief


def _lin(v):
    return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4


def oak_material():
    import bpy
    import numpy as np
    if bpy.data.materials.get(OAK):
        return OAK
    col, relief = oak_maps()
    n = col.shape[0]
    S = 2 * n
    tex = np.ones((S, S, 4), np.float32)
    tex[:, :, :3] = np.tile(col, (2, 2, 1))
    img = bpy.data.images.new('Texture_' + OAK, width=S, height=S, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    du = (WOOD_TILE_M / 2) / n
    su = (np.roll(relief, -1, axis=1) - np.roll(relief, 1, axis=1)) / (2 * du)
    sv = (np.roll(relief, -1, axis=0) - np.roll(relief, 1, axis=0)) / (2 * du)
    nrm = np.stack([-su, -sv, np.ones_like(su)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    tex[:, :, :3] = np.tile((nrm * .5 + .5).astype(np.float32), (2, 2, 1))
    bump = bpy.data.images.new('Relief_' + OAK, width=S, height=S, alpha=False, is_data=True)
    bump.colorspace_settings.name = 'Non-Color'
    bump.pixels.foreach_set(tex.ravel())
    bump.pack()
    mat = bpy.data.materials.new(OAK)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = next(nd for nd in tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    # The export sizes its bake tile from the first noise node (tile = 300 / scale m); this
    # unconnected probe sets 0.46 m. It feeds nothing and is dropped when the material is rebuilt.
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
    shader.inputs['Roughness'].default_value = OAK_ROUGHNESS
    lin = [_lin(v) for v in OAK_SRGB]
    mat.diffuse_color = (*lin, 1)
    mat.roughness = OAK_ROUGHNESS
    return OAK


def rail_material():
    import bpy
    if bpy.data.materials.get(RAIL):
        return RAIL
    mat = bpy.data.materials.new(RAIL)
    mat.use_nodes = True
    p = next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    lin = [_lin(int(RAIL_SRGB[i:i + 2], 16) / 255) for i in (0, 2, 4)]
    p.inputs['Base Color'].default_value = (*lin, 1)
    p.inputs['Metallic'].default_value = 1.0
    p.inputs['Roughness'].default_value = RAIL_ROUGHNESS
    mat.diffuse_color = (*lin, 1)
    mat.roughness = RAIL_ROUGHNESS
    return RAIL


# --------------------------------------------------------------------------- grain coordinates
def _uv(along_m, across_m):
    ca, sa = math.cos(GRAIN_ANGLE), math.sin(GRAIN_ANGLE)
    return (along_m * ca - across_m * sa, along_m * sa + across_m * ca)


def profile_arc(poly):
    """Arc length (cm) round the closed profile, starting at the channel's left ceiling corner
    (hidden under the board), so the wrap seam is never seen."""
    n = len(poly)
    seam = 2
    seg = [math.hypot(poly[(i + 1) % n][0] - poly[i][0], poly[(i + 1) % n][1] - poly[i][1])
           for i in range(n)]
    start = [0.0] * n
    acc = 0.0
    for k in range(n):
        i = (seam + k) % n
        start[i] = acc
        acc += seg[i]
    return start, seg


def grain_uv(me, verts_cm, poly):
    """U along the board, V = true arc length round the profile; end faces continue the tread's
    ring lines (across = position along Y as on the tread) with the pores compressed over Z."""
    layer = me.uv_layers.get(AUTHORED_UV) or me.uv_layers.new(name=AUTHORED_UV)
    n = len(poly)
    start, seg = profile_arc(poly)
    # On the tread the arc runs right to left (decreasing y); find its value at y = 0, z = top.
    top_ref = start[7] + (poly[7][0] - 0.0)
    for mp in me.polygons:
        loop_verts = [me.loops[li].vertex_index for li in mp.loop_indices]
        nrm = face_normal(verts_cm, loop_verts)
        nl = math.sqrt(_dot(nrm, nrm)) or 1.0
        if abs(nrm[0]) / nl > .5:
            for li, vi in zip(mp.loop_indices, loop_verts):
                x, y, z = verts_cm[vi]
                along = .137 + (x / 100) + z / 100 * 2.5 * (1 if nrm[0] > 0 else -1)
                layer.data[li].uv = _uv(along, (top_ref - y) / 100 + .061)
            continue
        ids = {vi % n for vi in loop_verts}
        assert len(ids) == 2, ids
        i = next(j for j in ids if (j + 1) % n in ids)
        for li, vi in zip(mp.loop_indices, loop_verts):
            across = start[i] + (seg[i] if vi % n != i else 0.0)
            layer.data[li].uv = _uv(verts_cm[vi][0] / 100 + .137, across / 100 + .061)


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
    e = edge_band(getattr(b, 'layout', None) or {}, D)
    scale, shift = fit_of(n, (W, D, H))
    raw = lambda q: tuple((q[k] / 100 - shift[k]) / scale[k] for k in range(3))
    oak_material()
    rail_material()
    for name, verts, faces, mat, (kind, extra) in parts(W, D, H, e):
        assert signed_volume(verts, faces) > 0, name
        ob = b.create(name, [raw(v) for v in verts], faces, mat, False, recalc=False)
        me = ob.data
        mod = ob.modifiers.new('eased_arris', 'BEVEL')
        mod.segments = 2
        mod.profile = .7
        mod.use_clamp_overlap = True
        if kind == 'board':
            poly, roles, kinds = extra
            grain_uv(me, verts, poly)
            weights = board_weights(verts, faces, roles, kinds)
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
            mod.width = RAIL_BEVEL_CM / 100 / max(scale)
            mod.limit_method = 'ANGLE'
            mod.angle_limit = math.radians(30)
