"""开放式床头柜：拼板柜体、嵌入式背板、内收锥形腿与望板底架。

全部部件使用同一主饰材。宽板由约 10 cm 的板条拼成，每条取自同一张弦切板纹理的不同位置
（山形纹与直纹相间），木纹沿每块板的长向并顺着板边翻折；板边为 2 mm 实际尺度的圆角。
尺寸以厘米推算（板厚、圆角为实际尺度，不随外廓缩放）。运行时在参数被修改时使用合同里
固定的校准缩放与偏移，所以这里先按该校准做逆变换再交给 Builder，默认与改参两条路径
都恰好落在合同外廓上。
"""
import hashlib
import math

BOARD_CM = 2.0          # carcass boards
BACK_CM = 1.2           # back panel, housed between top, bottom and sides
BACK_SETBACK_CM = 0.6   # back panel sits in from the rear edges
SHELF_SETBACK_CM = 1.2  # fixed shelf sits behind the front edges
LEG_SHARE = 0.22        # leg height as a share of the overall height
LEG_TOP_CM = 3.6        # square leg section where the aprons join
LEG_FOOT_CM = 2.4       # the two inner faces taper to this at the floor
LEG_INSET_CM = 2.5      # legs stand in from the carcass outline
APRON_HIGH_CM = 3.2
APRON_THICK_CM = 1.8
APRON_SETBACK_CM = 0.5  # aprons sit behind the outer leg faces
EASE_BOARD_M = 0.0020   # eased edge of the carcass boards
EASE_FRAME_M = 0.0015   # eased edge of legs and aprons
STAVE_M = 0.105         # nominal width of the staves a wide board is glued up from
RAIL_CM = 6.0           # parts narrower than this are one straight-grained piece
# Flat coordinates in metres that the glTF step uses instead of its own projection
# (interior_engine.export.gltf_materials.AUTHORED_UV). U is the grain direction.
AUTHORED_UV = 'authored_m'
# The grain image holds one flat-sawn plank, repeated 2 x 2 so that the export step's
# half-tile cross-fade leaves it untouched. One plank is this long and this wide:
PLANK_LEN_M = 1.0
PLANK_WIDE_M = 0.16
PLANK_RISE = 0.92       # share of the plank length in which the arches all point one way
PLANK_START_M = 0.07    # the first arches still close around the shallowest point of the pith: not shown
PLANK_MARGIN_M = 0.025  # kept free at the far end of that stretch for the grain folded over board ends
RING_M = 0.0036         # mean growth ring
TILE_PX = 1024
CHROMA = 0.72           # colourfulness of the boards relative to the shared finish colour
LIGHTER = 1.09          # and their lightness (linear)


