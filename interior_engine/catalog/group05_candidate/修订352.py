"""餐用长凳（双端梯形腿）：两块拼合的白蜡木坐板、两端横向木帽、外撇端腿与楔钉贯通拉档。

A backless trestle dining bench in one light, oiled ash finish (Nordic/Japanese, warm white + light
wood). Front = local -Y, width along X, height +Z. All sizes below are centimetres of the finished
(fitted) piece.

Seat
* Two edge-glued boards make the sitting surface: their top is exactly seat_height_cm and together
  they are seat_depth_cm wide. They are 3.6 cm thick; the long front and rear edges are undercut
  (2.0 cm visible edge, then a 1.6 x 2.2 cm chamfer underneath), so the top reads light. Where the
  two boards meet, their eased arrises form a fine V joint (no through gap).
* A breadboard end cap (4.5 cm wide, long grain running front to back) closes each end of the
  seat; the board ends are tongued 1 cm into it. The contract puts the overall height
  (height_cm, 48 cm by default) above the seat top (46 cm), and on a backless bench the only part
  that may stand above the sitting surface is at the ends, outside the sitting area: the two caps
  rise height_cm - seat_height_cm above the seat (2 cm by default) as a softly rounded end lip.
  Nothing runs along the front or rear edge of the seat.

Trestles (one at each end, centred 35.2 % of the width from the middle, as in the original recipe)
* Two splayed legs (6.0 cm at the foot, 5.0 cm under the bearer, 5.5 cm thick); their feet reach
  the full depth_cm.
* A top bearer under the seat (5 cm deep, chamfered ends, 0.4 cm proud of the leg faces) that
  carries the boards; the legs are let into it.
* A lower tie between the legs (set in 0.6 cm from the leg faces).
* One central stretcher passes through both ties and is locked outside each by a tapered wedge.

Every part is a closed solid; parts that rest on or enter another are let in by 0.03-0.05 cm or
tongued in (no coincident faces). Hard edges carry real-scale eased arrises (0.25-0.4 cm, 3
segments), applied here so that the authored grain coordinates are computed on the final mesh.

Finish: frame_finish_ref (oiled_ash / smoked_oak) selects a generated long-grain and a matching
end-grain texture (same tone family; end grain only on cut ends: stretcher ends, bearer ends,
cap ends, wedge ends). One texture period is half the 1024 px export tile (12.5 cm of 25 cm, about
41 px per cm), so the exporter's seamless pass leaves it unchanged; repeated parts differ by the
exporter's per-part offsets. The splayed legs carry their own grain coordinates (AUTHORED_UV,
metres) so their grain follows the leg.

Geometry is mapped back through the contract calibration, so both the default fit and the
calibrated fit used for edited parameters land exactly on the contract box (feet at +-depth/2,
seat ends at +-width/2, floor at 0, cap tops at height_cm). front_clearance_cm is placement
metadata and has no geometry.
"""
import hashlib
import json
import math
from pathlib import Path

AUTHORED_UV = 'authored_m'
HALF = 512                 # texture period in px (half of the 1024 px export tile)

BOARD_T = 3.6              # seat board thickness
EDGE_VIS = 2.0             # visible vertical part of the long seat edges
UNDERCUT_W = 2.2           # depth of the underside chamfer on the long edges
JOINT_LAP = .03            # the two boards overlap this much at the glue line
CAP_W = 4.5                # breadboard end cap width (X)
CAP_PROUD = .25            # cap stands this far past the board long edges (Y)
CAP_BELOW = .3             # cap bottom below the board underside
TONGUE = 1.0               # board ends run this far into the caps
LEG_T = 5.5                # trestle thickness (X)
LEG_FOOT = 6.0             # leg width at the floor (Y)
LEG_TOP = 5.0              # leg width under the bearer
BEARER_H = 5.0
BEARER_PROUD = .4
BEARER_CHAMFER = 2.2
TIE_SET = .6               # lower tie faces set in from the leg faces
TIE_H = 7.4
STR_W = 4.2                # stretcher section (Y x Z)
STR_H = 5.4
WEDGE_W = 2.4              # wedge width (Y)
WEDGE_TOP = 1.7            # wedge thickness (X) at the top and bottom
WEDGE_BOT = 1.15
WEDGE_UP = 2.8             # wedge stands above / below the stretcher
WEDGE_DOWN = 2.2
TENON_PAST = 3.0           # stretcher end beyond the wedge
LET = .05                  # let-in of seated parts
HEEL = 1.5                 # plumb outer face at the foot

FINISH = {   # long grain sRGB, end grain sRGB, roughness
    'oiled_ash': ('d6bc93', 'caac82', .58),
    'smoked_oak': ('8f7457', '7d6349', .55),
}


