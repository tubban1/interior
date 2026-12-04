"""直坡道（木面板）：浅色橡木横向坡面板、低端渐薄入口板、顶端水平平台板、暖白漆侧裙板与后立板。

A straight access ramp, width W (X) x run D (Y) x rise H (Z), low end at the front (local -Y), high
end at the back (+Y), standing on the floor.  It replaces the shared recipe's cast-concrete wedge
with a joinery ramp in the house style (warm white + light wood):

* The walking surface is a run of separate light-oak boards laid ACROSS the ramp (grain along X,
  the board length), each panel_thickness_cm thick, with 3 mm open joints between them that read
  as transverse anti-slip grooves.  Every board carries eased 2 mm arrises.
* Toe: the first boards are solid tapered lead-in boards that sit on the floor; the very first one
  ends in a 4 mm rounded lip at the front edge, so the deck feathers down to near flush with the
  floor instead of ending in a step.  From the first board whose underside is clear of the floor
  the boards have the full panel thickness and rest on the substructure.
* High end: the last board is a level landing board at the full height (the continuation of the
  upper floor), its rear face flush with the warm-white rear riser below it.
* Substructure: two warm-white painted side skirts (closing the sides of the wedge, set back 3 mm
  under the board ends as a shadow line), three hidden sloping joists and the rear riser.  Parts
  never share a face: supports stop 0.3 mm under the boards and the skirts 0.3 mm in front of the
  riser.

Material: the deck is an original procedural light oak (rift-sawn, gently wandering parallel
growth rings, ring-porous earlywood bands, pore streaks, fibre and a slow tone drift) generated
here as a 512 px period tiled 2 x 2 into one 1024 px image (the export's seamless pass cross-fades
with a half-tile roll, which a half-tile-periodic image passes unchanged), plus a matching normal
map.  One period covers 25.6 cm, about 20 texels per cm on the deck, and every board gets its own
offset into the image so neighbouring boards differ.  The board coordinates are authored in the
glTF step's AUTHORED_UV layer, so grain runs along each board and folds over its edges.  The
supports are a plain matte warm-white paint.

All sizes are centimetres in the finished frame and are mapped back through the contract
calibration, so the default fit and the calibrated fit used for edited parameters both land
exactly on the contract box [-W/2, -D/2, 0] .. [W/2, D/2, H].  width/depth/height set the outline
and the slope; panel_thickness_cm sets the board thickness (and with it how many lead-in boards
are tapered); board width, joints and bevels stay real-scale.
"""
import hashlib
import json
import math
from pathlib import Path

GAP = 0.30            # open joint between boards
BOARD_NOM = 13.7      # nominal board width (along Y)
NOSE = 0.40           # thickness of the lead-in lip at the very front
MIN_CLEAR = 0.60      # least underside height for a full-thickness board on the substructure
AIR = 0.03            # supports stop this far short of the parts they carry
SKIRT_T = 1.8         # side skirt thickness
SETBACK = 0.30        # skirt outer face behind the board ends (shadow line)
RISER_T = 1.8         # rear riser thickness
JOIST_W = 4.0
BOARD_BEVEL = 0.20
PAINT_BEVEL = 0.20

OAK = 'ramp_light_oak_board'
OAK_SRGB = 'c6a274'
OAK_ROUGH = .52
PAINT = 'ramp_warm_white_paint'
PAINT_SRGB = 'ebe5d8'
PAINT_ROUGH = .58
AUTHORED_UV = 'authored_m'
TEX_PX = 1024
BLOCK_CM = 25.6       # physical size of one 512 px texture period


