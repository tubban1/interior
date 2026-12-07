"""直墙构件（成品墙段）：暖白抹灰墙身 + 浅色橡木踢脚底座，两者之间一道凹缝（阴影缝），顶面与两端均为抹灰收口。

A finished, free-standing straight wall segment, W (X) x D (Y) x H (Z), front = local -Y, standing
on the floor.  It replaces the shared recipe's open drywall cut (two thin plaster skins over a
visible galvanised track and studs) with a finished catalogue piece in the house style (warm white
+ light wood base):

* Wall body: ONE closed solid of warm-white matte plaster, full depth D, from the top of the shadow
  gap to the full height H.  Its top and both ends are plastered too, so no core or layer shows
  anywhere.  All arrises are eased with a real 4 mm round (3 segments, hardened normals).
* Shadow gap: under the plaster body the solid steps in by panel_thickness_cm on both faces for a
  1 cm tall neck, so a 1 cm high, panel_thickness_cm deep recessed groove runs along both faces and
  round the ends, the way a flush-skirting detail is built (the face boards stop above the base and
  the groove is as deep as the board is thick).  The neck is part of the same plaster solid.
* Base: a solid light-oak plinth, 8 cm high, full depth D and full length W, flush with both wall
  faces and both ends, standing on the floor.  2.5 mm eased arrises.  The plaster neck rests on its
  top face (opposite-facing contact only; nothing interpenetrates and no two parts share a
  same-facing plane over any area).

There is no hidden internal geometry (no studs, tracks or skins behind the visible faces): the
browser Viewer's shadow map and depth buffer have nothing near the faces to fight with.  The
materials are exported single-sided (closed solids, outward normals), so the Viewer's shadow pass
draws only the far side of each solid instead of the lit face itself.

Materials (one 1024 px tile each, single roughness):
* ivory_plaster (contract slot 墙面层, proposed default ivory_plaster): warm-white matte paint on
  plaster, roughness .82, with a very faint fine mottle (<= 3 cm features, about 2 % in tone) and a
  fine roller-stipple micro relief in a normal map.  The tile is periodic, covers 25 cm (about
  41 px per cm) and is box-projected by the exporter; it holds no feature large enough to show the
  repeat on a 2.4 m face.
* light_oak_plinth: an original procedural rift-sawn light oak (wandering growth rings,
  earlywood bands, pore streaks, fibre, slow tone drift) as a 512 px period tiled 2 x 2 in the
  1024 px image (20 px per cm), plus a matching normal map; grain runs along the plinth (X) and
  folds over its edges (authored UVs).

Parameters: width_cm / wall_length_cm (one shared end-to-end length), depth_cm and height_cm set the
envelope exactly (the plinth spans the full length and depth, the plaster the full length, depth
and height); panel_thickness_cm is the face-board thickness and sets the depth of the shadow-gap
groove on both faces.  Plinth height, gap height and edge rounds stay real-scale.

All sizes are centimetres in the finished frame, mapped back through the contract calibration so
the default fit and the calibrated fit used for edited parameters both land exactly on the
contract box [-W/2, -D/2, 0] .. [W/2, D/2, H].
"""
import hashlib
import json
import math
from pathlib import Path

PLINTH_H = 8.0          # oak base height
GAP_H = 1.0             # shadow-gap height above the base
PLASTER_EASE = 0.40     # plaster arris round (corner-bead radius)
OAK_EASE = 0.25         # oak arris round

PLASTER = 'ivory_plaster'
PLASTER_SRGB = 'ebe6da'
PLASTER_ROUGH = .82
OAK = 'light_oak_plinth'
OAK_SRGB = 'c8a678'
OAK_ROUGH = .55
AUTHORED_UV = 'authored_m'
TEX_PX = 1024
PLASTER_TILE_CM = 25.0  # export tile for a non-wood material without noise nodes
BLOCK_CM = 25.6         # physical size of one 512 px oak period


