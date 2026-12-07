"""直墙构件（成品墙段）：暖白抹灰墙身 + 凸出墙面的浅色橡木踢脚底座，两端为面层板/墙芯分层的接缝企口。

A finished, free-standing straight wall segment, W (X) x D (Y) x H (Z), front = local -Y, standing
on the floor.  It replaces the shared recipe's open drywall cut (two thin plaster skins over a
visible galvanised track and studs) with a finished catalogue piece in the house style (warm white
+ light wood base):

* Wall body: ONE closed solid of warm-white matte plaster, from the top of the skirting to the full
  height H, the full length W and D - 2 x 1.0 cm deep (the skirting stands 1.0 cm proud of both
  plaster faces).  Both long top arrises carry a real rounded corner bead (up to 1.0 cm radius,
  never more than the face-board thickness allows, 4 segments); every other arris is eased with a
  4 mm round (bevel, hardened normals).
* End joints: each end shows how the segment is built and joins its neighbour.  The two face
  boards (panel_thickness_cm thick, plastered) run to the end of the segment, while the core
  between them stops 1.2 cm short, leaving a full-height joint channel (for the connecting spline
  or the neighbouring segment's sealant joint).  The channel is part of the same plaster solid
  (hand-built closed mesh, no boolean), so nothing interpenetrates.
* Base: a solid light-oak skirting, 8 cm high, the full depth D and full length W, 1.0 cm proud of
  both wall faces and flush with both ends (segments butt end to end).  Its exposed top arrises
  are rounded (5 mm) in the profile, the rest eased 2.5 mm.  The plaster body rests on its flat
  top (opposite-facing contact only; no two parts share a same-facing plane over any area).

There is no hidden internal geometry (no studs, tracks or skins behind the visible faces).  The
materials are exported single-sided (closed solids, outward normals).

Materials (one 1024 px tile each, single roughness):
* ivory_plaster (contract slot 墙面层, proposed default ivory_plaster): warm-white matte paint on
  plaster, roughness .82, with a very faint fine mottle (<= 3 cm features, about 2 % in tone) and a
  fine roller-stipple micro relief in a normal map.  The tile is periodic, covers 25 cm (about
  41 px per cm) and is box-projected by the exporter.
* light_oak_plinth: an original procedural plain-sawn light oak (wandering growth rings with a
  porous earlywood band, a thin latewood line, per-ring tone, 1-4 cm lighter/darker streaks that
  run along the board, pore streaks, fibre) as a 512 px period tiled 2 x 2 in the 1024 px image
  (20 px per cm, 25.6 cm period).  The exporter cross-fades every tile with itself rolled by half
  a tile, so the period must be exactly half the image to stay crisp.  Grain runs along the
  skirting (X) with a 1.4 degree run-out, so each 25.6 cm repeat samples a different band of the
  tile and the repeat does not line up along the 2.4 m board; it folds continuously over the
  rounded top arrises (authored UVs, arc-length mapped).

Parameters: width_cm / wall_length_cm (one shared end-to-end length), depth_cm and height_cm set the
envelope exactly (the skirting spans the full length and depth, the plaster the full length and
height); panel_thickness_cm is the face-board thickness: it sets the width of the two plastered
board edges on each end face (either side of the joint channel) and limits the top corner-bead
radius.  Skirting height and projection, channel depth and edge rounds stay real-scale.

All sizes are centimetres in the finished frame, mapped back through the contract calibration so
the default fit and the calibrated fit used for edited parameters both land exactly on the
contract box [-W/2, -D/2, 0] .. [W/2, D/2, H].
"""
import hashlib
import json
import math
from pathlib import Path