# ----------------------------------------------------------------------------- layout (cm)
def plan(w, d, h, t):
    """Every part as dict(name, kind, x0, x1, profile [(y, z)...], top (a, za, b, zb) or None)."""
    t = max(1.0, min(float(t), .45 * h))
    y0, y1 = -d / 2.0, d / 2.0
    count = max(8, int(round((d + GAP) / (BOARD_NOM + GAP))))      # boards including the landing
    bw = (d - (count - 1) * GAP) / count
    run_end = y1 - bw - GAP                                          # back edge of the last sloping board
    slope = (h - NOSE) / (run_end - y0)

    def ztop(y):
        return min(h, NOSE + slope * (y - y0))

    parts = []
    first_full = None
    for k in range(count - 1):
        a = y0 + k * (bw + GAP)
        b = run_end if k == count - 2 else a + bw
        za, zb = ztop(a), ztop(b)
        if za - t >= MIN_CLEAR + AIR:
            if first_full is None:
                first_full = a
            prof = [(a, za - t), (b, zb - t), (b, zb), (a, za)]
            kind = 'board'
        else:
            prof = [(a, 0.0), (b, 0.0), (b, zb), (a, za)]
            kind = 'leadin'
        parts.append(dict(name=f'oak.{kind}.{k:02d}', kind=kind, x0=-w / 2, x1=w / 2, profile=prof,
                          top=(a, za, b, zb), mat=OAK, bevel=min(BOARD_BEVEL, .4 * za)))
    a = y1 - bw
    parts.append(dict(name='oak.landing.board', kind='landing', x0=-w / 2, x1=w / 2,
                      profile=[(a, h - t), (y1, h - t), (y1, h), (a, h)], top=(a, h, y1, h),
                      mat=OAK, bevel=BOARD_BEVEL))
    assert first_full is not None, 'no full-thickness board'
    ys = first_full
    ye = y1 - RISER_T - AIR
    support = [(ys, 0.0), (ye, 0.0), (ye, h - t - AIR), (run_end, h - t - AIR), (ys, ztop(ys) - t - AIR)]
    xo = w / 2 - SETBACK
    for side, (x0, x1) in (('left', (-xo, -xo + SKIRT_T)), ('right', (xo - SKIRT_T, xo))):
        parts.append(dict(name=f'painted.side.skirt.{side}', kind='skirt', x0=x0, x1=x1, profile=support,
                          top=None, mat=PAINT, bevel=PAINT_BEVEL))
    for j, c in enumerate((-w / 4, 0.0, w / 4)):
        parts.append(dict(name=f'sloping.joist.{j}', kind='joist', x0=c - JOIST_W / 2, x1=c + JOIST_W / 2,
                          profile=support, top=None, mat=PAINT, bevel=0.0))
    parts.append(dict(name='painted.rear.riser', kind='riser', x0=-xo, x1=xo,
                      profile=[(y1 - RISER_T, 0.0), (y1, 0.0), (y1, h - t - AIR), (y1 - RISER_T, h - t - AIR)],
                      top=None, mat=PAINT, bevel=PAINT_BEVEL))
    return parts


def prism(part):
    """Closed prism: the (y, z) profile extruded along X. verts (cm), faces."""
    prof = part['profile']
    n = len(prof)
    verts = [(x, y, z) for x in (part['x0'], part['x1']) for y, z in prof]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return verts, faces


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


