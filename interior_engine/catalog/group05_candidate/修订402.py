"""直跑楼梯（白蜡木）：两根按踏步实际坡度开齿的斜梁、带圆润踏步鼻的踏板与踢面板、嵌入式防滑条。

A straight-run stair, width W (X) x run D (Y) x rise H (Z), standing on the floor, foot of the flight
at the front (local -Y), top tread at the back (+Y) with its walking surface at the full height H.
It replaces the shared recipe, whose two sloping stringer boards did not follow the pitch of the steps
and showed through the treads as triangular wedges on the lower steps.

Layout, all real-scale centimetres:
* The rise drives the number of steps: n = round(H / 16.8) rises (11 at the default 184 cm, about
  16.7 cm each). Every rise ends on a tread, the last one being the top tread whose walking surface is
  the arrival level H (the last-step landing point). The going is G = (D - nosing - riser) / n, so the
  front of the first nosing is at the front of the box and the back of the top tread at its back.
* Treads: full width W, panel_thickness_cm thick, with a 2.5 cm nosing over the riser below. Front
  edges carry 4.5 mm rounded arrises, the rest 2.5 mm. A 14 mm wide, 4 mm deep groove 3 cm behind each
  nosing holds a flush graphite anti-slip insert (0.3 mm clear of the groove, 0.2 mm below the surface).
* Risers: 18 mm closed riser boards set back 1.2 cm from the tread ends. Riser k stands on the back
  of tread k-1 and carries the front of tread k (the first one stands on the floor).
* Stringers: two 4.4 cm cut stringers, outer faces 7 cm inside the tread ends. Their saw-tooth top
  is derived from the same rise and going as the steps: every horizontal seat lies 0.3 mm under its
  tread and every plumb cut 0.3 mm behind its riser, so nothing rises above the walking surface on
  any step. Below the notches the stringer keeps a 10 cm waist parallel to the pitch; it bears on the
  floor behind the first riser and ends in a plumb cut under the back of the top tread.
* Parts never share a face: supports stop 0.3 mm short of the parts they carry, tread backs stop
  2 mm in front of the riser back faces, inserts are 0.2 mm below the tread surface.
* The flight has no balustrade: a guard or handrail would rise above the top tread and so above the
  contract height H. It is a stair flight to be combined with a separate guard.

Material: one original procedural light oiled ash for treads, risers and stringers (so risers match
the treads), straight rift-sawn grain with ring-porous earlywood pore bands, latewood, pore streaks and
fibre, generated here as a 512 px period tiled 2 x 2 into one 1024 px image (the export's seamless
pass leaves a half-tile-periodic image unchanged) plus a matching normal map. One period is 16 cm:
32 texels per cm. Every part has its own grain coordinates in the glTF step's AUTHORED_UV layer
(grain along the treads and risers, along the pitch on the stringers, folded over the edges) and its
own offset into the image. The inserts are a plain matte graphite.

All sizes are centimetres in the finished frame and are mapped back through the contract calibration,
so the default fit and the calibrated fit used for edited parameters both land exactly on the contract
box [-W/2, -D/2, 0] .. [W/2, D/2, H]. width sets the tread length, depth the going, height the rise
(and the step count), panel_thickness_cm the tread thickness.
"""
import hashlib
import json
import math
from pathlib import Path

RISE_NOM = 16.8        # target rise; the step count follows the height
NOSE = 2.5             # nosing projection past the riser face
RISER_T = 1.8          # riser board thickness
RISER_END = 1.2        # riser ends set back from the tread ends
TREAD_BACK = 0.2       # tread back stops this far in front of the riser back face
AIR = 0.03             # supports stop this far short of the parts they carry
STRINGER_T = 4.4
STRINGER_IN = 7.0      # stringer outer face inside the tread ends
WAIST = 10.0           # stringer depth under the notch corners, square to the pitch
STRINGER_BACK = 0.5    # plumb cut inside the back of the top tread
GROOVE_AT = 3.0        # anti-slip groove front edge behind the nosing
GROOVE_W = 1.4
GROOVE_D = 0.4
INSERT_CLEAR = 0.03
INSERT_RECESS = 0.02
INSERT_END = 0.2       # insert ends inside the tread ends