PLINTH_H = 8.0          # oak skirting height
PROUD = 1.0             # skirting projection beyond each plaster face
JOINT_E = 1.2           # depth of the end joint channel (core set back from the face boards)
TOP_R = 1.0             # corner-bead radius on the two long top arrises (max)
TOP_SEGS = 4
PLASTER_EASE = 0.40     # remaining plaster arrises (bevel modifier)
OAK_TOP_R = 0.50        # rounded top arrises of the skirting (in the profile)
OAK_TOP_SEGS = 3
OAK_EASE = 0.25         # remaining oak arrises (bevel modifier)
RUN_OUT = 0.025         # grain run-out (rad): breaks the visible tile repeat along the board

PLASTER = 'ivory_plaster'
PLASTER_SRGB = 'ebe6da'
PLASTER_ROUGH = .82
OAK = 'light_oak_plinth'
OAK_SRGB = 'c9a77a'
OAK_ROUGH = .55
AUTHORED_UV = 'authored_m'
TEX_PX = 1024
PLASTER_TILE_CM = 25.0  # export tile for a non-wood material without noise nodes
BLOCK_CM = 25.6         # physical size of one 512 px oak period


# ----------------------------------------------------------------------------- layout (cm)
def _arc(cy, cz, r, a0, a1, segs):
    """Points on a circle (y, z) from angle a0 to a1, excluding both ends."""
    return [(cy + r * math.cos(a0 + (a1 - a0) * k / segs), cz + r * math.sin(a0 + (a1 - a0) * k / segs))
            for k in range(1, segs)]


def body_chains(d, h, t):
    """Plaster section as two chains (front board side, back board side), each running from the
    bottom inner corner round the outer face to the top inner corner; mirrored front/back."""
    db = d - 2 * PROUD
    t = max(.5, min(float(t), .3 * db))
    r = max(.2, min(TOP_R, t - .25))
    yf, zb = -db / 2, PLINTH_H
    front = [(yf + t, zb), (yf, zb), (yf, h - r)]
    front += _arc(yf + r, h - r, r, math.pi, math.pi / 2, TOP_SEGS)
    front += [(yf + r, h), (yf + t, h)]
    back = [(-y, z) for y, z in reversed(front)]
    return front, back, t, r


def body_mesh(w, d, h, t):
    """Closed plaster solid with a joint channel JOINT_E deep at both ends. verts (cm), faces."""
    front, back, t, r = body_chains(d, h, t)
    sect = front + back
    n, m = len(sect), len(front)
    xe = w / 2
    xc = xe - JOINT_E
    verts = [(-xc, y, z) for y, z in sect] + [(xc, y, z) for y, z in sect]
    cl, cr = list(range(n)), list(range(n, 2 * n))
    ends = {}
    for side, x in (('l', -xe), ('r', xe)):
        for name, chain in (('f', front), ('b', back)):
            ends[side + name] = list(range(len(verts), len(verts) + m))
            verts += [(x, y, z) for y, z in chain]
    faces = [(cl[i], cl[(i + 1) % n], cr[(i + 1) % n], cr[i]) for i in range(n)]
    for side, core in (('l', cl), ('r', cr)):
        for name, off in (('f', 0), ('b', m)):
            e = ends[side + name]
            faces += [(core[off + j], core[off + j + 1], e[j + 1], e[j]) for j in range(m - 1)]
            faces.append((core[off + m - 1], core[off], e[0], e[m - 1]))      # board edge facing the channel
            faces.append(tuple(e))                                            # board end face
        faces.append((core[0], core[m - 1], core[m], core[2 * m - 1]))        # channel back (core end)
    return verts, outward(verts, faces)