def oak_block(seed=396, n=TEX_PX // 2, rings=58):
    """One periodic n x n period of rift-sawn light oak: linear colour (n, n, 3) and relief (m).

    Columns run along the grain (U), rows across it (V)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    tau = 2 * math.pi
    s = (np.arange(n, dtype=np.float64) + .5) / n
    U, V = np.meshgrid(s, s)
    ph = rng.uniform(0, tau, 16)
    wander = (.0100 * np.sin(tau * (U + .30 * np.sin(tau * V + ph[0])) + ph[1])
              + .0030 * np.sin(tau * (2 * U + V) + ph[2])
              + .0010 * np.sin(tau * (5 * U - 2 * V) + ph[3])
              + .0040 * np.sin(tau * 3 * V + ph[4]))
    width = rng.lognormal(0, .35, rings)
    width /= width.sum()
    start = np.concatenate([[0], np.cumsum(width)[:-1]])
    depth = rng.uniform(.65, 1.1, rings)
    q = np.mod(V + wander, 1.0)
    idx = np.clip(np.searchsorted(start, q.ravel(), side='right') - 1, 0, rings - 1).reshape(q.shape)
    into = (q - start[idx]) / width[idx]
    early = np.exp(-into / .26) * depth[idx]
    late = np.exp(-(1 - into) / .10) * .5

    def streaks(prob, length):
        hit = (rng.random((n, n)) < prob).astype(np.float64)
        run = np.zeros_like(hit)
        for k in range(length):
            run += np.roll(hit, k, axis=1)
        return np.minimum(run, 1.0)
    pores = streaks(.0015 + .022 * np.minimum(early, 1), 9) + .7 * streaks(.0004 + .006 * np.minimum(early, 1), 22)
    pores = np.minimum(pores, 1.3)
    m = 16
    coarse = rng.standard_normal((n, n // m))
    tt = np.arange(m) / m
    tt = tt * tt * (3 - 2 * tt)
    fibre = np.repeat(coarse, m, axis=1)
    fibre = fibre + (np.repeat(np.roll(coarse, -1, axis=1), m, axis=1) - fibre) * np.tile(tt, n // m)[None, :]
    fibre = (fibre + np.roll(fibre, 1, axis=0)) * .5
    tone = (.060 * np.sin(tau * V + ph[5]) + .020 * np.sin(tau * 2 * V + ph[6])
            + .012 * np.sin(tau * U + ph[7]) + .008 * np.sin(tau * (U + 2 * V) + ph[8]))
    shade = 1 - .34 * early - .10 * late - .28 * pores + .022 * fibre + tone
    shade = shade / shade.mean()
    tint = np.array(_lin(OAK_SRGB))
    dark = np.clip(1 - shade, -.3, 1)[:, :, None]
    col = tint[None, None, :] * shade[:, :, None] * (1 + dark * np.array([.04, -.02, -.40])[None, None, :])
    relief = -(14e-6 * np.minimum(early, 1) + 30e-6 * pores)
    return np.clip(col, 0, 1), relief


def oak_material():
    import bpy
    import numpy as np
    mat = bpy.data.materials.get(OAK)
    if mat is not None:
        return mat
    col, relief = oak_block()
    n = col.shape[0]
    mat = bpy.data.materials.new(OAK)
    mat.use_nodes = True
    nt = mat.node_tree
    p = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED')
    tex = np.ones((2 * n, 2 * n, 4), np.float32)
    tex[:, :, :3] = np.tile(_to_srgb(col), (2, 2, 1))
    img = bpy.data.images.new('Texture_' + OAK, width=2 * n, height=2 * n, alpha=False)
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
    nimg = bpy.data.images.new('Relief_' + OAK, width=2 * n, height=2 * n, alpha=False, is_data=True)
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
    p.inputs['Roughness'].default_value = OAK_ROUGH
    mean = [float(c) for c in col.reshape(-1, 3).mean(0)]
    mat.diffuse_color = (*mean, 1)
    return mat


def paint_material():
    import bpy
    mat = bpy.data.materials.get(PAINT)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(PAINT)
    mat.use_nodes = True
    p = next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    lin = _lin(PAINT_SRGB)
    p.inputs['Base Color'].default_value = (*lin, 1)
    p.inputs['Metallic'].default_value = 0.0
    p.inputs['Roughness'].default_value = PAINT_ROUGH
    mat.diffuse_color = (*lin, 1)
    return mat


# ----------------------------------------------------------------------------- UVs
def board_offset(name):
    h = hashlib.sha256(f'396:{name}'.encode()).digest()
    return h[0] / 255.0, h[1] / 255.0


def export_frame(material, obname):
    tile, shift = .25, (0.0, 0.0)
    try:
        from interior_engine.export import gltf_materials
        tile, shift = gltf_materials.tile_size_m(material), gltf_materials._offset(f'{obname}:0')
    except Exception:
        h = hashlib.sha256(f'{obname}:0'.encode('utf-8')).digest()
        shift = (h[0] / 255 * 2, h[1] / 255 * 2)
    return tile, shift


def board_uv(part, x, y, z, normal):
    """Grain coordinates (cm): U along the board (X), V across it, folded over every edge."""
    a, za, b, zb = part['top']
    yy = min(max(y, a), b)
    top = za + (zb - za) * (yy - a) / (b - a)
    ax = max(range(3), key=lambda k: abs(normal[k]))
    if ax == 2:
        return x, y
    if ax == 1:
        if normal[1] < 0:
            return x, a - (za - z)
        return x, b + (zb - z)
    sx = 1 if normal[0] > 0 else -1
    return x + sx * (top - z), y


def author_uv(mesh, part, to_cm, tile, shift):
    layer = mesh.uv_layers.get(AUTHORED_UV) or mesh.uv_layers.new(name=AUTHORED_UV)
    ou, ov = board_offset(part['name'])
    cos = [to_cm(v.co) for v in mesh.vertices]
    for poly in mesh.polygons:
        nrm = tuple(poly.normal)
        for li in poly.loop_indices:
            x, y, z = cos[mesh.loops[li].vertex_index]
            u, v = board_uv(part, x, y, z, nrm)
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
    t = float(b.params.get('panel_thickness_cm', 5.0))
    scale, shift = fit_of(n, b.dims)
    to_m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    to_cm = lambda co: tuple((co[k] * scale[k] + shift[k]) * 100 for k in range(3))
    oak = oak_material()
    paint_material()
    for part in plan(w, d, h, t):
        verts, faces = prism(part)
        ob = b.create(part['name'], [to_m(v) for v in verts], faces, part['mat'], recalc=True)
        if part['bevel'] > 0:
            mod = ob.modifiers.new('eased_arris', 'BEVEL')
            mod.width = part['bevel'] / 100 / max(scale)
            mod.segments = 2
            mod.limit_method = 'ANGLE'
            mod.angle_limit = math.radians(30)
            mod.use_clamp_overlap = True
        tri = ob.modifiers.new('ngon_triangles', 'TRIANGULATE')
        tri.min_vertices = 5
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(graph), depsgraph=graph, preserve_all_data_layers=True)
        ob.modifiers.clear()
        ob.data = mesh
        if part['top'] is not None:
            tile, frame = export_frame(oak, ob.name)
            author_uv(mesh, part, to_cm, tile, frame)