TREAD_BEVEL = 0.45     # weight 1 (nosing); other tread edges use the weights below
W_NOSE, W_EDGE, W_LIP, W_GROOVE = 1.0, .55, .22, 0.0
RISER_BEVEL = 0.20
STRINGER_BEVEL = 0.30
INSERT_BEVEL = 0.05

ASH = 'stair_oiled_ash_board'
ASH_SRGB = 'cbae86'
ASH_ROUGH = .50
INSERT = 'stair_graphite_antislip_insert'
INSERT_SRGB = '595b5a'
INSERT_ROUGH = .88
AUTHORED_UV = 'authored_m'
TEX_PX = 1024
BLOCK_CM = 16.0        # physical size of one 512 px texture period


# ----------------------------------------------------------------------------- layout (cm)
def steps(d, h):
    n = max(3, int(round(h / RISE_NOM)))
    return n, h / n, (d - NOSE - RISER_T) / n


def plan(w, d, h, t):
    """Every part as dict(name, kind, x0, x1, profile [(y, z)...], mat, bevel, weights, grain)."""
    n, R, G = steps(d, h)
    t = max(1.0, min(float(t), R - 4.0))
    y0 = -d / 2.0
    yf = lambda j: y0 + j * G                       # nosing front of tread j
    parts = []
    for j in range(n):
        zt = (j + 1) * R
        zb = zt - t
        a = yf(j)
        b = d / 2.0 if j == n - 1 else a + G + NOSE + RISER_T - TREAD_BACK
        g0, g1 = a + GROOVE_AT, a + GROOVE_AT + GROOVE_W
        prof = [(a, zb), (b, zb), (b, zt), (g1, zt), (g1, zt - GROOVE_D), (g0, zt - GROOVE_D), (g0, zt), (a, zt)]
        longw = [W_NOSE, W_EDGE, W_EDGE, W_LIP, W_GROOVE, W_GROOVE, W_LIP, W_NOSE]
        capw = [W_EDGE, W_EDGE, W_EDGE, W_LIP, W_LIP, W_LIP, W_EDGE, W_EDGE]
        parts.append(dict(name=f'ash.tread.{j:02d}', kind='tread', x0=-w / 2, x1=w / 2, profile=prof,
                          mat=ASH, bevel=TREAD_BEVEL, segments=3, weights=(longw, capw),
                          grain=('x', a, b, zb, zt)))
        c = INSERT_CLEAR
        parts.append(dict(name=f'antislip.insert.{j:02d}', kind='insert', x0=-w / 2 + INSERT_END,
                          x1=w / 2 - INSERT_END,
                          profile=[(g0 + c, zt - GROOVE_D + c), (g1 - c, zt - GROOVE_D + c),
                                   (g1 - c, zt - INSERT_RECESS), (g0 + c, zt - INSERT_RECESS)],
                          mat=INSERT, bevel=INSERT_BEVEL, segments=1, weights=None, grain=None))
        ra = yf(j) + NOSE
        rb = ra + RISER_T
        r0 = 0.0 if j == 0 else j * R + AIR
        r1 = zb - AIR
        parts.append(dict(name=f'ash.riser.{j:02d}', kind='riser', x0=-w / 2 + RISER_END, x1=w / 2 - RISER_END,
                          profile=[(ra, r0), (rb, r0), (rb, r1), (ra, r1)], mat=ASH, bevel=RISER_BEVEL,
                          segments=2, weights=None, grain=('xv', ra, rb, r0, r1)))
    # Cut stringer: seats under every tread, plumb cuts behind every riser.
    yc = [yf(j) + NOSE + RISER_T + AIR for j in range(n)]
    zs = [(j + 1) * R - t - AIR for j in range(n)]
    y_end = d / 2.0 - STRINGER_BACK
    slope = R / G
    theta = math.atan2(R, G)
    drop = WAIST / math.cos(theta)
    corner_y, corner_z = yc[1], zs[0]                  # notch corners lie on this pitch line
    zbot = lambda y: corner_z + (y - corner_y) * slope - drop
    y_foot = corner_y + (drop - corner_z) / slope
    assert yc[0] + 3.0 < y_foot < y_end - 3.0, (yc[0], y_foot, y_end)
    prof = [(yc[0], 0.0), (y_foot, 0.0), (y_end, zbot(y_end)), (y_end, zs[n - 1])]
    for j in range(n - 1, 0, -1):
        prof += [(yc[j], zs[j]), (yc[j], zs[j - 1])]
    prof.append((yc[0], zs[0]))
    assert zbot(y_end) < zs[n - 1] - 3.0
    xo = w / 2 - STRINGER_IN
    for side, (x0, x1) in (('left', (-xo, -xo + STRINGER_T)), ('right', (xo - STRINGER_T, xo))):
        parts.append(dict(name=f'ash.cut.stringer.{side}', kind='stringer', x0=x0, x1=x1, profile=prof,
                          mat=ASH, bevel=STRINGER_BEVEL, segments=2, weights=None,
                          grain=('pitch', theta, -xo if side == 'left' else xo, -1 if side == 'left' else 1)))
    return parts