# ----------------------------------------------------------------------------- layout (cm)
def plan(w, d, h, t):
    """Parts as dicts: name, mat, x0, x1, closed (y, z) profile, ease (cm)."""
    t = max(.5, min(float(t), .45 * d))
    y0, y1 = -d / 2.0, d / 2.0
    zg, zb = PLINTH_H, PLINTH_H + GAP_H
    assert zb + 10.0 < h, 'wall too low for base and gap'
    body = [(y0 + t, zg), (y1 - t, zg), (y1 - t, zb), (y1, zb), (y1, h), (y0, h), (y0, zb), (y0 + t, zb)]
    plinth = [(y0, 0.0), (y1, 0.0), (y1, zg), (y0, zg)]
    return [
        dict(name='plastered_wall_body', mat='plaster', x0=-w / 2, x1=w / 2, profile=body, ease=PLASTER_EASE),
        dict(name='light_oak_base_plinth', mat='oak', x0=-w / 2, x1=w / 2, profile=plinth, ease=OAK_EASE),
    ]


def prism(part):
    """Closed prism: the (y, z) profile extruded along X. verts (cm), faces."""
    prof = part['profile']
    n = len(prof)
    verts = [(x, y, z) for x in (part['x0'], part['x1']) for y, z in prof]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return verts, faces


# ----------------------------------------------------------------------------- textures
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


def _band(rng, n, tile_cm, lo_cm, hi_cm, slope=0.0):
    """Periodic n x n noise holding only wavelengths lo_cm..hi_cm (soft edges), unit std."""
    import numpy as np
    f = np.fft.fftfreq(n) * n
    fx, fy = np.meshgrid(f, f)
    r = np.hypot(fx, fy)
    r[0, 0] = 1e-9
    lam = tile_cm / r
    lo = np.clip((lam - lo_cm * .8) / (lo_cm * .4), 0, 1)
    hi = np.clip((hi_cm * 1.25 - lam) / (hi_cm * .5), 0, 1)
    weight = lo * hi * r ** (-slope)
    weight[0, 0] = 0.0
    out = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * weight).real
    return out / max(out.std(), 1e-12)


def plaster_tile(seed=406, n=TEX_PX):
    """Linear colour (n, n, 3) and relief height (m) of one periodic 25 cm plaster tile."""
    import numpy as np
    rng = np.random.default_rng(seed)
    mottle = _band(rng, n, PLASTER_TILE_CM, .4, 3.0, .6)
    speck = _band(rng, n, PLASTER_TILE_CM, .06, .4, 0.0)
    warm = _band(rng, n, PLASTER_TILE_CM, .8, 3.0, .4)
    shade = 1 + .016 * mottle + .006 * speck
    tint = np.array(_lin(PLASTER_SRGB))
    col = tint[None, None, :] * shade[:, :, None] * (1 + .004 * warm[:, :, None] * np.array([1, 0, -1])[None, None, :])
    stipple = _band(rng, n, PLASTER_TILE_CM, .08, .5, .3)
    trowel = _band(rng, n, PLASTER_TILE_CM, .5, 2.5, .8)
    relief = 10e-6 * stipple + 16e-6 * trowel
    return np.clip(col, 0, 1), relief


