"""木柱花架廊（四柱）：浅色白蜡木立柱、四边梁框、带尾切的椽条与顶部疏条，深灰金属柱靴。

A four-post timber pergola in one light, oiled ash finish (Nordic/Japanese, warm white + light wood).
Front = local -Y, width along X, height +Z.

Structure, bottom up:
* Four 14 x 14 cm posts stand in powder-coated steel post bases: a 22 x 22 cm base plate held by
  four anchor studs (washer, hex nut, stud end) and a square socket with a through bolt (domed
  heads on both faces). The post rests on the plate inside the socket (0.2 mm clearance).
* A beam frame at the post heads: two main beams (16 x 20 cm) run along the width and sit on the
  posts; their ends are tail-cut on the underside. Between them, over each post line, an end tie
  beam (12 x 20 cm) runs in the depth direction, butted to the inner faces of the main beams with
  its top flush with theirs.
* Eight square knee braces (7 x 7 cm, 45 degree cut ends): at every post one rises inward along the
  width to the underside of its main beam, and one rises inward along the depth to the underside
  of its end tie beam (legs of up to 45 cm, shortened to keep the low brace ends at 180 cm where the
  beam height allows, never below 30 cm). Every brace end is seated on a member (the earlier rod braces in the depth
  direction ended in the air between two rafters).
* Rafters (8 x 17.5 cm) run the full depth on top of the beam frame, one directly over each post
  line (bearing on the tie beam) and the rest evenly between, with tail-cut ends.
* Top slats (6 cm wide, panel_thickness_cm thick) run the full width across the rafters.

Every timber part uses one generated ash finish: long grain with ring-porous earlywood bands and
pore streaks, plus a separate, darker end-grain finish on cut ends (rafter, beam and slat ends,
brace cuts). One period of each texture is half the export tile (12.5 cm of a 25 cm, 1024 px tile:
about 41 px per cm), so the export's seamless pass leaves it unchanged; repeated parts differ by
the export's per-part offsets. The diagonal braces carry their own grain coordinates
(AUTHORED_UV, metres) so that their grain follows the brace, not a world axis.

All sizes are centimetres in the finished (fitted) frame and are mapped back through the contract
calibration, so the default fit and the calibrated fit used for edited parameters both land on the
contract box: slats span the width, rafters the depth, plate bottoms are at 0 and slat tops at the
height. Member sections are real-scale and do not stretch with the envelope.

Parameters: width/span, depth and height set the envelope; post_spacing_cm is the centre distance of
the posts along the width (clamped so that the posts stay at least 10 cm inside the beam ends:
w - 37 cm); panel_thickness_cm is the top slat thickness. Rafter and slat counts follow the
spans (about 36 cm and 28 cm pitch).

Joints: members resting on or seated against another are let in by 0.5 mm (no coincident faces);
the tie beams butt the main beams exactly, which leaves no same-facing overlap.
"""
import json
import math
from pathlib import Path

# ---------------------------------------------------------------- real-scale sections (cm)
POST = 14.0
BEAM_W, BEAM_H = 16.0, 20.0
TIE_W = 12.0
RAFTER_W, RAFTER_H = 8.0, 17.5
SLAT_W = 6.0
BRACE = 7.0
BRACE_DROP = 45.0          # longest brace leg, measured down the post
BRACE_CLEAR = 180.0        # brace low ends stay at least this high where the beam height allows
BEAM_IN = 30.0             # main beam centre line inside the rafter ends
BEAM_END_IN = 1.5          # main beam ends inside the slat ends
POST_CLEAR = 10.0          # least run of main beam beyond the post's outer face
RAFTER_TAIL, RAFTER_END_H = 20.0, 9.0
BEAM_TAIL_MAX, BEAM_END_H = 18.0, 11.0
SLAT_END_IN = 9.0          # first slat centre from the rafter end
RAFTER_PITCH, SLAT_PITCH = 36.0, 28.0
EMB = 0.05                 # let-in of members resting on another

PLATE, PLATE_T = 22.0, 0.8
SOCKET, SOCKET_H, SOCKET_GAP = 15.0, 15.0, 0.02
ANCHOR_AT = 9.0

