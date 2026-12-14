"""宽抽屉柜（两列六抽）：内嵌平齐抽面、实木车削木拉手、内收木踢脚，浅色油蜡白蜡木。

A wide chest of drawers, width W (X) x depth D (Y) x height H (Z), front towards local -Y, standing
on the floor.  It replaces the shared recipe (overlay fronts pushed into the carcass, chrome bar
pulls, dark-grey plinth, 256 px wavy grain) with a light Nordic / Japanese joinery chest:

* Carcass: a 2.2 cm top over two 1.9 cm sides, a 1.9 cm bottom panel between the sides, a 0.9 cm
  back panel set between the sides, and module_count - 1 vertical dividers.  All front edges are
  flush in one plane, so the carcass reads as a thin frame around the drawers.  Panels never
  share a face: every joint keeps 0.3 mm of air, which with the eased arrises reads as a fine
  joint line.
* Drawers: module_count columns of three inset, flush drawer fronts (1.9 cm), with an even
  3 mm reveal on every side (to the top, the bottom panel, the sides, the dividers and between
  drawers).  Behind each front is a drawer box (sides, back, bottom) on a pair of side runners;
  the box and runner length follow opening_envelope_cm (the designed full-extension travel),
  clamped to the carcass depth.
* Pulls: turned solid-wood knobs in the front material (one per drawer, two on fronts wider than
  75 cm), 2.5 cm proud; their faces define the front of the contract box.
* Plinth: a solid-wood plinth recessed 3.5 cm at the front and 2 cm at the sides and back.

Material: the front_material_ref slot (oiled_ash by default, or smoked_oak) dresses the carcass,
fronts, knobs and plinth.  It is an original procedural rift-sawn timber generated here (numpy):
ring-porous earlywood pore bands, sharp ring boundaries, short pore streaks, fibre and a slow
tone drift, plus a matching pore relief normal map, and one matte roughness (oiled, open pored).
One 512 px period is tiled 2 x 2 into the 1024 px image (the exporter's half-tile cross-fade then
leaves it unchanged).  One image spans 64 cm along the grain and 32 cm across it, i.e. 16 px/cm
along and 32 px/cm across the grain.  Grain coordinates are authored per part in the exporter's
"authored_m" layer, folded over every edge from the show face, with a per-part offset; grain runs
across the width on the top, fronts, bottom, back and plinth and vertically on the sides and
dividers.  Drawer boxes are a plain matte birch, runners plain zinc (both hidden).

All sizes are centimetres in the finished frame and are mapped back through the contract
calibration, so the default fit and the calibrated fit for edited parameters both land exactly
on the contract box [-W/2, -D/2, 0] .. [W/2, D/2, H].
"""
import hashlib
import json
import math
from pathlib import Path

AIR = 0.03            # clearance between parts that touch in reality
REVEAL = 0.30         # even gap around every drawer front
SIDE_T = 1.9          # carcass side / bottom / divider thickness
TOP_T = 2.2           # top thickness
BACK_T = 0.9          # back panel thickness
FRONT_T = 1.9         # drawer front thickness
PLINTH_H = 4.0        # plinth height (carcass underside)
PLINTH_FRONT = 3.5    # plinth set back behind the front plane
PLINTH_SIDE = 2.0     # plinth set in from the sides and the back
KNOB_P = 2.5          # knob projection in front of the drawer fronts
KNOB_SEAT = 0.10      # knob spigot seated into the front
KNOB_SEG = 28
KNOB_R = 1.15         # radial scale of the turned profile (head diameter 3.8 cm)
BOX_T = 1.2           # drawer box side / back thickness
BOX_BOTTOM_T = 0.8
RUN_GAP = 1.3         # runner space each side of a drawer box
ROWS = 3

CARCASS_BEVEL = 0.15
FRONT_BEVEL = 0.20
PLINTH_BEVEL = 0.12

AUTHORED_UV = 'authored_m'
TEX_PX = 1024
ALONG_CM = 64.0       # image span along the grain
ACROSS_CM = 32.0      # image span across the grain