def outward(verts, faces):
    """Orient the faces of a closed manifold consistently, with outward normals."""
    faces = [list(f) for f in faces]
    owner = {}
    for fi, f in enumerate(faces):
        for a, b in zip(f, f[1:] + f[:1]):
            owner.setdefault(frozenset((a, b)), []).append(fi)
    done, stack = {0}, [0]
    while stack:
        fi = stack.pop()
        f = faces[fi]
        for a, b in zip(f, f[1:] + f[:1]):
            for gi in owner[frozenset((a, b))]:
                if gi in done:
                    continue
                g = faces[gi]
                if any((g[k], g[(k + 1) % len(g)]) == (a, b) for k in range(len(g))):
                    g.reverse()
                done.add(gi)
                stack.append(gi)
    vol = 0.0
    for f in faces:
        for i in range(1, len(f) - 1):
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = verts[f[0]], verts[f[i]], verts[f[i + 1]]
            vol += ax * (by * cz - bz * cy) - ay * (bx * cz - bz * cx) + az * (bx * cy - by * cx)
    return [tuple(reversed(f)) if vol < 0 else tuple(f) for f in faces]


def plinth_profile(d):
    rr = OAK_TOP_R
    y0, y1 = -d / 2, d / 2
    prof = [(y0, 0.0), (y1, 0.0), (y1, PLINTH_H - rr)]
    prof += _arc(y1 - rr, PLINTH_H - rr, rr, 0.0, math.pi / 2, OAK_TOP_SEGS)
    prof += [(y1 - rr, PLINTH_H), (y0 + rr, PLINTH_H)]
    prof += _arc(y0 + rr, PLINTH_H - rr, rr, math.pi / 2, math.pi, OAK_TOP_SEGS)
    prof += [(y0, PLINTH_H - rr)]
    return prof


def prism(profile, x0, x1):
    """Closed prism: the (y, z) profile extruded along X. verts (cm), faces."""
    n = len(profile)
    verts = [(x, y, z) for x in (x0, x1) for y, z in profile]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return verts, outward(verts, faces)


def parts(w, d, h, t):
    assert PLINTH_H + 20.0 < h and d - 2 * PROUD > 6.0, 'wall too small for skirting and joint'
    bv, bf = body_mesh(w, d, h, t)
    pv, pf = prism(plinth_profile(d), -w / 2, w / 2)
    return [
        dict(name='plastered_wall_body', mat='plaster', verts=bv, faces=bf, ease=PLASTER_EASE),
        dict(name='light_oak_base_plinth', mat='oak', verts=pv, faces=pf, ease=OAK_EASE),
    ]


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




def _streak_noise(rng, n, tile_cm, across_cm, along_cm):
    """Periodic n x n noise, unit std: features about across_cm wide (rows, V) and along_cm long
    (columns, U), i.e. streaks running along the grain."""
    import numpy as np
    f = np.fft.fftfreq(n) * n
    FU, FV = np.meshgrid(f, f)
    lam = tile_cm / np.maximum(np.abs(FV), 1e-9)
    w = np.exp(-((np.log(lam) - math.log(across_cm)) / .55) ** 2) * np.exp(-(FU * along_cm / tile_cm) ** 2)
    w[0, :] = 0.0
    out = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * w).real
    return out / max(out.std(), 1e-12)