WOOD = 'pergola_ash_board'
END = 'pergola_ash_endgrain'
SHOE = 'pergola_post_base_graphite'
ZINC = 'pergola_anchor_galvanised'
AUTHORED_UV = 'authored_m'
HALF = 512                  # texture period in px (one half of the 1024 px export tile)

CONTRACT = Path(__file__).resolve().parent / 'contracts' / 'INT-B-393.json'


# ---------------------------------------------------------------- mesh primitives (cm)
def cuboid(lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    assert x1 > x0 and y1 > y0 and z1 > z0, (lo, hi)
    vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    fs = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return vs, fs


def prism(poly, lo, hi, axis):
    """Closed prism of a simple polygon given in the two other axes (in order), from lo to hi along axis."""
    assert hi > lo and len(poly) >= 3
    others = [a for a in range(3) if a != axis]
    vs = []
    for at in (lo, hi):
        for u, v in poly:
            q = [0.0, 0.0, 0.0]
            q[axis] = at; q[others[0]] = u; q[others[1]] = v
            vs.append(tuple(q))
    n = len(poly)
    fs = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    fs += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return vs, fs


def square_tube(cx, cy, outer, inner, z0, z1):
    """Closed square tube (socket): outer and inner half sizes."""
    vs = []
    for z in (z0, z1):
        for r in (outer, inner):
            vs += [(cx - r, cy - r, z), (cx + r, cy - r, z), (cx + r, cy + r, z), (cx - r, cy + r, z)]
    fs = []
    bo, bi, to, ti = 0, 4, 8, 12
    for k in range(4):
        j = (k + 1) % 4
        fs.append((bo + k, bo + j, to + j, to + k))       # outer wall
        fs.append((bi + j, bi + k, ti + k, ti + j))       # inner wall
        fs.append((to + k, to + j, ti + j, ti + k))       # top ring
        fs.append((bo + j, bo + k, bi + k, bi + j))       # bottom ring
    return vs, fs


def lathe(center, axis, sign, profile, segs):
    """Closed solid of revolution. profile: (radius, distance along the axis) from pole to pole."""
    others = [a for a in range(3) if a != axis]
    vs, rings = [], []
    for r, t in profile:
        def put(c, s):
            q = list(center)
            q[axis] += sign * t; q[others[0]] += c; q[others[1]] += s
            return tuple(q)
        if r < 1e-9:
            rings.append([len(vs)]); vs.append(put(0.0, 0.0)); continue
        ring = []
        for j in range(segs):
            a = 2 * math.pi * (j + .5) / segs
            ring.append(len(vs)); vs.append(put(r * math.cos(a), r * math.sin(a)))
        rings.append(ring)
    fs = []
    for a, b in zip(rings, rings[1:]):
        for j in range(segs):
            k = (j + 1) % segs
            face = list(dict.fromkeys([a[j % len(a)], a[k % len(a)], b[k % len(b)], b[j % len(b)]]))
            if len(face) >= 3:
                fs.append(tuple(face))
    return vs, fs


def merge(shells):
    vs, fs = [], []
    for v, f in shells:
        o = len(vs)
        vs += v
        fs += [tuple(i + o for i in face) for face in f]
    return vs, fs


# ---------------------------------------------------------------- layout
def layout(w, d, h, t, spacing):
    """Every part as a dict (name, verts cm, faces, mat, bevel cm, smooth, grain direction, braced)."""
    parts = []

    def add(name, mesh, mat, bevel, grain=None, smooth=True, brace=None):
        parts.append(dict(name=name, verts=mesh[0], faces=mesh[1], mat=mat, bevel=bevel,
                          grain=grain, smooth=smooth, brace=brace))

    xe = w / 2 - BEAM_END_IN
    sp = min(spacing, 2 * (xe - POST / 2 - POST_CLEAR))
    xp = sp / 2
    yb = d / 2 - BEAM_IN
    zs0 = h - t                     # slat underside
    zr1 = zs0 + EMB                 # rafter top
    zr0 = zr1 - RAFTER_H
    zb1 = zr0 + EMB                 # beam frame top
    zb0 = zb1 - BEAM_H              # beam frame underside
    hp = POST / 2

    # Post bases and posts.
    plates, sockets, washers, nuts, studs, domes = [], [], [], [], [], []
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * xp, sy * yb
            plates.append(cuboid((cx - PLATE / 2, cy - PLATE / 2, 0), (cx + PLATE / 2, cy + PLATE / 2, PLATE_T)))
            sockets.append(square_tube(cx, cy, SOCKET / 2, hp + SOCKET_GAP, PLATE_T - .04, PLATE_T + SOCKET_H))
            for ax in (-1, 1):
                for ay in (-1, 1):
                    ac = (cx + ax * ANCHOR_AT, cy + ay * ANCHOR_AT, PLATE_T - .02)
                    washers.append(lathe(ac, 2, 1, [(0, 0), (1.15, 0), (1.15, .27), (0, .27)], 16))
                    nc = (ac[0], ac[1], ac[2] + .27 - .03)
                    nuts.append(lathe(nc, 2, 1, [(0, 0), (.98, 0), (.98, .8), (0, .8)], 6))
                    sc = (ac[0], ac[1], nc[2] + .8 - .03)
                    studs.append(lathe(sc, 2, 1, [(0, 0), (.5, 0), (.5, .45), (.36, .62), (0, .66)], 12))
            for s in (-1, 1):
                base = (cx, cy + s * (SOCKET / 2 - .03), PLATE_T + SOCKET_H * .55)
                domes.append(lathe(base, 1, s, [(0, 0), (1.25, 0), (1.25, .16), (1.05, .42), (.62, .6), (0, .66)], 16))
            add(f'post.{"lr"[sx > 0]}{"fb"[sy > 0]}',
                cuboid((cx - hp, cy - hp, PLATE_T - .03), (cx + hp, cy + hp, zb0 + EMB)), WOOD, .5, grain=(0, 0, 1))
    add('post.base.plate', merge(plates), SHOE, .15, smooth=False)
    add('post.base.socket', merge(sockets), SHOE, .1, smooth=False)
    add('anchor.washer', merge(washers), ZINC, 0, smooth=False)
    add('anchor.hex.nut', merge(nuts), ZINC, .06, smooth=False)
    add('anchor.stud.end', merge(studs), ZINC, 0)
    add('socket.bolt.head', merge(domes), ZINC, 0)

    # Main beams along the width, tail-cut ends.
    room = xe - (xp + hp)
    tail = max(6.0, min(BEAM_TAIL_MAX, room - 3.0))
    beam_poly = [(-xe, zb1), (-xe, zb1 - BEAM_END_H), (-xe + tail, zb0), (xe - tail, zb0),
                 (xe, zb1 - BEAM_END_H), (xe, zb1)]
    for sy in (-1, 1):
        add(f'main.beam.{"fb"[sy > 0]}', prism(beam_poly, sy * yb - BEAM_W / 2, sy * yb + BEAM_W / 2, 1),
            WOOD, .5, grain=(1, 0, 0))
    # End tie beams in the depth direction, over each post line, between the main beams.
    yi = yb - BEAM_W / 2
    for sx in (-1, 1):
        add(f'end.tie.beam.{"lr"[sx > 0]}', cuboid((sx * xp - TIE_W / 2, -yi, zb0), (sx * xp + TIE_W / 2, yi, zb1)),
            WOOD, .5, grain=(0, 1, 0))

    # Knee braces: a parallelogram in the brace plane, cut square to the post face and to the beam underside.
    s = BRACE * math.sqrt(2)
    D = max(30.0, min(BRACE_DROP, zb0 - BRACE_CLEAR))   # walk-through headroom under the brace ends
    z0 = zb0 - D
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * xp, sy * yb
            # along the width (plane y = cy), rising inward (-sx) to the main beam
            for along, centre, other, sgn, tag in ((0, cx, cy, -sx, 'x'), (1, cy, cx, -sy, 'y')):
                face = centre + sgn * hp            # inner post face
                fin = centre + sgn * (hp - EMB)     # let into the post
                poly = [(fin, z0 - EMB), (face + sgn * (D + EMB), zb0 + EMB),
                        (face + sgn * (D - s + EMB), zb0 + EMB), (fin, z0 + s - EMB)]
                ext = 1 - along                     # extrusion axis
                vs, fs = prism(poly, other - BRACE / 2, other + BRACE / 2, ext)
                direction = [0.0, 0.0, 1 / math.sqrt(2)]
                direction[along] = sgn / math.sqrt(2)
                add(f'knee.brace.{tag}.{"lr"[sx > 0]}{"fb"[sy > 0]}', (vs, fs), WOOD, .3,
                    grain=tuple(direction), brace=dict(along=along, ext=ext, sgn=sgn))

    # Rafters over the beam frame: one over each post line, evenly between, and beyond where they fit.
    bays = max(4, round(sp / RAFTER_PITCH))
    pitch = sp / bays
    xs = [-xp + i * pitch for i in range(bays + 1)]
    k = 1
    while xp + k * pitch + RAFTER_W / 2 <= xe - tail - 1.0:
        xs += [-(xp + k * pitch), xp + k * pitch]
        k += 1
    xs.sort()
    ye = d / 2
    rafter_poly = [(-ye, zr1), (-ye, zr1 - RAFTER_END_H), (-ye + RAFTER_TAIL, zr0),
                   (ye - RAFTER_TAIL, zr0), (ye, zr1 - RAFTER_END_H), (ye, zr1)]
    for i, x in enumerate(xs):
        add(f'rafter.{i:02}', prism(rafter_poly, x - RAFTER_W / 2, x + RAFTER_W / 2, 0), WOOD, .4, grain=(0, 1, 0))

    # Top slats across the rafters.
    count = max(5, round((d - 2 * SLAT_END_IN) / SLAT_PITCH) + 1)
    step = (d - 2 * SLAT_END_IN) / (count - 1)
    for j in range(count):
        y = -d / 2 + SLAT_END_IN + j * step
        add(f'top.slat.{j:02}', cuboid((-w / 2, y - SLAT_W / 2, zs0), (w / 2, y + SLAT_W / 2, h)), WOOD, .3, grain=(1, 0, 0))

    info = dict(post_spacing=sp, rafters=len(xs), rafter_pitch=pitch, slats=count, slat_pitch=step,
                beam_underside=zb0, brace_low_end=z0, beam_tail=tail)
    return parts, info


def fit_of(dims):
    """Scale and shift (metres) that the runtime applies to this item when a parameter is edited."""
    ref = json.loads(CONTRACT.read_bytes())['calibration']
    return list(ref['fit_scale']), [r * v / 100 for r, v in zip(ref['fit_offset_relative'], dims)]


# ---------------------------------------------------------------- generated finishes
def _field(rng, n, su, sv):
    """Periodic gaussian-filtered noise, unit deviation; su/sv: correlation in px along u (columns) / v (rows)."""
    import numpy as np
    fu = np.fft.fftfreq(n)[None, :]
    fv = np.fft.fftfreq(n)[:, None]
    spec = np.fft.fft2(rng.standard_normal((n, n)))
    spec *= np.exp(-2 * (math.pi * fu * su) ** 2 - 2 * (math.pi * fv * sv) ** 2)
    f = np.real(np.fft.ifft2(spec))
    return (f - f.mean()) / (f.std() + 1e-12)


def ash_long_grain(seed=393, n=HALF):
    """Flat-sawn ash, grain along u. One period = 12.5 cm (0.24 mm per px).

    About 30 growth rings across a period (4 mm average, uneven), each with a porous earlywood band
    (darker, greyer, full of short open-pore streaks) and denser latewood; the ring lines wander
    slowly along the board. Returns (rgb multiplier, relief 0..1)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    v, u = np.mgrid[:n, :n].astype(np.float64) / n
    tau = 2 * math.pi
    ring = (30 * v + .55 * np.sin(tau * 2 * v + .4) + .30 * np.sin(tau * 5 * v + 2.0)
            + .45 * _field(rng, n, 420, 110) + .10 * _field(rng, n, 90, 25))
    frac = ring - np.floor(ring)
    streak = _field(rng, n, 9, .8)
    fibre = _field(rng, n, 70, .7)
    # the porous earlywood band is itself made of fine streaks, not a smooth stripe
    early = (np.exp(-((frac - .12) / .10) ** 2) + np.exp(-((frac - 1.12) / .10) ** 2)) * (.75 + .25 * np.clip(fibre, -1.5, 1.5))
    late = np.clip((frac - .35) / .6, 0, 1) ** 2
    edge = np.exp(-((frac - .96) / .04) ** 2)
    pores = np.clip(streak - 1.0, 0, None) * (.2 + 1.5 * early)
    broad = _field(rng, n, 260, 140)
    lum = (1.035 - .10 * early - .035 * late - .035 * edge - .14 * np.clip(pores, 0, 1.4)
           + .014 * fibre + .025 * broad)
    # darkening shifts a little toward grey-brown (earlywood pores) rather than straight black
    dark = np.clip(1 - lum, 0, None)
    rgb = np.stack([lum + .10 * dark, lum, lum - .12 * dark], axis=2)
    relief = .55 + .03 * fibre - .45 * np.clip(pores, 0, 1) - .10 * early + .05 * late
    return rgb, np.clip(relief, 0, 1)


def ash_end_grain(seed=394, n=HALF):
    """Ash end grain: ring lines about 3 mm apart, gently curved, with rings of open pores in the
    earlywood. Returns (rgb multiplier, relief 0..1)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    v, u = np.mgrid[:n, :n].astype(np.float64) / n
    tau = 2 * math.pi
    ring = (40 * v + .9 * np.sin(tau * u + .7) + .35 * np.sin(tau * 2 * u + 2.3)
            + .45 * _field(rng, n, 90, 90))
    frac = ring - np.floor(ring)
    early = np.exp(-((frac - .14) / .11) ** 2) + np.exp(-((frac - 1.14) / .11) ** 2)
    edge = np.exp(-((frac - .95) / .06) ** 2)
    dots = _field(rng, n, 1.3, 1.3)
    pores = np.clip(dots - 1.2, 0, None) * (.15 + 1.9 * early)
    broad = _field(rng, n, 200, 200)
    lum = .99 - .085 * early - .02 * edge - .24 * np.clip(pores, 0, 1.3) + .03 * broad
    dark = np.clip(1 - lum, 0, None)
    rgb = np.stack([lum + .08 * dark, lum, lum - .10 * dark], axis=2)
    relief = .6 - .5 * np.clip(pores, 0, 1) - .1 * early
    return rgb, np.clip(relief, 0, 1)


def _lin(c):
    return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4


def _principled(mat):
    return next(node for node in mat.node_tree.nodes if node.type == 'BSDF_PRINCIPLED')


def timber(b, key, srgb, maker, rough, strength):
    """Wood material with a generated colour image and relief (bump, baked to a normal map on export)."""
    import bpy
    import numpy as np
    mat = b.material(key)
    if mat.get('generated_393'):
        return
    rgb, relief = maker()
    base = np.array([int(srgb[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    colour = np.clip(base[None, None, :] * rgb, 0, 1)
    s = 2 * HALF
    # Byte sRGB images take sRGB-encoded floats through .pixels (the export reads them back the same way).
    tex = np.ones((s, s, 4), np.float32)
    tex[:, :, :3] = np.tile(colour, (2, 2, 1))
    img = bpy.data.images.new('Texture_' + key + '_grain', width=s, height=s, alpha=False)
    img.pixels.foreach_set(tex.ravel()); img.pack()
    hgt = np.ones((s, s, 4), np.float32)
    hgt[:, :, :3] = np.tile(relief, (2, 2))[:, :, None]
    himg = bpy.data.images.new('Texture_' + key + '_relief', width=s, height=s, alpha=False)
    himg.colorspace_settings.name = 'Non-Color'
    himg.pixels.foreach_set(hgt.ravel()); himg.pack()
    tree = mat.node_tree
    shader = _principled(mat)
    node = next((nd for nd in tree.nodes if nd.type == 'TEX_IMAGE'), None) or tree.nodes.new('ShaderNodeTexImage')
    node.image = img
    tree.links.new(node.outputs['Color'], shader.inputs['Base Color'])
    hnode = tree.nodes.new('ShaderNodeTexImage')
    hnode.image = himg
    bump = tree.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = strength
    if 'Distance' in bump.inputs:
        bump.inputs['Distance'].default_value = .0005
    tree.links.new(hnode.outputs['Color'], bump.inputs['Height'])
    tree.links.new(bump.outputs['Normal'], shader.inputs['Normal'])
    shader.inputs['Metallic'].default_value = 0.0
    shader.inputs['Roughness'].default_value = rough
    mean = colour.reshape(-1, 3).mean(axis=0)
    mat.diffuse_color = (*(_lin(float(c)) for c in mean), 1)
    mat['generated_393'] = True


def plain(b, key, srgb, rough, metallic):
    mat = b.material(key)
    shader = _principled(mat)
    rgb = tuple(_lin(int(srgb[i:i + 2], 16) / 255) for i in (0, 2, 4))
    shader.inputs['Base Color'].default_value = (*rgb, 1)
    shader.inputs['Metallic'].default_value = metallic
    shader.inputs['Roughness'].default_value = rough
    if 'Coat Weight' in shader.inputs and not metallic:
        shader.inputs['Coat Weight'].default_value = .12
        shader.inputs['Coat Roughness'].default_value = .3
    mat.diffuse_color = (*rgb, 1)


def materials(b):
    timber(b, WOOD, 'dcc8a4', ash_long_grain, .6, .22)
    timber(b, END, 'c3a77f', ash_end_grain, .72, .3)
    plain(b, SHOE, '4b5053', .52, 0.0)
    plain(b, ZINC, 'a3aaa6', .42, .9)


# ---------------------------------------------------------------- build
def build(n, b):
    import bpy
    w, d, h = b.dims
    p = b.params
    parts, _ = layout(w, d, h, p['panel_thickness_cm'], p['post_spacing_cm'])
    scale, shift = fit_of(b.dims)
    m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    materials(b)
    for part in parts:
        ob = b.create(part['name'], [m(v) for v in part['verts']], part['faces'], part['mat'], part['smooth'], recalc=True)
        mesh = ob.data
        g = part['grain']
        if g is not None:
            # Faces cut across the member (ends, brace seats) take the end-grain finish.
            mesh.materials.append(b.material(END))
            for poly in mesh.polygons:
                nrm = [poly.normal[k] / scale[k] for k in range(3)]   # normals map by the inverse fit scale
                ln = math.sqrt(sum(c * c for c in nrm)) or 1.0
                if abs(sum(nrm[k] * g[k] for k in range(3))) / ln > .5:
                    poly.material_index = 1
        if part['brace']:
            brace_uv(mesh, part['brace'], g, scale, shift)
        if part['bevel']:
            mod = ob.modifiers.new('eased_edge', 'BEVEL')
            mod.width = part['bevel'] / 100 / max(scale)
            mod.segments = 3 if part['mat'] == WOOD else 2
            mod.limit_method = 'ANGLE'
            mod.angle_limit = math.radians(15)
            mod.harden_normals = part['smooth']
    bpy.context.view_layer.update()


def brace_uv(mesh, brace, g, scale, shift):
    """Grain coordinates (metres) that follow the diagonal brace: U along the brace on its side and
    long faces; the cut faces get across-the-brace coordinates."""
    layer = mesh.uv_layers.get(AUTHORED_UV) or mesh.uv_layers.new(name=AUTHORED_UV)
    ext = brace['ext']
    direction = g
    perp = [0.0, 0.0, 0.0]
    perp[brace['along']] = -g[2]
    perp[2] = g[brace['along']]
    cos = [tuple(v.co[k] * scale[k] + shift[k] for k in range(3)) for v in mesh.vertices]
    for poly in mesh.polygons:
        nrm = [poly.normal[k] / scale[k] for k in range(3)]   # normals map by the inverse fit scale
        ln = math.sqrt(sum(c * c for c in nrm)) or 1.0
        nrm = [c / ln for c in nrm]
        side = abs(nrm[ext]) > .7
        cut = abs(sum(nrm[k] * direction[k] for k in range(3))) > .5
        for i in poly.loop_indices:
            q = cos[mesh.loops[i].vertex_index]
            along = sum(q[k] * direction[k] for k in range(3))
            across = sum(q[k] * perp[k] for k in range(3))
            if side:
                uv = (along, across)
            elif cut:
                uv = (across, q[ext])
            else:
                uv = (along, q[ext])
            layer.data[i].uv = uv