WOODS = {
    'oiled_ash': dict(srgb='d6c09c', rough=.62, seed=3451, rings=54, early=.30, late=.09, pore=.28,
                      relief=(12e-6, 32e-6), shift=(.06, -.03, -.16)),
    'smoked_oak': dict(srgb='7f6347', rough=.58, seed=3452, rings=40, early=.26, late=.08, pore=.30,
                       relief=(14e-6, 34e-6), shift=(.06, -.03, -.16)),
}
BIRCH = ('Interior/drawer_box_birch', 'dccdb0', .72, 0.0)
ZINC = ('Interior/drawer_runner_zinc', 'a8adac', .42, .78)


# ----------------------------------------------------------------------------- layout (cm)
def layout(w, d, h, cols, envelope):
    """Every part: dict(name, kind 'box'|'knob', lo, hi or centre, mat, bevel, grain)."""
    cols = max(1, int(cols))
    y_front = -d / 2 + KNOB_P                 # flush front plane of carcass and drawers
    y_back = d / 2
    z_bot = PLINTH_H
    z_top = h - TOP_T
    parts = []

    def box(name, lo, hi, mat, bevel, grain):
        assert all(b - a > 1e-6 for a, b in zip(lo, hi)), name
        parts.append(dict(name=name, kind='box', lo=tuple(lo), hi=tuple(hi), mat=mat, bevel=bevel, grain=grain))

    wood = 'wood'
    box('carcass.top', (-w / 2, y_front, z_top), (w / 2, y_back, h), wood, CARCASS_BEVEL, (0, 2, 1))
    box('carcass.side.left', (-w / 2, y_front, z_bot), (-w / 2 + SIDE_T, y_back, z_top - AIR), wood, CARCASS_BEVEL, (2, 0, -1))
    box('carcass.side.right', (w / 2 - SIDE_T, y_front, z_bot), (w / 2, y_back, z_top - AIR), wood, CARCASS_BEVEL, (2, 0, 1))
    xi0, xi1 = -w / 2 + SIDE_T, w / 2 - SIDE_T
    y_back_in = y_back - BACK_T
    box('carcass.back', (xi0 + AIR, y_back_in, z_bot), (xi1 - AIR, y_back, z_top - AIR), wood, CARCASS_BEVEL, (0, 1, 1))
    box('carcass.bottom', (xi0 + AIR, y_front, z_bot), (xi1 - AIR, y_back_in - AIR, z_bot + SIDE_T), wood, CARCASS_BEVEL, (0, 2, -1))
    box('plinth', (-w / 2 + PLINTH_SIDE, y_front + PLINTH_FRONT, 0.0), (w / 2 - PLINTH_SIDE, y_back - PLINTH_SIDE, z_bot - AIR),
        wood, PLINTH_BEVEL, (0, 1, -1))

    z_open0 = z_bot + SIDE_T                  # drawer zone between bottom panel and top
    z_open1 = z_top
    cw = (xi1 - xi0 - (cols - 1) * SIDE_T) / cols
    fh = (z_open1 - z_open0 - (ROWS + 1) * REVEAL) / ROWS
    for j in range(cols - 1):
        xd = xi0 + (j + 1) * cw + j * SIDE_T
        box(f'carcass.divider.{j}', (xd, y_front, z_open0 + AIR), (xd + SIDE_T, y_back_in - AIR, z_top - AIR),
            wood, CARCASS_BEVEL, (2, 0, -1))

    y_box0 = y_front + FRONT_T + AIR
    inner = (y_back_in - AIR) - y_box0
    length = max(20.0, min(float(envelope), inner - 0.6))
    for j in range(cols):
        c0 = xi0 + j * (cw + SIDE_T)
        c1 = c0 + cw
        fw = cw - 2 * REVEAL
        for k in range(ROWS):
            z0 = z_open0 + REVEAL + k * (fh + REVEAL)
            z1 = z0 + fh
            tag = f'{j}.{k}'
            box(f'drawer.front.{tag}', (c0 + REVEAL, y_front, z0), (c1 - REVEAL, y_front + FRONT_T, z1),
                wood, FRONT_BEVEL, (0, 1, -1))
            xc = (c0 + c1) / 2
            knobs = [xc] if fw < 75 else [xc - fw * .25, xc + fw * .25]
            for q, xk in enumerate(knobs):
                parts.append(dict(name=f'drawer.knob.{tag}.{q}', kind='knob', centre=(xk, y_front, (z0 + z1) / 2), mat=wood))
            # drawer box and runners (hidden behind the front)
            bx0, bx1 = c0 + RUN_GAP, c1 - RUN_GAP
            bz0, bz1 = z0 + 1.2, z1 - 2.5
            yb1 = y_box0 + length
            box(f'drawer.box.side.{tag}.l', (bx0, y_box0, bz0), (bx0 + BOX_T, yb1, bz1), 'birch', 0, None)
            box(f'drawer.box.side.{tag}.r', (bx1 - BOX_T, y_box0, bz0), (bx1, yb1, bz1), 'birch', 0, None)
            box(f'drawer.box.back.{tag}', (bx0 + BOX_T + AIR, yb1 - BOX_T, bz0), (bx1 - BOX_T - AIR, yb1, bz1), 'birch', 0, None)
            box(f'drawer.box.bottom.{tag}', (bx0 + BOX_T + AIR, y_box0, bz0), (bx1 - BOX_T - AIR, yb1 - BOX_T - AIR, bz0 + BOX_BOTTOM_T),
                'birch', 0, None)
            rz = bz0 + .45 * (bz1 - bz0)
            for side, (ra, rb) in (('l', (c0 + AIR, bx0 - AIR)), ('r', (bx1 + AIR, c1 - AIR))):
                box(f'drawer.runner.{tag}.{side}', (ra, y_box0 + .5, rz - 1.75), (rb, yb1 - .5, rz + 1.75), 'zinc', 0, None)
    return parts