# ---------------------------------------------------------------- mesh primitives (cm)
def prism(poly, lo, hi, axis):
    """Closed prism of a convex polygon given in the two other axes (in order)."""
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


def cuboid(lo, hi):
    return prism([(lo[1], lo[2]), (hi[1], lo[2]), (hi[1], hi[2]), (lo[1], hi[2])], lo[0], hi[0], 0)


def arc(cx, cz, r, a0, a1, segs):
    """Points of an arc (degrees), both ends included."""
    out = []
    for j in range(segs + 1):
        a = math.radians(a0 + (a1 - a0) * j / segs)
        out.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return out


def dedupe(poly, tol=1e-6):
    out = []
    for p in poly:
        if not out or abs(p[0] - out[-1][0]) > tol or abs(p[1] - out[-1][1]) > tol:
            out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) <= tol and abs(out[0][1] - out[-1][1]) <= tol:
        out.pop()
    return out


# ---------------------------------------------------------------- layout (cm)
def layout(w, d, h, sh, sd):
    parts = []

    def add(name, shell, grain, bevel, leg=None):
        parts.append(dict(name=name, verts=shell[0], faces=shell[1], grain=grain, bevel=bevel, leg=leg))

    rise = max(0.0, h - sh)
    zsb = sh - BOARD_T                    # seat underside
    xi = w / 2 - CAP_W                    # inner face of the caps
    # ---- seat boards (extruded along X); tongues run into the caps when the caps stand proud
    tongue = TONGUE if rise >= .05 else -.02
    for side, name in ((-1, 'seat.board.front'), (1, 'seat.board.rear')):
        outer = side * sd / 2
        inner = -side * JOINT_LAP
        poly = [(inner, zsb), (outer - side * UNDERCUT_W, zsb), (outer, zsb + BOARD_T - EDGE_VIS),
                (outer, sh), (inner, sh)]
        if side < 0:
            poly = list(reversed(poly))
        add(name, prism(poly, -xi - tongue, xi + tongue, 0), (1, 0, 0), .3)
    # ---- breadboard end caps (extruded along Y), rounded top rising to the overall height
    half = sd / 2 + CAP_PROUD if sd / 2 + CAP_PROUD <= d / 2 + 1e-9 else sd / 2 - CAP_PROUD
    zcb = zsb - CAP_BELOW
    r1 = min(1.2, max(.02, .6 * rise)) if rise >= .05 else 0.0
    r2 = min(.8, .2 * (h - zcb))
    for sx, name in ((-1, 'seat.end_cap.left'), (1, 'seat.end_cap.right')):
        xo = w / 2
        poly = [(xo, zcb), (xi, zcb)]
        if r1 > 0:
            poly += arc(xi + r1, h - r1, r1, 180, 90, 6)
        else:
            poly += [(xi, h)]
        poly += arc(xo - r2, h - r2, r2, 90, 0, 4)
        poly = dedupe([(sx * x, z) for x, z in poly])
        if sx < 0:
            poly = list(reversed(poly))
        # prism axis 1 (Y): the polygon is in (X, Z)
        add(name, prism(poly, -half, half, 1), (0, 1, 0), .3)
    # ---- trestles
    xt = .352 * w
    bearer_top = zsb + LET
    bearer_bot = zsb - BEARER_H
    yb = sd / 2 - UNDERCUT_W - .4          # bearer ends stay inside the undercut
    yto = yb - 3.0                         # leg top outer corner (clear of the bearer chamfer)
    zt = bearer_bot + LET                  # leg tops let into the bearer
    yfo = d / 2                            # feet reach the full depth
    zc = max(11.0, .30 * sh)               # stretcher / tie centre height
    for sx, tag in ((-1, 'left'), (1, 'right')):
        x0, x1 = sx * xt - LEG_T / 2, sx * xt + LEG_T / 2
        c = BEARER_CHAMFER
        bearer = [(-yb + c, bearer_bot), (yb - c, bearer_bot), (yb, bearer_bot + c), (yb, bearer_top),
                  (-yb, bearer_top), (-yb, bearer_bot + c)]
        add(f'trestle.{tag}.bearer', prism(bearer, x0 - BEARER_PROUD, x1 + BEARER_PROUD, 0), (0, 1, 0), .3)
        centre = []
        for sy, pos in ((-1, 'front'), (1, 'rear')):
            foot_o, foot_i = sy * yfo, sy * (yfo - LEG_FOOT)
            top_o, top_i = sy * yto, sy * (yto - LEG_TOP)
            # a short plumb heel at the outer foot keeps the depth extent on a flat face
            poly = [(foot_i, 0.0), (foot_o, 0.0), (foot_o, HEEL), (top_o, zt), (top_i, zt)]
            if sy < 0:
                poly = list(reversed(poly))
            gy, gz = (top_o + top_i) / 2 - (foot_o + foot_i) / 2, zt
            ln = math.hypot(gy, gz)
            g = (0.0, gy / ln, gz / ln)
            foot_c = (foot_o + foot_i) / 2
            add(f'trestle.{tag}.leg.{pos}', prism(poly, x0, x1, 0), g, .35,
                leg=dict(origin=(sx * xt, foot_c, 0.0), axis=g))
            # leg centre line at the tie height
            centre.append(foot_c + (zc / zt) * ((top_o + top_i) / 2 - foot_c))
        tx = LEG_T / 2 - TIE_SET
        add(f'trestle.{tag}.tie', cuboid((sx * xt - tx, centre[0], zc - TIE_H / 2),
                                         (sx * xt + tx, centre[1], zc + TIE_H / 2)), (0, 1, 0), .3)
    # ---- through stretcher and wedges
    face = xt + LEG_T / 2 - TIE_SET        # outer face of each tie
    end = face + WEDGE_TOP + TENON_PAST
    add('stretcher', cuboid((-end, -STR_W / 2, zc - STR_H / 2), (end, STR_W / 2, zc + STR_H / 2)), (1, 0, 0), .4)
    for sx, tag in ((-1, 'left'), (1, 'right')):
        zlo, zhi = zc - STR_H / 2 - WEDGE_DOWN, zc + STR_H / 2 + WEDGE_UP
        a = face - .04
        poly = [(a, zlo), (face + WEDGE_BOT, zlo), (face + WEDGE_TOP, zhi), (a, zhi)]
        poly = [(sx * x, z) for x, z in poly]
        if sx < 0:
            poly = list(reversed(poly))
        add(f'stretcher.wedge.{tag}', prism(poly, -WEDGE_W / 2, WEDGE_W / 2, 1), (0, 0, 1), .25)
    return parts