def plank_tile(seed, n=TILE_PX // 2, su=8, sv=2):
    """One flat-sawn plank, periodic both ways: shade multipliers (n,n,3) and relief in metres (n,n).

    Rows run across the plank (centre line in the middle row), columns along the grain. The growth
    rings are the level lines of the distance to the pith, which lies under the centre line and
    sinks along the plank: cathedral arches in the middle, straight tight grain at both edges.
    """
    import numpy as np
    rng = np.random.default_rng(seed)
    tau = 2 * math.pi
    wide = PLANK_WIDE_M
    nu, nv = n * su, n * sv                                   # oversampled, then box-filtered
    u = (np.arange(nu, dtype=np.float32) + .5) / nu          # 0..1 along the grain
    v = (np.arange(nv, dtype=np.float32) + .5) / nv - .5     # -.5...5 across
    uu, vv = u[None, :], v[:, None]
    ph = rng.uniform(0, tau, 16)

    def smooth(x, a, b):
        t = np.clip((x - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)
    # Depth of the pith below the sawn face: it grows along the plank and returns in the short
    # remainder so that the image wraps.
    g = np.where(u < PLANK_RISE, u / PLANK_RISE, .5 * (1 + np.cos(math.pi * (u - PLANK_RISE) / (1 - PLANK_RISE))))
    k = np.fft.rfftfreq(nu, 1 / nu)
    g = np.fft.irfft(np.fft.rfft(g) * np.exp(-.5 * (tau * k * .014) ** 2), nu).astype(np.float32)
    d = .012 + .043 * g + .0010 * np.sin(tau * 3 * u + ph[0]) + .0004 * np.sin(tau * 7 * u + ph[1])
    centre = .004 * np.sin(tau * u + ph[2]) + .0015 * np.sin(tau * 3 * u + ph[3])
    a = np.abs(vv * wide - centre[None, :] * (1 - smooth(np.abs(vv) * wide, .03, .07)))
    wobble = (.0009 * np.sin(tau * 2 * uu + 1.7 * np.sin(tau * vv + ph[4]) + ph[5])
              + .0005 * np.sin(tau * (5 * uu + 2 * vv) + ph[6]) + .00025 * np.sin(tau * (11 * uu - 3 * vv) + ph[7]))
    wobble = wobble * smooth(a, 0, .012)
    edge = smooth(a, .035, .074)                              # plank edges: straight, parallel grain
    deep = d[None, :] * (1 - edge) + float(d.mean()) * edge
    q = np.sqrt((a + wobble) ** 2 + deep ** 2) / RING_M + .6 * np.sin(tau * vv + ph[8]) + .3 * np.sin(tau * 2 * vv + ph[9])
    rings = 72
    width = rng.lognormal(0, .42, rings); width /= width.mean()
    start = np.concatenate([[0], np.cumsum(width)[:-1]])
    depth = rng.uniform(.6, 1.2, rings).astype(np.float32)
    idx = np.clip(np.searchsorted(start, q.ravel(), side='right') - 1, 0, rings - 1).reshape(q.shape)
    into = (q - start[idx].astype(np.float32)) / width[idx].astype(np.float32)   # 0..1 through the ring
    early = np.exp(-into / .24) * depth[idx]                  # porous earlywood, sharp on the pith side
    late = np.exp(-(1 - into) / .12)                          # dense latewood that closes the ring

    # Open pores: short dark vessel lines, crowded in the earlywood and sparse elsewhere.
    def streaks(prob, length):
        hit = (rng.random((nv, nu), dtype=np.float32) < prob).astype(np.float32)
        hit = np.maximum(hit, np.roll(hit, 1, axis=0))
        run = np.cumsum(np.concatenate([hit[:, -length:], hit], axis=1), axis=1)
        return np.minimum(run[:, length:] - run[:, :-length], 1.0)
    pores = streaks(.0008 + .012 * np.minimum(early, 1), 20) + .6 * streaks(.0003 + .0035 * np.minimum(early, 1), 44)

    def box(x):
        return x.reshape(n, sv, n, su).mean(axis=(1, 3))
    early, late, pores = box(early), box(late), box(np.minimum(pores, 1.4))
    # Fibre streaks a few centimetres long and a slow tone drift, so neighbouring staves differ.
    m = 16
    coarse = rng.standard_normal((n, n // m)).astype(np.float32)
    t = np.arange(m, dtype=np.float32) / m; t = t * t * (3 - 2 * t)
    fibre = np.repeat(coarse, m, axis=1)
    fibre = fibre + (np.repeat(np.roll(coarse, -1, axis=1), m, axis=1) - fibre) * np.tile(t, n // m)[None, :]
    fibre = (fibre + np.roll(fibre, 1, axis=0)) * .5
    uu, vv = uu[:, su // 2::su], vv[sv // 2::sv, :]
    drift = (.55 * np.sin(tau * (uu + .3 * np.sin(tau * vv + ph[10])) + ph[11]) + .45 * np.sin(tau * (2 * vv + uu) + ph[12])
             + .35 * np.sin(tau * (3 * vv - 2 * uu) + ph[13]))
    shade = 1 - .140 * early - .030 * late - .100 * pores + .010 * fibre + .016 * drift
    shade = shade / float(shade.mean())
    # Darker cells are also a little warmer, as in oiled timber.
    warm = (1 - shade)[:, :, None] * np.array([-.22, 0, .50], np.float32)[None, None, :]
    relief = -(15e-6 * np.minimum(early, 1) + 40e-6 * pores)  # open pores and the softer earlywood lie lower
    return np.clip(shade[:, :, None] - warm, .55, 1.1), relief


def pale_oiled(linear):
    """sRGB tint of the boards for a finish colour given in linear RGB.

    A cabinet lights its own inside by bounced light, which multiplies the timber colour by itself:
    the palette colour turned the compartments orange next to the pale outside. The boards are
    therefore a paler, less yellow-red cut of the same timber (chroma x CHROMA, slightly lighter).
    """
    top = max(linear)
    lifted = [min((top - CHROMA * (top - c)) * LIGHTER, 1) for c in linear]
    return [c * 12.92 if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055 for c in lifted]


def board_finish(ref):
    """The shared finish `ref` with its coarse grain image replaced by the flat-sawn plank and its pore relief.

    Kept as a separate datablock so other items that use `ref` in the same session are unchanged.
    """
    import bpy
    import numpy as np
    from .geometry import make_material
    base = make_material(ref)
    name = f'{ref}_flat_sawn'
    if bpy.data.materials.get(name):
        return name
    if not base.use_nodes or not any(n.type == 'TEX_IMAGE' for n in base.node_tree.nodes):
        return ref  # not a timber finish: nothing to refine
    mat = base.copy(); mat.name = name
    tree = mat.node_tree
    node = next(n for n in tree.nodes if n.type == 'TEX_IMAGE')
    shader = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    tint = pale_oiled(base.diffuse_color[:3])
    seed = int.from_bytes(hashlib.sha256(name.encode()).digest()[:4], 'big')
    shade, relief = plank_tile(seed)
    s = TILE_PX
    tex = np.ones((s, s, 4), np.float32)
    tex[:, :, :3] = np.tile(np.clip(np.array(tint, np.float32)[None, None, :] * shade, 0, 1), (2, 2, 1))
    img = bpy.data.images.new('Texture_' + name, width=s, height=s, alpha=False)
    img.pixels.foreach_set(tex.ravel()); img.pack()
    node.image = img
    # Tangent-space normals of the pore relief, with the slopes taken at the real texel sizes.
    half = s // 2
    du, dv = PLANK_LEN_M / half, PLANK_WIDE_M / half
    slope_u = (np.roll(relief, -1, axis=1) - np.roll(relief, 1, axis=1)) / (2 * du)
    slope_v = (np.roll(relief, -1, axis=0) - np.roll(relief, 1, axis=0)) / (2 * dv)
    normal = np.stack([-slope_u, -slope_v, np.ones_like(slope_u)], axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    tex[:, :, :3] = np.tile(normal * .5 + .5, (2, 2, 1))
    bump = bpy.data.images.new('Relief_' + name, width=s, height=s, alpha=False, is_data=True)
    bump.colorspace_settings.name = 'Non-Color'
    bump.pixels.foreach_set(tex.ravel()); bump.pack()
    relief_node = tree.nodes.new('ShaderNodeTexImage'); relief_node.image = bump
    normal_node = tree.nodes.new('ShaderNodeNormalMap')
    tree.links.new(relief_node.outputs['Color'], normal_node.inputs['Color'])
    tree.links.new(normal_node.outputs['Normal'], shader.inputs['Normal'])
    # Hand-rubbed oil: a soft sheen, not a lacquer gloss.
    shader.inputs['Roughness'].default_value = max(shader.inputs['Roughness'].default_value, .56)
    return name


def layout(dims):
    """Parts in centimetres: boxes as (name, low corner, high corner, grain axis, ease, show side) and leg corners.

    The show side is the face of the board (+1 high, -1 low along its thickness) from which the
    grain folds over the edges.
    """
    w, d, h = dims
    hw, hd = w / 2, d / 2
    t = BOARD_CM
    leg_h = round(LEG_SHARE * h, 3)
    inner = hw - t
    back_face = hd - BACK_SETBACK_CM
    back_front = back_face - BACK_CM
    mid = (leg_h + t + h - t) / 2
    boxes = [
        ('top board', (-hw, -hd, h - t), (hw, hd, h), 0, EASE_BOARD_M, 1),
        ('side panel left', (-hw, -hd, leg_h), (-inner, hd, h - t), 2, EASE_BOARD_M, -1),
        ('side panel right', (inner, -hd, leg_h), (hw, hd, h - t), 2, EASE_BOARD_M, 1),
        ('bottom board', (-inner, -hd, leg_h), (inner, hd, leg_h + t), 0, EASE_BOARD_M, 1),
        ('back panel', (-inner, back_front, leg_h + t), (inner, back_face, h - t), 0, EASE_BOARD_M / 2, -1),
        ('fixed shelf', (-inner, -hd + SHELF_SETBACK_CM, mid - t / 2), (inner, back_front, mid + t / 2), 0, EASE_BOARD_M, 1),
    ]
    lx, ly = hw - LEG_INSET_CM, hd - LEG_INSET_CM          # outer leg faces
    ax, ay = lx - APRON_SETBACK_CM, ly - APRON_SETBACK_CM  # outer apron faces
    z0 = leg_h - APRON_HIGH_CM
    for name, sy in (('apron front', -1), ('apron rear', 1)):
        y = sorted((sy * ay, sy * (ay - APRON_THICK_CM)))
        boxes.append((name, (-(lx - LEG_TOP_CM), y[0], z0), (lx - LEG_TOP_CM, y[1], leg_h), 0, EASE_FRAME_M, sy))
    for name, sx in (('apron left', -1), ('apron right', 1)):
        x = sorted((sx * ax, sx * (ax - APRON_THICK_CM)))
        boxes.append((name, (x[0], -(ly - LEG_TOP_CM), z0), (x[1], ly - LEG_TOP_CM, leg_h), 1, EASE_FRAME_M, sx))
    legs = [(f'tapered leg {fb} {lr}', sx * lx, sy * ly, sx, sy)
            for fb, sy in (('front', -1), ('rear', 1)) for lr, sx in (('left', -1), ('right', 1))]
    return boxes, legs, leg_h, z0 - .6


def staves(name, low, high, length, rail):
    """Staves of one board across its width (metres): where each lies and which part of the plank it shows.

    Returns dicts with lo, hi, mid, vc (plank coordinate of the stave centre, 0 = cathedral centre
    line), u0 (plank coordinate of the board end), flip (grain reversed) and mirror (+1 / -1).
    """
    import numpy as np
    rng = np.random.default_rng(int.from_bytes(hashlib.sha256(name.encode()).digest()[:4], 'big'))
    room = max(PLANK_RISE * PLANK_LEN_M - PLANK_START_M - PLANK_MARGIN_M - length, 0)
    first = rng.random()
    if rail:
        # Legs and rails: ripped from the straight-grained edge of the plank.
        widths, kinds = [high - low], [(.0612, .0616)]
    else:
        count = max(1, round((high - low) / STAVE_M))
        widths = rng.uniform(.85, 1.15, count); widths = widths / widths.sum() * (high - low)
        # Centred cathedral, cathedral to one side, mostly straight grain.
        kinds = [(-.012, .012), (.024, .040), (.050, .066), (-.040, -.024), (-.066, -.050)]
        kinds = [kinds[i] for i in rng.permutation(len(kinds))]
    out, at = [], low
    for i, wd in enumerate(widths):
        a, c = kinds[i % len(kinds)]
        out.append(dict(lo=at, hi=at + wd, mid=at + wd / 2, vc=float(rng.uniform(a, c)),
                        u0=PLANK_START_M + room * ((first + i * .618034) % 1),
                        flip=bool(rng.random() < .5), mirror=-1 if rng.random() < .5 else 1))
        at += wd
    return out


def prism(low, high, wide, cuts):
    """Box whose faces are split across `wide` at `cuts` (first and last are the box ends)."""
    a, c = [k for k in range(3) if k != wide]
    verts = []
    for at in cuts:
        for pa, pc in ((low[a], low[c]), (high[a], low[c]), (high[a], high[c]), (low[a], high[c])):
            p = [0, 0, 0]; p[wide] = at; p[a] = pa; p[c] = pc
            verts.append(tuple(p))
    last = 4 * (len(cuts) - 1)
    faces = [(0, 1, 2, 3), (last, last + 1, last + 2, last + 3)]
    for r in range(0, last, 4):
        faces += [(r + j, r + (j + 1) % 4, r + 4 + (j + 1) % 4, r + 4 + j) for j in range(4)]
    return verts, faces


def leg_mesh(x, y, sx, sy, leg_h, shoulder):
    """Square leg whose outer faces stay plumb; below the apron shoulder the inner faces taper."""
    verts = []
    for z, a in ((0, LEG_FOOT_CM), (shoulder, LEG_TOP_CM), (leg_h, LEG_TOP_CM)):
        verts += [(x, y, z), (x - sx * a, y, z), (x - sx * a, y - sy * a, z), (x, y - sy * a, z)]
    faces = [(0, 1, 2, 3), (8, 9, 10, 11)]
    for tier in (0, 4):
        faces += [(tier + j, tier + (j + 1) % 4, tier + 4 + (j + 1) % 4, tier + 4 + j) for j in range(4)]
    return verts, faces


def fit_of(n, dims):
    """Scale and shift (metres) that the runtime applies to this item when a parameter is edited."""
    from .runtime import definition
    ref = definition(n)['calibration']
    return list(ref['fit_scale']), [r * d / 100 for r, d in zip(ref['fit_offset_relative'], dims)]


def export_frame(material, name):
    """Edge length of one image tile and the per-object shift, as the glTF step will apply them."""
    seed = hashlib.sha256(f'{name}:0'.encode('utf-8')).digest()
    tile, shift = .25, (seed[0] / 255 * 2, seed[1] / 255 * 2)
    try:
        from interior_engine.export import gltf_materials
        tile, shift = gltf_materials.tile_size_m(material), gltf_materials._offset(f'{name}:0')
    except Exception:  # the exporter is not importable here: keep the values it is known to use
        pass
    return tile, shift


def grain_uv(mesh, spec, scale, shift, tile, phase):
    """Plank coordinates per face, written so that the glTF step lands them on the image.

    Broad faces show their staves; the grain of the show side folds over the long edges and over
    the board ends (where the rings then cross the thickness, as end grain does).
    """
    grain, wide, thin, show, fold_edges, cuts = spec
    layer = mesh.uv_layers.get(AUTHORED_UV) or mesh.uv_layers.new(name=AUTHORED_UV)
    cos = [tuple(v.co[k] * scale[k] + shift[k] for k in range(3)) for v in mesh.vertices]
    low = [min(c[k] for c in cos) for k in range(3)]
    high = [max(c[k] for c in cos) for k in range(3)]
    ref = high[thin] if show > 0 else low[thin]
    centre = (low[thin] + high[thin]) / 2
    for poly in mesh.polygons:
        normal = poly.normal
        facing = max(range(3), key=lambda k: abs(normal[k]))
        out = 1 if normal[facing] > 0 else -1
        at = sum(cos[i][wide] for i in poly.vertices) / len(poly.vertices)
        if facing == wide:
            stave = cuts[-1] if out > 0 else cuts[0]
        else:
            stave = next((c for c in cuts if c['lo'] <= at < c['hi']), cuts[-1] if at >= cuts[-1]['hi'] else cuts[0])
        for i in poly.loop_indices:
            co = cos[mesh.loops[i].vertex_index]
            folded = abs(ref - co[thin])
            g, w = co[grain], co[wide]
            if facing == grain:
                g = high[grain] + folded if out > 0 else low[grain] - folded
            elif facing == wide and fold_edges:
                w = high[wide] + folded if out > 0 else low[wide] - folded
            elif facing == wide:
                w = stave['mid'] + co[thin] - centre
            along = stave['u0'] + (high[grain] - g if stave['flip'] else g - low[grain])
            across = stave['vc'] + stave['mirror'] * (w - stave['mid'])
            layer.data[i].uv = ((along / (2 * PLANK_LEN_M) - phase[0]) * tile,
                                ((across / PLANK_WIDE_M + .5) / 2 - phase[1]) * tile)


def build(n, b):
    import bpy
    finish = board_finish(b.params['primary_material_ref'])
    boxes, legs, leg_h, shoulder = layout(b.dims)
    scale, shift = fit_of(n, b.dims)
    # Final centimetres -> metres before the runtime fit.
    m = lambda p: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(p))
    parts = []
    for name, lo, hi, grain, ease, show in boxes:
        thin = min((k for k in range(3) if k != grain), key=lambda k: hi[k] - lo[k])
        wide = 3 - grain - thin
        cuts = staves(name, lo[wide] / 100, hi[wide] / 100, (hi[grain] - lo[grain]) / 100, hi[wide] - lo[wide] < RAIL_CM)
        verts, faces = prism(lo, hi, wide, [lo[wide]] + [c['hi'] * 100 for c in cuts[:-1]] + [hi[wide]])
        ob = b.create(name, [m(v) for v in verts], faces, finish, recalc=True)
        parts.append((ob, ease, (grain, wide, thin, show, True, cuts)))
    for name, x, y, sx, sy in legs:
        verts, faces = leg_mesh(x, y, sx, sy, leg_h, shoulder)
        x0, x1 = sorted((x, x - sx * LEG_TOP_CM))
        cuts = staves(name, x0 / 100, x1 / 100, leg_h / 100, True)
        ob = b.create(name, [m(v) for v in verts], faces, finish, recalc=True)
        parts.append((ob, EASE_FRAME_M, (2, 0, 1, sy, False, cuts)))
    for ob, ease, spec in parts:
        mod = ob.modifiers.new('eased_edge', 'BEVEL')
        mod.width = ease / max(scale); mod.segments = 3; mod.limit_method = 'ANGLE'; mod.angle_limit = math.radians(30)
    # Round the edges now, so the grain coordinates are written on the final faces (including the
    # eased strips) instead of being interpolated across them later.
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    material = bpy.data.materials[finish]
    for ob, ease, spec in parts:
        mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(graph), depsgraph=graph, preserve_all_data_layers=True)
        ob.modifiers.clear(); ob.data = mesh
        tile, phase = export_frame(material, ob.name)
        grain_uv(mesh, spec, scale, shift, tile, phase)