def box_mesh(lo, hi):
    vs = [(x, y, z) for z in (lo[2], hi[2]) for y in (lo[1], hi[1]) for x in (lo[0], hi[0])]
    fs = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return vs, fs


# Turned knob profile (radius, distance in front of the drawer face), cm; ends on the axis.
KNOB_PROFILE = [(0.0, -KNOB_SEAT), (0.95, -KNOB_SEAT), (0.97, 0.12), (0.86, 0.35), (0.74, 0.62), (0.72, 0.85),
                (0.82, 1.08), (1.10, 1.32), (1.42, 1.55), (1.60, 1.78), (1.64, 1.98), (1.56, 2.18),
                (1.36, 2.33), (1.02, 2.44), (0.55, 2.49), (0.0, KNOB_P)]


def knob_mesh(centre):
    cx, cy, cz = centre
    verts, rings, faces = [], [], []
    for r, t in KNOB_PROFILE:
        if r == 0:
            rings.append([len(verts)])
            verts.append((cx, cy - t, cz))
            continue
        ring = []
        for j in range(KNOB_SEG):
            a = 2 * math.pi * j / KNOB_SEG
            ring.append(len(verts))
            verts.append((cx + KNOB_R * r * math.cos(a), cy - t, cz + KNOB_R * r * math.sin(a)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for j in range(KNOB_SEG):
            k = (j + 1) % KNOB_SEG
            f = list(dict.fromkeys([a[j % len(a)], a[k % len(a)], b[k % len(b)], b[j % len(b)]]))
            if len(f) >= 3:
                faces.append(tuple(f))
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


def wood_block(spec, n=TEX_PX // 2):
    """One periodic n x n period of rift-sawn timber: linear colour (n, n, 3), relief (m).

    Columns run along the grain (U), rows across it (V)."""
    import numpy as np
    rng = np.random.default_rng(spec['seed'])
    tau = 2 * math.pi
    s = (np.arange(n, dtype=np.float64) + .5) / n
    U, V = np.meshgrid(s, s)
    ph = rng.uniform(0, tau, 16)
    wander = (.016 * np.sin(tau * (U + .25 * np.sin(tau * V + ph[0])) + ph[1])
              + .005 * np.sin(tau * (2 * U + V) + ph[2])
              + .0015 * np.sin(tau * (5 * U - 2 * V) + ph[3])
              + .006 * np.sin(tau * 2 * V + ph[4]))
    rings = spec['rings']
    width = rng.lognormal(0, .32, rings)
    width /= width.sum()
    start = np.concatenate([[0], np.cumsum(width)[:-1]])
    depth = rng.uniform(.7, 1.1, rings)
    q = np.mod(V + wander, 1.0)
    idx = np.clip(np.searchsorted(start, q.ravel(), side='right') - 1, 0, rings - 1).reshape(q.shape)
    into = (q - start[idx]) / width[idx]
    early = np.exp(-into / .28) * depth[idx]
    late = np.exp(-(1 - into) / .07) * .5

    def streaks(prob, length):
        hit = (rng.random((n, n)) < prob).astype(np.float64)
        run = np.zeros_like(hit)
        for k in range(length):
            run += np.roll(hit, k, axis=1)
        return np.minimum(run, 1.0)
    e1 = np.minimum(early, 1)
    pores = streaks(.002 + .030 * e1, 4) + .6 * streaks(.0005 + .008 * e1, 9)
    pores = np.minimum(pores, 1.3)
    m = 16
    coarse = rng.standard_normal((n, n // m))
    tt = np.arange(m) / m
    tt = tt * tt * (3 - 2 * tt)
    fibre = np.repeat(coarse, m, axis=1)
    fibre = fibre + (np.repeat(np.roll(coarse, -1, axis=1), m, axis=1) - fibre) * np.tile(tt, n // m)[None, :]
    fibre = (fibre + np.roll(fibre, 1, axis=0)) * .5
    tone = (.014 * np.sin(tau * V + ph[5]) + .008 * np.sin(tau * 2 * V + ph[6])
            + .010 * np.sin(tau * U + ph[7]) + .006 * np.sin(tau * (U + 2 * V) + ph[8]))
    shade = 1 - spec['early'] * early - spec['late'] * late - spec['pore'] * pores + .02 * fibre + tone
    shade = shade / shade.mean()
    tint = np.array(_lin(spec['srgb']))
    dark = np.clip(1 - shade, -.3, 1)[:, :, None]
    col = tint[None, None, :] * shade[:, :, None] * (1 + dark * np.array(spec['shift'])[None, None, :])
    relief = -(spec['relief'][0] * e1 + spec['relief'][1] * pores)
    return np.clip(col, 0, 1), relief


def wood_material(ref):
    import bpy
    import numpy as np
    spec = WOODS.get(ref, WOODS['oiled_ash'])
    name = 'Interior/' + (ref if ref in WOODS else 'oiled_ash')
    mat = bpy.data.materials.get(name)
    if mat is not None and mat.get('revision_345'):
        return mat
    if mat is not None:
        mat.name = name + '.shared_recipe'
    col, relief = wood_block(spec)
    n = col.shape[0]
    mat = bpy.data.materials.new(name)
    mat['revision_345'] = 1
    mat.use_nodes = True
    nt = mat.node_tree
    p = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED')
    tex = np.ones((2 * n, 2 * n, 4), np.float32)
    tex[:, :, :3] = np.tile(_to_srgb(col), (2, 2, 1))
    key = name.split('/', 1)[1]
    img = bpy.data.images.new('Texture_345_' + key, width=2 * n, height=2 * n, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = img
    node.extension = 'REPEAT'
    nt.links.new(node.outputs['Color'], p.inputs['Base Color'])
    du = ALONG_CM / 2 / 100 / n
    dv = ACROSS_CM / 2 / 100 / n
    su = (np.roll(relief, -1, axis=1) - np.roll(relief, 1, axis=1)) / (2 * du)
    sv = (np.roll(relief, -1, axis=0) - np.roll(relief, 1, axis=0)) / (2 * dv)
    nrm = np.stack([-su, -sv, np.ones_like(su)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    tex[:, :, :3] = np.tile(nrm * .5 + .5, (2, 2, 1))
    nimg = bpy.data.images.new('Relief_345_' + key, width=2 * n, height=2 * n, alpha=False, is_data=True)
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
    p.inputs['Roughness'].default_value = spec['rough']
    mean = [float(c) for c in col.reshape(-1, 3).mean(0)]
    mat.diffuse_color = (*mean, 1)
    return mat


def plain_material(spec):
    import bpy
    name, srgb, rough, metal = spec
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    p = next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    lin = _lin(srgb)
    p.inputs['Base Color'].default_value = (*lin, 1)
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rough
    mat.diffuse_color = (*lin, 1)
    return mat


# ----------------------------------------------------------------------------- UVs
def part_offset(name):
    h = hashlib.sha256(f'345:{name}'.encode()).digest()
    return h[0] / 255.0, h[1] / 255.0


def export_frame(material, obname):
    tile, shift = .5, (0.0, 0.0)
    try:
        from interior_engine.export import gltf_materials
        tile, shift = gltf_materials.tile_size_m(material), gltf_materials._offset(f'{obname}:0')
    except Exception:
        h = hashlib.sha256(f'{obname}:0'.encode('utf-8')).digest()
        shift = (h[0] / 255 * 2, h[1] / 255 * 2)
    return tile, shift


def board_uv(part, p, normal):
    """Grain coordinates (cm): U along the grain axis, V across, folded over edges from the show face."""
    g, a, sign = part['grain']
    b = 3 - g - a
    lo, hi = part['lo'], part['hi']
    show = hi[a] if sign > 0 else lo[a]
    depth = abs(p[a] - show)
    ax = max(range(3), key=lambda k: abs(normal[k]))
    u, v = p[g], p[b]
    if ax == b:
        v = hi[b] + depth if normal[b] > 0 else lo[b] - depth
    elif ax == g:
        u = hi[g] + depth if normal[g] > 0 else lo[g] - depth
    return u, v


def knob_uv(p, normal):
    ax = max(range(3), key=lambda k: abs(normal[k]))
    if ax == 2:
        return p[0], p[1]
    if ax == 0:
        return p[1], p[2]
    return p[0], p[2]


def author_uv(mesh, part, to_cm, tile, shift):
    layer = mesh.uv_layers.get(AUTHORED_UV) or mesh.uv_layers.new(name=AUTHORED_UV)
    ou, ov = part_offset(part['name'])
    cos = [to_cm(v.co) for v in mesh.vertices]
    for poly in mesh.polygons:
        nrm = tuple(poly.normal)
        for li in poly.loop_indices:
            p = cos[mesh.loops[li].vertex_index]
            u, v = board_uv(part, p, nrm) if part['kind'] == 'box' else knob_uv(p, nrm)
            U = u / ALONG_CM + ou
            V = v / ACROSS_CM + ov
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
    cols = int(b.params.get('module_count', 2))
    envelope = float(b.params.get('opening_envelope_cm', 41.0))
    ref = str(b.params.get('front_material_ref', 'oiled_ash'))
    scale, shift = fit_of(n, b.dims)
    to_m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    to_cm = lambda co: tuple((co[k] * scale[k] + shift[k]) * 100 for k in range(3))
    wood = wood_material(ref)
    names = {'wood': wood.name, 'birch': plain_material(BIRCH).name, 'zinc': plain_material(ZINC).name}
    for part in layout(w, d, h, cols, envelope):
        if part['kind'] == 'box':
            verts, faces = box_mesh(part['lo'], part['hi'])
            ob = b.create(part['name'], [to_m(v) for v in verts], faces, names[part['mat']], recalc=True)
        else:
            verts, faces = knob_mesh(part['centre'])
            ob = b.create(part['name'], [to_m(v) for v in verts], faces, names[part['mat']], smooth=True, recalc=True)
        if part['kind'] == 'box' and part['bevel'] > 0:
            mod = ob.modifiers.new('eased_arris', 'BEVEL')
            mod.width = part['bevel'] / 100 / max(scale)
            mod.segments = 3 if part['bevel'] >= FRONT_BEVEL else 2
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
        if part['mat'] == 'wood':
            tile, frame = export_frame(wood, ob.name)
            author_uv(ob.data, part, to_cm, tile, frame)