# ---------------------------------------------------------------- calibration
def fit_of(n, dims):
    scale, shift = [1., 1., 1.], [0., 0., 0.]
    try:
        ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
        scale = list(ref['fit_scale'])
        shift = [r * v / 100 for r, v in zip(ref['fit_offset_relative'], dims)]
    except (OSError, KeyError, ValueError):
        pass
    return scale, shift


# ---------------------------------------------------------------- generated finishes
def _field(rng, n, su, sv):
    """Periodic gaussian-filtered noise, unit deviation; su/sv: correlation in px along u / v."""
    import numpy as np
    fu = np.fft.fftfreq(n)[None, :]
    fv = np.fft.fftfreq(n)[:, None]
    spec = np.fft.fft2(rng.standard_normal((n, n)))
    spec *= np.exp(-2 * (math.pi * fu * su) ** 2 - 2 * (math.pi * fv * sv) ** 2)
    f = np.real(np.fft.ifft2(spec))
    return (f - f.mean()) / (f.std() + 1e-12)


def long_grain(seed, rings, n=HALF):
    """Flat-sawn ring-porous hardwood, grain along u. One period = 12.5 cm (0.24 mm per px).
    Uneven growth rings, each with a porous earlywood band of short pore streaks and denser
    latewood; the rings wander slowly along the board. Returns (rgb multiplier, relief 0..1)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    v, u = np.mgrid[:n, :n].astype(np.float64) / n
    tau = 2 * math.pi
    ring = (rings * v + .55 * np.sin(tau * 2 * v + .4) + .30 * np.sin(tau * 5 * v + 2.0)
            + .45 * _field(rng, n, 420, 110) + .10 * _field(rng, n, 90, 25))
    frac = ring - np.floor(ring)
    streak = _field(rng, n, 9, .8)
    fibre = _field(rng, n, 70, .7)
    early = (np.exp(-((frac - .12) / .10) ** 2) + np.exp(-((frac - 1.12) / .10) ** 2)) * (.75 + .25 * np.clip(fibre, -1.5, 1.5))
    late = np.clip((frac - .35) / .6, 0, 1) ** 2
    edge = np.exp(-((frac - .96) / .04) ** 2)
    pores = np.clip(streak - 1.0, 0, None) * (.2 + 1.5 * early)
    broad = _field(rng, n, 260, 140)
    lum = (1.05 - .15 * early - .05 * late - .05 * edge - .20 * np.clip(pores, 0, 1.4)
           + .014 * fibre + .02 * broad)
    dark = np.clip(1 - lum, 0, None)
    rgb = np.stack([lum + .10 * dark, lum, lum - .12 * dark], axis=2)
    relief = .55 + .03 * fibre - .45 * np.clip(pores, 0, 1) - .10 * early + .05 * late
    return rgb, np.clip(relief, 0, 1)


def end_grain(seed, n=HALF):
    """End grain: ring lines about 3 mm apart, gently curved, with rings of open pores."""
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


def timber(b, key, srgb, maker, rough, strength):
    """Wood material with a generated colour image and relief (bump, baked to a normal map on export)."""
    import bpy
    import numpy as np
    mat = b.material(key)
    if mat.get('generated_352'):
        return mat
    rgb, relief = maker()
    base = np.array([int(srgb[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    colour = np.clip(base[None, None, :] * rgb, 0, 1)
    s = 2 * HALF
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
    shader = next(nd for nd in tree.nodes if nd.type == 'BSDF_PRINCIPLED')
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
    mat['generated_352'] = True
    return mat


def materials(b, ref):
    long_srgb, end_srgb, rough = FINISH.get(ref, FINISH['oiled_ash'])
    seed = 352 if ref == 'oiled_ash' else 3520
    rings = 30 if ref == 'oiled_ash' else 24
    longk, endk = f'bench352_{ref}_long_grain', f'bench352_{ref}_end_grain'
    timber(b, longk, long_srgb, lambda: long_grain(seed, rings), rough, .22)
    timber(b, endk, end_srgb, lambda: end_grain(seed + 1), rough + .08, .3)
    return longk, endk


# ---------------------------------------------------------------- build
def leg_uv(mesh, leg, name, scale, shift):
    """Grain coordinates (metres) along the splayed leg; computed on the final (bevelled) mesh."""
    layer = mesh.uv_layers.get(AUTHORED_UV) or mesh.uv_layers.new(name=AUTHORED_UV)
    hsh = hashlib.sha256(f'352:{name}'.encode()).digest()
    ou, ov = hsh[0] / 255 * .125, hsh[1] / 255 * .125
    g = leg['axis']
    perp = (0.0, -g[2], g[1])
    o = leg['origin']
    cos = [tuple((v.co[k] * scale[k] + shift[k]) * 100 - o[k] for k in range(3)) for v in mesh.vertices]
    for poly in mesh.polygons:
        nrm = [poly.normal[k] / scale[k] for k in range(3)]
        ln = math.sqrt(sum(c * c for c in nrm)) or 1.0
        nrm = [c / ln for c in nrm]
        side = abs(nrm[0]) > .7
        cut = abs(sum(nrm[k] * g[k] for k in range(3))) > .5
        for i in poly.loop_indices:
            q = cos[mesh.loops[i].vertex_index]
            along = sum(q[k] * g[k] for k in range(3))
            across = sum(q[k] * perp[k] for k in range(3))
            if side:
                uv = (along, across)
            elif cut:
                uv = (across, q[0])
            else:
                uv = (along, q[0])
            layer.data[i].uv = (round(uv[0] / 100 + ou, 7), round(uv[1] / 100 + ov, 7))


def build(n, b):
    import bpy
    w, d, h = [float(v) for v in b.dims]
    p = b.params
    sh = float(p.get('seat_height_cm', 46.0))
    sd = float(p.get('seat_depth_cm', 40.0))
    ref = p.get('frame_finish_ref', 'oiled_ash')
    scale, shift = fit_of(n, b.dims)
    to_m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    longk, endk = materials(b, ref)
    for part in layout(w, d, h, sh, sd):
        ob = b.create(part['name'], [to_m(v) for v in part['verts']], part['faces'], longk, recalc=True)
        mesh = ob.data
        mesh.materials.append(b.material(endk))
        g = part['grain']
        for poly in mesh.polygons:
            nrm = [poly.normal[k] / scale[k] for k in range(3)]
            ln = math.sqrt(sum(c * c for c in nrm)) or 1.0
            if abs(sum(nrm[k] * g[k] for k in range(3))) / ln > .7:
                poly.material_index = 1
        mod = ob.modifiers.new('eased_arris', 'BEVEL')
        mod.width = part['bevel'] / 100 / max(scale)
        mod.segments = 3
        mod.limit_method = 'ANGLE'
        mod.angle_limit = math.radians(30)
        mod.use_clamp_overlap = True
        tri = ob.modifiers.new('ngon_triangles', 'TRIANGULATE')
        tri.min_vertices = 5
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        final = bpy.data.meshes.new_from_object(ob.evaluated_get(graph), depsgraph=graph, preserve_all_data_layers=True)
        ob.modifiers.clear()
        ob.data = final
        if part['leg']:
            leg_uv(final, part['leg'], part['name'], scale, shift)
    bpy.context.view_layer.update()