def oak_block(seed=406, n=TEX_PX // 2, rings=60):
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
    shade = 1 - .32 * early - .10 * late - .26 * pores + .022 * fibre + tone
    shade = shade / shade.mean()
    tint = np.array(_lin(OAK_SRGB))
    dark = np.clip(1 - shade, -.3, 1)[:, :, None]
    col = tint[None, None, :] * shade[:, :, None] * (1 + dark * np.array([.04, -.02, -.40])[None, None, :])
    relief = -(14e-6 * np.minimum(early, 1) + 30e-6 * pores)
    return np.clip(col, 0, 1), relief


def _normal_rgb(relief, texel_m):
    import numpy as np
    su = (np.roll(relief, -1, axis=1) - np.roll(relief, 1, axis=1)) / (2 * texel_m)
    sv = (np.roll(relief, -1, axis=0) - np.roll(relief, 1, axis=0)) / (2 * texel_m)
    nrm = np.stack([-su, -sv, np.ones_like(su)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    return nrm * .5 + .5


def _textured_material(name, col_srgb, nrm_rgb, rough, mean_lin):
    import bpy
    import numpy as np
    size = col_srgb.shape[0]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    # Closed solids: export single-sided (glTF doubleSided false) so a WebGL shadow pass draws the
    # far side of each solid, not the lit face itself (no self-shadow speckle on the large faces).
    mat.use_backface_culling = True
    nt = mat.node_tree
    p = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED')
    tex = np.ones((size, size, 4), np.float32)
    tex[:, :, :3] = col_srgb
    img = bpy.data.images.new('Texture_' + name, width=size, height=size, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = img
    node.extension = 'REPEAT'
    nt.links.new(node.outputs['Color'], p.inputs['Base Color'])
    tex[:, :, :3] = nrm_rgb
    nimg = bpy.data.images.new('Relief_' + name, width=size, height=size, alpha=False, is_data=True)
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
    p.inputs['Roughness'].default_value = rough
    mat.diffuse_color = (*mean_lin, 1)
    return mat


def plaster_material():
    import numpy as np
    col, relief = plaster_tile()
    mean = [float(c) for c in col.reshape(-1, 3).mean(0)]
    return _textured_material(PLASTER, _to_srgb(col), _normal_rgb(relief, PLASTER_TILE_CM / 100 / col.shape[0]),
                              PLASTER_ROUGH, mean)


def oak_material():
    import numpy as np
    col, relief = oak_block()
    mean = [float(c) for c in col.reshape(-1, 3).mean(0)]
    nrm = _normal_rgb(relief, BLOCK_CM / 100 / col.shape[0])
    return _textured_material(OAK, np.tile(_to_srgb(col), (2, 2, 1)), np.tile(nrm, (2, 2, 1)), OAK_ROUGH, mean)


# ----------------------------------------------------------------------------- UVs
def export_frame(material, obname):
    tile, shift = PLASTER_TILE_CM / 100, (0.0, 0.0)
    try:
        from interior_engine.export import gltf_materials
        tile, shift = gltf_materials.tile_size_m(material), gltf_materials._offset(f'{obname}:0')
    except Exception:
        h = hashlib.sha256(f'{obname}:0'.encode('utf-8')).digest()
        shift = (h[0] / 255 * 2, h[1] / 255 * 2)
    return tile, shift


def plinth_uv(d, x, y, z, normal):
    """Grain coordinates (cm): U along the plinth (X), V folded round the section."""
    ax = max(range(3), key=lambda k: abs(normal[k]))
    if ax == 0:                     # end faces
        return y, z
    if ax == 2:
        if normal[2] > 0:
            return x, PLINTH_H + (y + d / 2)
        return x, -(y + d / 2)
    if normal[1] < 0:
        return x, z
    return x, PLINTH_H + d + (PLINTH_H - z)


def author_oak_uv(mesh, d, to_cm, tile, shift):
    layer = mesh.uv_layers.get(AUTHORED_UV) or mesh.uv_layers.new(name=AUTHORED_UV)
    seed = hashlib.sha256(b'406:light_oak_base_plinth').digest()
    ou, ov = seed[0] / 255.0, seed[1] / 255.0
    cos = [to_cm(v.co) for v in mesh.vertices]
    for poly in mesh.polygons:
        nrm = tuple(poly.normal)
        for li in poly.loop_indices:
            x, y, z = cos[mesh.loops[li].vertex_index]
            u, v = plinth_uv(d, x, y, z, nrm)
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
    t = float(b.params.get('panel_thickness_cm', 1.25))
    scale, shift = fit_of(n, b.dims)
    to_m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    to_cm = lambda co: tuple((co[k] * scale[k] + shift[k]) * 100 for k in range(3))
    mats = {'plaster': plaster_material(), 'oak': oak_material()}
    for part in plan(w, d, h, t):
        verts, faces = prism(part)
        mat = mats[part['mat']]
        ob = b.create(part['name'], [to_m(v) for v in verts], faces, mat.name, smooth=True, recalc=True)
        mod = ob.modifiers.new('eased_arris', 'BEVEL')
        mod.width = part['ease'] / 100 / max(scale)
        mod.segments = 3
        mod.profile = .5
        mod.limit_method = 'ANGLE'
        mod.angle_limit = math.radians(30)
        mod.use_clamp_overlap = True
        mod.harden_normals = True
        # Prism caps (n-gons) leave the build as triangles so the exporter can compute tangents.
        tri = ob.modifiers.new('ngon_triangles', 'TRIANGULATE')
        tri.min_vertices = 5
        for attr, value in (('quad_method', 'BEAUTY'), ('ngon_method', 'BEAUTY'), ('keep_custom_normals', True)):
            if hasattr(tri, attr):
                setattr(tri, attr, value)
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(graph), depsgraph=graph, preserve_all_data_layers=True)
        old = ob.data
        ob.modifiers.clear()
        ob.data = mesh
        if old.users == 0:
            bpy.data.meshes.remove(old)
        if part['mat'] == 'oak':
            tile, frame = export_frame(mat, ob.name)
            author_oak_uv(mesh, d, to_cm, tile, frame)