def prism(part):
    """Closed prism: the (y, z) profile extruded along X. verts (cm), faces."""
    prof = part['profile']
    n = len(prof)
    verts = [(x, y, z) for x in (part['x0'], part['x1']) for y, z in prof]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return verts, faces


def edge_weights(part, edges):
    """Bevel weight per mesh edge (pairs of prism vertex indices)."""
    longw, capw = part['weights']
    n = len(part['profile'])
    out = []
    for a, b in edges:
        ia, ib = a % n, b % n
        if a // n != b // n:
            out.append(longw[ia])
        else:
            lo, hi = min(ia, ib), max(ia, ib)
            seg = hi if (lo == 0 and hi == n - 1) else lo
            out.append(capw[seg])
    return out


# ----------------------------------------------------------------------------- grain coordinates
def grain_uv(part, x, y, z, normal):
    """Grain coordinates (cm): U along the grain, V across it, folded over the edges."""
    g = part['grain']
    ax = max(range(3), key=lambda k: abs(normal[k]))
    if g[0] == 'x':                                    # tread: grain along X, face up
        _, a, b, zb, zt = g
        if ax == 2:
            return x, y
        if ax == 1:
            return (x, a - (zt - z)) if normal[1] < 0 else (x, b + (zt - z))
        sx = 1 if normal[0] > 0 else -1
        return x + sx * (zt - z), y
    if g[0] == 'xv':                                   # riser: grain along X, face to the front
        _, a, b, z0, z1 = g
        if ax == 1:
            return x, z
        if ax == 2:
            return (x, z1 + (y - a)) if normal[2] > 0 else (x, z0 - (y - a))
        sx = 1 if normal[0] > 0 else -1
        return x + sx * (y - a), z
    _, theta, xo, so = g                               # stringer: grain along the pitch
    c, s = math.cos(theta), math.sin(theta)
    u = y * c + z * s
    v = -y * s + z * c
    if ax == 0:
        return u, v
    return u, v + so * (x - xo)


def part_offset(name):
    h = hashlib.sha256(f'402:{name}'.encode()).digest()
    return h[0] / 255.0, h[1] / 255.0


# ----------------------------------------------------------------------------- material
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