def oak_block(seed=406, n=TEX_PX // 2, rings=22):
    """One periodic n x n period (BLOCK_CM) of plain-sawn light oak: linear colour (n, n, 3) and
    relief (m).  Columns run along the grain (U), rows across it (V)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    tau = 2 * math.pi
    s = (np.arange(n, dtype=np.float64) + .5) / n
    U, V = np.meshgrid(s, s)
    ph = rng.uniform(0, tau, 16)
    wander = (.0140 * np.sin(tau * (U + .22 * np.sin(tau * V + ph[0])) + ph[1])
              + .0050 * np.sin(tau * (2 * U + V) + ph[2])
              + .0015 * np.sin(tau * (5 * U - 2 * V) + ph[3])
              + .0040 * np.sin(tau * 3 * V + ph[4]))
    width = rng.lognormal(0, .45, rings)
    width /= width.sum()
    start = np.concatenate([[0], np.cumsum(width)[:-1]])
    depth = rng.uniform(.6, 1.15, rings)
    ring_tone = rng.normal(0, 1, rings)
    q = np.mod(V + wander, 1.0)
    idx = np.clip(np.searchsorted(start, q.ravel(), side='right') - 1, 0, rings - 1).reshape(q.shape)
    into = (q - start[idx]) / width[idx]
    early = np.exp(-into / .20) * depth[idx]            # porous earlywood: darker band at ring start
    late = np.exp(-(1 - into) / .08) * .45               # thin dense latewood line

    def streaks(prob, length):
        hit = (rng.random((n, n)) < prob).astype(np.float64)
        run = np.zeros_like(hit)
        for k in range(length):
            run += np.roll(hit, k, axis=1)
        return np.minimum(run, 1.0)
    pores = streaks(.0012 + .020 * np.minimum(early, 1), 10) + .7 * streaks(.0003 + .005 * np.minimum(early, 1), 26)
    pores = np.minimum(pores, 1.3)
    m = 16
    coarse = rng.standard_normal((n, n // m))
    tt = np.arange(m) / m
    tt = tt * tt * (3 - 2 * tt)
    fibre = np.repeat(coarse, m, axis=1)
    fibre = fibre + (np.repeat(np.roll(coarse, -1, axis=1), m, axis=1) - fibre) * np.tile(tt, n // m)[None, :]
    fibre = (fibre + np.roll(fibre, 1, axis=0)) * .5
    band = _streak_noise(rng, n, BLOCK_CM, 2.0, 9.0)     # 1-4 cm lighter / darker streaks along the board
    broad = _streak_noise(rng, n, BLOCK_CM, 5.0, 25.0)
    shade = (1 - .30 * early - .12 * late - .24 * pores + .020 * fibre
             + .050 * ring_tone[idx] + .065 * band + .030 * broad)
    shade = shade / shade.mean()
    tint = np.array(_lin(OAK_SRGB))
    dark = np.clip(1 - shade, -.3, 1)[:, :, None]
    col = tint[None, None, :] * shade[:, :, None] * (1 + dark * np.array([.05, -.02, -.42])[None, None, :])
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
    # 2 x 2 copies of the 512 px period: the exporter's half-tile cross-fade then blends identical
    # pixels and the grain stays crisp.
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


def skirting_v(d, y, z):
    """Arc length (cm) round the skirting section from the front bottom arris, up the front, over
    the rounded top and down the back, so grain folds continuously over the arrises."""
    rr = OAK_TOP_R
    flat = PLINTH_H - rr
    total = 2 * flat + math.pi * rr + (d - 2 * rr)

    def front_half(yy, zz):
        cy = -d / 2 + rr
        if zz <= flat:
            return zz
        if yy >= cy:
            return flat + rr * math.pi / 2 + (yy - cy)
        return flat + rr * math.atan2(zz - flat, cy - yy)
    return front_half(y, z) if y <= 0 else total - front_half(-y, z)


def plinth_uv(d, x, y, z, normal):
    """Grain coordinates (cm): U along the skirting (X), V round the section."""
    ax = max(range(3), key=lambda k: abs(normal[k]))
    if ax == 0:                     # end faces
        return y, z
    if ax == 2 and normal[2] < 0:   # underside
        return x, -(y + d / 2)
    return x, skirting_v(d, y, z)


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
            v += RUN_OUT * u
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
    for part in parts(w, d, h, t):
        mat = mats[part['mat']]
        ob = b.create(part['name'], [to_m(v) for v in part['verts']], part['faces'], mat.name, smooth=True, recalc=True)
        mod = ob.modifiers.new('eased_arris', 'BEVEL')
        mod.width = part['ease'] / 100 / max(scale)
        mod.segments = 3
        mod.profile = .5
        mod.limit_method = 'ANGLE'
        mod.angle_limit = math.radians(30)
        mod.use_clamp_overlap = True
        mod.harden_normals = True
        # End-face n-gons leave the build as triangles so the exporter can compute tangents.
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