def ash_block(seed=402, n=TEX_PX // 2, rings=40):
    """One periodic n x n period of rift-sawn ash: linear colour (n, n, 3) and relief (m).

    Columns run along the grain (U), rows across it (V)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    tau = 2 * math.pi
    s = (np.arange(n, dtype=np.float64) + .5) / n
    U, V = np.meshgrid(s, s)
    ph = rng.uniform(0, tau, 16)
    wander = (.0070 * np.sin(tau * (U + .25 * np.sin(tau * V + ph[0])) + ph[1])
              + .0035 * np.sin(tau * (2 * U + V) + ph[2])
              + .0012 * np.sin(tau * (4 * U - V) + ph[3])
              + .0030 * np.sin(tau * 2 * V + ph[4]))
    width = rng.lognormal(0, .30, rings)
    width /= width.sum()
    start = np.concatenate([[0], np.cumsum(width)[:-1]])
    depth = rng.uniform(.70, 1.15, rings)
    q = np.mod(V + wander, 1.0)
    idx = np.clip(np.searchsorted(start, q.ravel(), side='right') - 1, 0, rings - 1).reshape(q.shape)
    into = (q - start[idx]) / width[idx]
    early = np.clip(1.0 - into / .38, 0, 1) ** 1.4 * depth[idx]      # ring-porous earlywood band
    late = np.exp(-(1 - into) / .07) * .6                             # dense latewood at the ring end

    def streaks(prob, length):
        hit = (rng.random((n, n)) < prob).astype(np.float64)
        run = np.zeros_like(hit)
        for k in range(length):
            run += np.roll(hit, k, axis=1)
        return np.minimum(run, 1.0)
    pores = (streaks(.002 + .040 * np.minimum(early, 1), 7)
             + .6 * streaks(.0005 + .010 * np.minimum(early, 1), 18)
             + .20 * streaks(.0006, 30))
    pores = np.minimum(pores, 1.4)
    m = 16
    coarse = rng.standard_normal((n, n // m))
    tt = np.arange(m) / m
    tt = tt * tt * (3 - 2 * tt)
    fibre = np.repeat(coarse, m, axis=1)
    fibre = fibre + (np.repeat(np.roll(coarse, -1, axis=1), m, axis=1) - fibre) * np.tile(tt, n // m)[None, :]
    fibre = (fibre + np.roll(fibre, 1, axis=0)) * .5
    tone = (.060 * np.sin(tau * V + ph[5]) + .018 * np.sin(tau * 2 * V + ph[6])
            + .012 * np.sin(tau * U + ph[7]) + .008 * np.sin(tau * (U + 2 * V) + ph[8]))
    shade = 1 - .28 * early - .14 * late - .22 * pores + .020 * fibre + tone
    shade = shade / shade.mean()
    tint = np.array(_lin(ASH_SRGB))
    dark = np.clip(1 - shade, -.3, 1)[:, :, None]
    col = tint[None, None, :] * shade[:, :, None] * (1 + dark * np.array([.05, -.03, -.38])[None, None, :])
    relief = -(10e-6 * np.minimum(early, 1) + 28e-6 * np.minimum(pores, 1))
    return np.clip(col, 0, 1), relief


def ash_material():
    import bpy
    import numpy as np
    mat = bpy.data.materials.get(ASH)
    if mat is not None and any(nd.type == 'TEX_IMAGE' for nd in mat.node_tree.nodes):
        return mat
    col, relief = ash_block()
    n = col.shape[0]
    mat = mat or bpy.data.materials.new(ASH)
    mat.use_nodes = True
    nt = mat.node_tree
    p = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED')
    tex = np.ones((2 * n, 2 * n, 4), np.float32)
    tex[:, :, :3] = np.tile(_to_srgb(col), (2, 2, 1))
    img = bpy.data.images.new('Texture_' + ASH, width=2 * n, height=2 * n, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = img
    node.extension = 'REPEAT'
    nt.links.new(node.outputs['Color'], p.inputs['Base Color'])
    dx = BLOCK_CM / 100 / n
    su = (np.roll(relief, -1, axis=1) - np.roll(relief, 1, axis=1)) / (2 * dx)
    sv = (np.roll(relief, -1, axis=0) - np.roll(relief, 1, axis=0)) / (2 * dx)
    nrm = np.stack([-su, -sv, np.ones_like(su)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    tex[:, :, :3] = np.tile(nrm * .5 + .5, (2, 2, 1))
    nimg = bpy.data.images.new('Relief_' + ASH, width=2 * n, height=2 * n, alpha=False, is_data=True)
    nimg.colorspace_settings.name = 'Non-Color'
    nimg.pixels.foreach_set(tex.ravel())
    nimg.pack()
    nnode = nt.nodes.new('ShaderNodeTexImage')
    nnode.image = nimg
    nnode.extension = 'REPEAT'
    nmap = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(nnode.outputs['Color'], nmap.inputs['Color'])
    nt.links.new(nmap.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Metallic'].default_value = 0.0
    p.inputs['Roughness'].default_value = ASH_ROUGH
    mean = [float(c) for c in col.reshape(-1, 3).mean(0)]
    mat.diffuse_color = (*mean, 1)
    return mat


def plain_material(name, srgb, rough):
    import bpy
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    p = next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    lin = _lin(srgb)
    p.inputs['Base Color'].default_value = (*lin, 1)
    p.inputs['Metallic'].default_value = 0.0
    p.inputs['Roughness'].default_value = rough
    mat.diffuse_color = (*lin, 1)
    return mat


# ----------------------------------------------------------------------------- UVs
def export_frame(material, obname):
    tile, shift = .25, (0.0, 0.0)
    try:
        from interior_engine.export import gltf_materials
        tile, shift = gltf_materials.tile_size_m(material), gltf_materials._offset(f'{obname}:0')
    except Exception:
        h = hashlib.sha256(f'{obname}:0'.encode('utf-8')).digest()
        shift = (h[0] / 255 * 2, h[1] / 255 * 2)
    return tile, shift


def author_uv(mesh, part, to_cm, tile, shift):
    layer = mesh.uv_layers.get(AUTHORED_UV) or mesh.uv_layers.new(name=AUTHORED_UV)
    ou, ov = part_offset(part['name'])
    cos = [to_cm(v.co) for v in mesh.vertices]
    for poly in mesh.polygons:
        nrm = tuple(poly.normal)
        for li in poly.loop_indices:
            x, y, z = cos[mesh.loops[li].vertex_index]
            u, v = grain_uv(part, x, y, z, nrm)
            U = .5 * u / BLOCK_CM + ou
            V = .5 * v / BLOCK_CM + ov
            layer.data[li].uv = ((U - shift[0]) * tile, (V - shift[1]) * tile)


# ----------------------------------------------------------------------------- build
def fit_of(n, dims):
    scale, shift = [1., 1., 1.], [0., 0., 0.]
    try:
        ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
        scale = list(ref['fit_scale'])
        shift = [r * v / 100 for r, v in zip(ref['fit_offset_relative'], dims)]
    except (OSError, KeyError, ValueError):
        pass
    return scale, shift


def build(n, b):
    import bpy
    w, d, h = [float(v) for v in b.dims]
    t = float(b.params.get('panel_thickness_cm', 4.0))
    scale, shift = fit_of(n, b.dims)
    to_m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    to_cm = lambda co: tuple((co[k] * scale[k] + shift[k]) * 100 for k in range(3))
    ash = ash_material()
    plain_material(INSERT, INSERT_SRGB, INSERT_ROUGH)
    for part in plan(w, d, h, t):
        verts, faces = prism(part)
        ob = b.create(part['name'], [to_m(v) for v in verts], faces, part['mat'], recalc=True)
        me = ob.data
        mod = ob.modifiers.new('eased_arris', 'BEVEL')
        mod.width = part['bevel'] / 100 / max(scale)
        mod.segments = part['segments']
        mod.use_clamp_overlap = True
        mod.harden_normals = False
        if part['weights'] is not None:
            values = edge_weights(part, [tuple(e.vertices) for e in me.edges])
            attr = me.attributes.get('bevel_weight_edge') or me.attributes.new('bevel_weight_edge', 'FLOAT', 'EDGE')
            attr.data.foreach_set('value', values)
            me.update()
            mod.limit_method = 'WEIGHT'
            if hasattr(mod, 'edge_weight'):
                mod.edge_weight = 'bevel_weight_edge'
        else:
            mod.limit_method = 'ANGLE'
            mod.angle_limit = math.radians(25)
        tri = ob.modifiers.new('ngon_triangles', 'TRIANGULATE')
        tri.min_vertices = 5
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(graph), depsgraph=graph, preserve_all_data_layers=True)
        ob.modifiers.clear()
        ob.data = mesh
        if part['grain'] is not None:
            tile, frame = export_frame(ash, ob.name)
            author_uv(mesh, part, to_cm, tile, frame)
