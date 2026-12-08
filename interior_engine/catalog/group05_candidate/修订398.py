"""固定式屋面天窗（平屋面 / 坡屋面升台安装）：木升台内衬、暖白粉末喷涂铝压盖与外包泛水、石墨色底泛水、双层中空玻璃。

A fixed, curb-mounted roof skylight, built as a manufactured unit sits on its roof:

* Timber curb: four solid light-ash boards (two long boards along the roof slope, Y, and two short
  boards between them, clean butt joints with small eased arrises). Their inner faces line the roof
  opening, so opening_width_cm x opening_height_cm is the clear inside of the curb. Outside, the
  timber is never exposed to the weather: it is covered by the two metal parts below.
* Base flashing (graphite pre-painted steel): one welded collar. A flat apron lies on the roof out to
  the contract footprint, with a hemmed (doubled) outer edge, and turns up the curb faces as an
  upstand.
* Glazing cap and counterflashing (warm white powder-coated aluminium): one welded extrusion frame.
  Its lip clamps the glass through an EPDM gasket (a thin black gasket line shows along the glass),
  its crown has a chamfered inner face and a rounded outer arris, a leg bears on the curb top and an
  apron hangs down outside the curb, overlapping the flashing upstand by about 2 cm with a kicked
  drip edge and a ventilated gap, so the curb-to-roof joint is lapped and weathertight.
* Insulating glass unit: two 4 mm panes (near-neutral, slightly cool body, clear coat, green sawn
  edges) held apart by a matte black warm-edge spacer; the unit is panel_thickness_cm thick overall
  and bears on a black glazing gasket on the curb top. The outer pane carries a faint, soft sky sheen
  (brighter toward the far edge, one broad diagonal band) so it reads as a glazed sheet at the top of
  the curb even in a neutral studio; its image is mapped once across the pane (AUTHORED_UV).
* Cap profile: the visible arrises are real radii in the section itself (6 mm on the outer crown,
  2 mm under the crown, 4 mm where the top meets the chamfered glazing bead, 2.5 mm on the bead
  nose), not only a modifier ease.
* Lining grain: rift/flat-sawn ash with uneven growth-ring widths (log-normal, in growth spurts),
  gentle drift along the board, varying latewood darkness, soft pores and slow tone changes. One
  isotropic 40 cm tile (about 26 px/cm, sampled through AUTHORED_UV), each board starting at its own
  offset; the relief is only a faint pore texture, so the lining is no longer ribbed.

Real-scale part sizes (curb board, sheet thicknesses, profile, gaskets, panes) do not stretch with the
envelope; the envelope and the two opening sizes set the lengths and the height stack:
curb height = height - cap rise - panel thickness - gasket.

Parameter coupling: the contract lets the opening come within 0.8 cm of the outer size, which leaves
no room for the curb, the cap and the flashing. The generator keeps at least MARGIN_MIN cm between
the opening and the outer edge on each side (the opening is clamped there), so a larger opening
still gives a larger opening right up to that limit and every combination builds.

All lengths are centimetres in the finished frame and are mapped back through the contract
calibration, so the default fit and the calibrated fit used for edited parameters both land exactly
on the contract box [-W/2, -D/2, 0] .. [W/2, D/2, H]. No part shares a same-facing plane with
another part; parts that bear on one another meet face to face (contact) only.
"""
import json
import math
from pathlib import Path

# ---------------------------------------------------------------- real-scale sizes (cm)
CURB_T = 3.6          # curb board thickness (opening edge -> curb outer face)
CAP_RISE = 1.9        # cap top above the outer pane top (gasket 0.3 + cap lip 1.6)
GASKET = 0.3          # compressed EPDM gaskets under and over the glass
PANE = 0.4            # each pane of the insulating unit
GLASS_SET = 1.0       # glass edge stops this far inside the curb outer face
LIP = 1.4             # cap lip inner edge, measured out from the opening edge
CAP_OUT = 0.9         # cap apron outer face beyond the curb outer face
SHEET = 0.15          # flashing sheet
UPSTAND = 0.2         # flashing upstand sheet (against the curb)
HEM = 0.8             # hemmed apron edge width
LAP = 2.0             # counterflashing laps over the upstand by this much
MARGIN_MIN = 6.0      # least distance from the opening to the outer edge, per side

GLASS = 'skylight_clear_glass'           # outer pane (carries the visible reflection)
GLASS_INNER = 'skylight_clear_glass_inner'
GLASS_EDGE = 'skylight_glass_edge'
CAP = 'skylight_warm_white_powder_coat'
FLASH = 'skylight_graphite_flashing'
GASKET_MAT = 'skylight_epdm_gasket'
SEAL = 'skylight_edge_seal'
WOOD = 'skylight_ash_lining'

FINISH = {   # name: (sRGB, roughness, metallic, coat)
    CAP: ('ebe7dd', .38, 0.0, .12),
    FLASH: ('50575b', .48, 0.0, .0),
    GASKET_MAT: ('1d2021', .78, 0.0, .0),
    SEAL: ('2a2d2f', .62, 0.0, .0),          # matte black warm-edge spacer
}
WOOD_SRGB = 'cda677'      # light oiled oak/ash tone (visual standard light oak #C99B68)
WOOD_ROUGH = .50
# Per-board shift of the grain tile (tile units, 1 unit = WOOD_TILE_M). The four boards are cut
# from different parts of the log, so their ring phase and slow figure differ and each butt joint
# reads as two boards meeting rather than one continuous sheet folded round the corner.
WOOD_UV_SHIFT = {
    'curb.board.long.l': (.137, .061),
    'curb.board.long.r': (.412, .233),
    'curb.board.short.f': (.289, .347),
    'curb.board.short.b': (.053, .158),
}
CROWN = 2.4           # height of the cap crown band above its shadow-line soffit
CROWN_OUT = 0.4       # the crown stands this far proud of the apron below it
TEX_PX = 1024
WOOD_TILE_M = 0.40    # one 1024 px grain tile covers 40 cm (2 x 2 blocks of 20 cm), ~26 px/cm
WOOD_BUMP = .07       # faint pore relief only
AUTHORED_UV = 'authored_m'   # interior_engine.export.gltf_materials.AUTHORED_UV (metres / tile)
EXPORT_TILE_M = 0.25  # export tile of an image-only material (gltf_materials.tile_size_m)
# Outer pane: near-black, slightly cool body (linear) plus a soft sky sheen (linear peak added).
GLASS_BODY = (.016, .021, .023)
GLASS_SHEEN = (.46, .48, .51)
GLASS_ALPHA = .28

CONTRACT = Path(__file__).resolve().parent / 'contracts' / 'INT-B-398.json'


# ---------------------------------------------------------------- mesh primitives (cm)
def cuboid(lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    assert x1 > x0 and y1 > y0 and z1 > z0, (lo, hi)
    vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    fs = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return vs, fs


def arc(cx, cz, r, a0, a1, steps=4):
    """Points of a circular arc in the (o, z) section, a0 -> a1 degrees, both ends included."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / steps)),
             cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / steps))) for k in range(steps + 1)]


def signed_area(poly):
    return .5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))


def ring(profile, hx, hy):
    """Closed rectangular frame: the section `profile` [(o, z)] swept round the opening with mitred
    corners. o is the outward distance from the opening edge (inner curb face), z the height."""
    prof = list(profile)
    if signed_area(prof) < 0:
        prof.reverse()                       # counter-clockwise in (o, z) -> outward faces
    corners = ((1, -1), (1, 1), (-1, 1), (-1, -1))
    vs = []
    for o, z in prof:
        for sx, sy in corners:
            vs.append((sx * (hx + o), sy * (hy + o), z))
    n = len(prof)
    fs = []
    for k in range(n):
        k2 = (k + 1) % n
        for c in range(4):
            c2 = (c + 1) % 4
            fs.append((k * 4 + c, k * 4 + c2, k2 * 4 + c2, k2 * 4 + c))
    return vs, fs


# ---------------------------------------------------------------- layout
def stack(w, d, h, ow, oh, t):
    """Resolved sizes (cm) for one parameter set."""
    ox = min(ow, w - 2 * MARGIN_MIN)
    oy = min(oh, d - 2 * MARGIN_MIN)
    top = h - CAP_RISE                       # outer pane top
    curb = top - t - GASKET                  # curb top
    assert curb > 6.0, ('curb too low', curb)
    apron = .42 * curb                       # counterflashing drip edge height
    upstand = apron + LAP
    return dict(hx=ox / 2, hy=oy / 2, mx=(w - ox) / 2, my=(d - oy) / 2, top=top, curb=curb,
                lip=top + GASKET, apron=apron, upstand=upstand, t=t, opening=(ox, oy))


def layout(w, d, h, ow, oh, t):
    """Every part as (name, vertices cm, faces, material, bevel cm, smooth)."""
    s = stack(w, d, h, ow, oh, t)
    hx, hy = s['hx'], s['hy']
    T = CURB_T
    parts = []

    def add(name, mesh, mat, bevel, smooth=True):
        parts.append((name, mesh[0], mesh[1], mat, bevel, smooth))

    # Timber curb: long boards along Y (full length), short boards between them (butt joints).
    zc = s['curb']
    for sx in (-1, 1):
        x0, x1 = (hx, hx + T) if sx > 0 else (-hx - T, -hx)
        add(f'curb.board.long.{"r" if sx > 0 else "l"}', cuboid((x0, -hy - T, 0), (x1, hy + T, zc)), WOOD, .2)
    for sy in (-1, 1):
        y0, y1 = (hy, hy + T) if sy > 0 else (-hy - T, -hy)
        add(f'curb.board.short.{"b" if sy > 0 else "f"}', cuboid((-hx, y0, 0), (hx, y1, zc)), WOOD, .2)

    # Base flashing: apron on the roof to the footprint, hemmed edge, upstand against the curb.
    # The apron reach differs on X and Y sides, so the X and Y margins are swept separately and
    # the collar is built as a frame of the larger reach, clipped at the footprint by its own rings.
    mx, my = s['mx'], s['my']
    flash = []
    for o, z in ((T, 0.0), ('M', 0.0), ('M', 2 * SHEET), ('M-', 2 * SHEET), ('M--', SHEET),
                 (T + UPSTAND, SHEET), (T + UPSTAND, s['upstand']), (T, s['upstand'])):
        flash.append((o, z))
    add('base.flashing.collar', flashing_ring(flash, hx, hy, mx, my), FLASH, .05)

    # Glazing cap and counterflashing apron: one welded frame.
    E = T - GLASS_SET                         # glass edge
    oc = T + CAP_OUT                          # apron outer face
    za, lip = s['apron'], s['lip']
    co = oc + CROWN_OUT                       # crown face
    rc, rs, rt, rn = .6, .2, .4, .25          # crown, soffit, bead top and bead nose radii
    tb = rt * math.tan(math.radians(22.5))    # 45 deg bead: tangent length of the top round
    tn = rn * math.tan(math.radians(22.5))
    cap = ([(LIP, lip), (E + .15, lip), (E + .15, zc), (oc - .2, zc), (oc - .2, za + .6),
            (oc + .25, za), (oc + .5, za + .12), (oc, za + .8), (oc, h - CROWN)]
           + arc(co - rs, h - CROWN + rs, rs, -90, 0)            # rounded crown underside arris
           + arc(co - rc, h - rc, rc, 0, 90)                     # rounded outer crown arris
           + arc(2.5 + tb, h - rt, rt, 90, 135, 2)               # top -> 45 deg glazing bead
           + arc(LIP + rn, lip + .5 - tn, rn, 135, 180, 2))      # bead -> vertical nose
    add('glazing.cap.counterflashing', ring(cap, hx, hy), CAP, .06)

    # Gaskets: glazing tape on the curb top, wedge gasket between the glass and the cap lip.
    add('glazing.gasket.lower', ring([(1.0, zc), (2.3, zc), (2.3, zc + GASKET), (1.0, zc + GASKET)], hx, hy), GASKET_MAT, .05)
    top = s['top']
    add('glazing.gasket.upper', ring([(1.2, top), (E, top), (E, lip), (LIP, lip), (1.15, top + .18)], hx, hy), GASKET_MAT, .04)

    # Insulating glass unit: two panes and the edge seal between them.
    z0 = zc + GASKET
    add('glass.pane.inner', cuboid((-hx - E, -hy - E, z0), (hx + E, hy + E, z0 + PANE)), GLASS_INNER, .04, False)
    add('glass.pane.outer', cuboid((-hx - E, -hy - E, top - PANE), (hx + E, hy + E, top)), GLASS, .04, False)
    add('glass.edge.seal', ring([(1.5, z0 + PANE), (E, z0 + PANE), (E, top - PANE), (1.5, top - PANE)], hx, hy), SEAL, .03)
    return parts, s


def flashing_ring(profile, hx, hy, mx, my):
    """Like ring(), but the apron reaches mx on the X sides and my on the Y sides.
    Profile o entries 'M', 'M-', 'M--' stand for the reach, reach - hem, reach - hem - 0.1."""
    def resolve(o, m):
        if o == 'M':
            return m
        if o == 'M-':
            return m - HEM
        if o == 'M--':
            return m - HEM - .1
        return o
    probe = [(resolve(o, 10.0), z) for o, z in profile]
    prof = list(profile)
    if signed_area(probe) < 0:
        prof.reverse()
    corners = ((1, -1), (1, 1), (-1, 1), (-1, -1))
    vs = []
    for o, z in prof:
        ox, oy = resolve(o, mx), resolve(o, my)
        for sx, sy in corners:
            vs.append((sx * (hx + ox), sy * (hy + oy), z))
    n = len(prof)
    fs = []
    for k in range(n):
        k2 = (k + 1) % n
        for c in range(4):
            c2 = (c + 1) % 4
            fs.append((k * 4 + c, k * 4 + c2, k2 * 4 + c2, k2 * 4 + c))
    return vs, fs


def fit_of(dims):
    """Scale and shift (metres) that the runtime applies to this item when a parameter is edited."""
    ref = json.loads(CONTRACT.read_bytes())['calibration']
    return list(ref['fit_scale']), [r * v / 100 for r, v in zip(ref['fit_offset_relative'], dims)]


# ---------------------------------------------------------------- materials
def _lin(c):
    return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4


def _rgb(hexcode):
    return tuple(_lin(int(hexcode[i:i + 2], 16) / 255) for i in (0, 2, 4))


def _principled(mat):
    return next(node for node in mat.node_tree.nodes if node.type == 'BSDF_PRINCIPLED')


def _put(p, name, value):
    if name in p.inputs:
        p.inputs[name].default_value = value


def ash_tile(n=TEX_PX // 2, seed=398):
    """One half-tile block (WOOD_TILE_M / 2 square) of rift/flat-sawn ash; columns run along the grain.

    Growth rings have log-normal widths grouped in growth spurts (wide and tight runs), drift gently
    along the board and vary in latewood darkness; pores are soft short streaks in the earlywood;
    slow tone bands and fine fibre break up the rest. Every term has whole periods per block, so the
    2 x 2 tiling is unchanged by the export's half-tile cross-fade. Returns shade multipliers (mean 1)
    and a pore relief (1 = surface)."""
    import numpy as np
    tau = 2 * math.pi
    rng = np.random.default_rng(seed)
    v, u = np.mgrid[:n, :n].astype(np.float32) / n
    nr = 56                                   # rings per 20 cm block: 3.6 mm mean, 1-8 mm spread
    k = np.arange(nr)
    widths = (rng.lognormal(0, .40, nr) * (1 + .55 * np.sin(tau * 2 * k / nr + 1.1))
              * (1 + .25 * np.sin(tau * 5 * k / nr + .3)))
    widths = np.clip(widths, .25, None)
    widths = widths / widths.sum() * nr
    starts = np.concatenate([[0], np.cumsum(widths)[:-1]])
    ph = rng.uniform(0, tau, 12)
    q = (nr * v + .55 * np.sin(tau * (u + .12 * np.sin(tau * v + ph[0])) + ph[1])
         + .30 * np.sin(tau * (u + 2 * v) + ph[2]) + .12 * np.sin(tau * (2 * u - 3 * v) + ph[3])
         + .05 * np.sin(tau * (4 * u + 5 * v) + ph[4]) + 2.4 * np.sin(tau * v + ph[5])
         + .9 * np.sin(tau * 3 * v + ph[11]))
    q = np.mod(q, nr)
    idx = np.clip(np.searchsorted(starts, q.ravel(), side='right') - 1, 0, nr - 1).reshape(q.shape)
    into = (q - starts[idx]) / widths[idx]
    depth = rng.uniform(.45, 1.15, nr)[idx]
    tone_ring = rng.normal(0, .018, nr)[idx]
    late = np.exp(-(1 - into) / .09) + .4 * np.exp(-into / .03)
    early = np.exp(-into / .25)

    def streaks(prob, length):
        hit = (rng.random((n, n)) < prob).astype(np.float32)
        hit = np.maximum(hit, np.roll(hit, 1, axis=0))
        c = np.cumsum(np.concatenate([hit[:, -length:], hit], axis=1), axis=1)
        return np.minimum(c[:, length:] - c[:, :-length], 1.0)
    pores = streaks(.002 + .020 * early, 9) + .5 * streaks(.0004 + .003 * early, 26)
    pores = np.minimum(pores, 1.3)
    pores = .5 * pores + .25 * (np.roll(pores, 1, axis=0) + np.roll(pores, -1, axis=0))
    m = 16
    coarse = rng.standard_normal((n, n // m)).astype(np.float32)
    t = np.arange(m, dtype=np.float32) / m
    t = t * t * (3 - 2 * t)
    fib = np.repeat(coarse, m, axis=1)
    fib = fib + (np.repeat(np.roll(coarse, -1, axis=1), m, axis=1) - fib) * np.tile(t, n // m)[None, :]
    fib = (fib + np.roll(fib, 1, axis=0)) * .5
    tone = (.022 * np.sin(tau * (v + .1 * np.sin(tau * u + ph[6])) + ph[7]) + .016 * np.sin(tau * (3 * v + u) + ph[8])
            + .012 * np.sin(tau * (2 * u - 5 * v) + ph[9]) + .010 * np.sin(tau * 7 * v + ph[10]))
    shade = 1 + tone + tone_ring - .20 * late * depth - .03 * early - .045 * pores + .010 * fib
    shade = shade / float(shade.mean())
    relief = np.clip(1 - .9 * pores, 0, 1)
    return shade.astype(np.float32), relief.astype(np.float32)


def _image(name, rgb, data=False):
    """Byte image from an (s, s, 3) array; colour images take sRGB values through .pixels."""
    import bpy
    import numpy as np
    s = rgb.shape[0]
    tex = np.ones((s, s, 4), np.float32)
    tex[:, :, :3] = rgb
    img = bpy.data.images.new(name, width=s, height=s, alpha=False, is_data=data)
    if data:
        img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    return img


def wood_material():
    import bpy
    import numpy as np
    if bpy.data.materials.get(WOOD) is not None:
        return
    mat = bpy.data.materials.new(WOOD)
    mat.use_nodes = True
    nt = mat.node_tree
    p = _principled(mat)
    shade, relief = ash_tile()
    base = np.array([int(WOOD_SRGB[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
    warm = (1 - shade)[:, :, None] * np.array([-.10, 0, .22], np.float32)
    col = np.clip(base[None, None, :] * shade[:, :, None] - warm, 0, 1)
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = _image('Texture_' + WOOD, np.tile(col, (2, 2, 1)))
    node.extension = 'REPEAT'
    nt.links.new(node.outputs['Color'], p.inputs['Base Color'])
    hnode = nt.nodes.new('ShaderNodeTexImage')
    hnode.image = _image('Relief_' + WOOD, np.repeat(np.tile(relief, (2, 2))[:, :, None], 3, axis=2), data=True)
    hnode.extension = 'REPEAT'
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = WOOD_BUMP
    if 'Distance' in bump.inputs:
        bump.inputs['Distance'].default_value = .0003
    nt.links.new(hnode.outputs['Color'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    _put(p, 'Metallic', 0.0)
    _put(p, 'Roughness', WOOD_ROUGH)
    mat.diffuse_color = (*_rgb(WOOD_SRGB), 1)


def sheen_image(px=TEX_PX):
    """Outer pane colour (linear): dark cool body plus a soft sky sheen. The pane is mapped onto the
    central half of the tile (0.25..0.75 in u and v), which the export's seamless cross-fade leaves
    untouched; outside it the pattern is edge-extended. s runs along +X, t along +Y of the pane."""
    import numpy as np
    c = (np.arange(px, dtype=np.float32) + .5) / px
    s = np.clip((c - .25) / .5, 0, 1)[None, :]
    t = np.clip((c - .25) / .5, 0, 1)[:, None]
    d = .62 * s + .78 * t
    band = np.exp(-((d - .90) / .13) ** 2)                 # broad sky band toward the far corner
    streak = np.exp(-((d - 1.14) / .035) ** 2)             # a narrower parallel second reflection
    fall = .5 * (t + (1 - s))                              # Fresnel: brighter toward the far edge
    sheen = np.clip(.62 * band + .30 * streak + .22 * fall, 0, 1)
    body = np.array(GLASS_BODY, np.float32)[None, None, :]
    lift = np.array(GLASS_SHEEN, np.float32)[None, None, :]
    return body + lift * sheen[:, :, None]


def _srgb(x):
    import numpy as np
    x = np.clip(x, 0, 1)
    return np.where(x <= .0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - .055)


def make_materials():
    """Every material this item uses, created under its own name before the parts ask for it."""
    import bpy
    for key, (hexcode, rough, metal, coat) in FINISH.items():
        if bpy.data.materials.get(key) is not None:
            continue
        mat = bpy.data.materials.new(key)
        mat.use_nodes = True
        p = _principled(mat)
        rgb = _rgb(hexcode)
        _put(p, 'Base Color', (*rgb, 1)); _put(p, 'Metallic', metal); _put(p, 'Roughness', rough)
        if coat:
            _put(p, 'Coat Weight', coat); _put(p, 'Coat Roughness', .25)
        mat.diffuse_color = (*rgb, 1)
    # Glass: no transmission lobe (the web viewer drops transmissive panes behind another
    # transmissive pane). The outer pane has a near-black, slightly cool body (so the view through it
    # darkens a little instead of being veiled grey-green), a faint sky sheen in its colour image and
    # a clear specular + coat layer; the inner pane is nearly black and faint, so the two do not add
    # up to a milky film. The sawn edges keep the green of float glass.
    for key, tint, alpha, rough in ((GLASS, GLASS_BODY, GLASS_ALPHA, .01), (GLASS_INNER, (.010, .014, .015), .06, .01),
                                    (GLASS_EDGE, (.10, .26, .20), .65, .10)):
        if bpy.data.materials.get(key) is not None:
            continue
        mat = bpy.data.materials.new(key)
        mat.use_nodes = True
        p = _principled(mat)
        _put(p, 'Base Color', (*tint, 1)); _put(p, 'Metallic', 0.0); _put(p, 'Roughness', rough)
        _put(p, 'Transmission Weight', 0.0); _put(p, 'IOR', 1.52); _put(p, 'Specular IOR Level', 1.0)
        _put(p, 'Alpha', alpha)
        if key != GLASS_EDGE:
            _put(p, 'Coat Weight', 1.0); _put(p, 'Coat Roughness', .02); _put(p, 'Coat IOR', 1.52)
        if key == GLASS:
            node = mat.node_tree.nodes.new('ShaderNodeTexImage')
            node.image = _image('Texture_' + GLASS, _srgb(sheen_image()))
            node.extension = 'EXTEND'
            mat.node_tree.links.new(node.outputs['Color'], p.inputs['Base Color'])
        mat.diffuse_color = (*tint, alpha)
        if hasattr(mat, 'surface_render_method'):
            mat.surface_render_method = 'BLENDED'
        mat.use_backface_culling = False
    wood_material()


# ---------------------------------------------------------------- texture coordinates
def export_frame(material, name):
    """(export tile in metres, island offset in tile units) that the glTF step will apply."""
    import hashlib
    h = hashlib.sha256(f'{name}:0'.encode('utf-8')).digest()
    tile, shift = EXPORT_TILE_M, (h[0] / 255 * 2, h[1] / 255 * 2)
    try:
        from interior_engine.export import gltf_materials
        tile, shift = gltf_materials.tile_size_m(material), gltf_materials._offset(f'{name}:0')
    except Exception:
        pass
    return tile, shift


def authored(ob, verts_cm, uv_of):
    """Write AUTHORED_UV (export-tile metres) on every loop of the FINAL mesh (bevel already applied).

    uv_of(point_cm, normal_axis, polygon) -> (u, v, final) gives either final tile coordinates
    (final=True; the glTF step maps authored / tile + island offset back onto them exactly) or plain
    metres (final=False, used for flat-colour faces). Every loop is written from its own vertex
    position, so nothing here depends on how the bevel interpolated face data."""
    mesh = ob.data
    tile, (ou, ov) = export_frame(mesh.materials[0] if mesh.materials else None, ob.name)
    layer = mesh.uv_layers.get(AUTHORED_UV) or mesh.uv_layers.new(name=AUTHORED_UV)
    for poly in mesh.polygons:
        axis = max(range(3), key=lambda k: abs(poly.normal[k]))
        for li in poly.loop_indices:
            uu, vv, final = uv_of(verts_cm[mesh.loops[li].vertex_index], axis, poly)
            layer.data[li].uv = ((uu - ou) * tile, (vv - ov) * tile) if final else (uu, vv)


def board_uv(long_axis, shift):
    """Grain along the board's long axis on every face; isotropic WOOD_TILE_M tile, own offset."""
    def uv_of(p, axis, poly=None):
        others = [k for k in range(3) if k != long_axis]
        if axis != long_axis:
            a, c = long_axis, next(k for k in others if k != axis)
        else:
            a, c = others[0], others[1]
        return p[a] / 100 / WOOD_TILE_M + shift[0], p[c] / 100 / WOOD_TILE_M + shift[1], True
    return uv_of


def pane_uv(lo, hi):
    """Glass faces (top and bottom): the pane once across the central half of its tile (see
    sheen_image). Edge faces (sawn edges, arrises, corner facets; flat green colour): a plain metre
    projection onto the two axes the face does not look along, so no edge face has a zero-area UV
    triangle and its tangent frame is well defined."""
    def uv_of(p, axis, poly):
        if poly.material_index == 0:
            return (.25 + .5 * (p[0] - lo[0]) / (hi[0] - lo[0]), .25 + .5 * (p[1] - lo[1]) / (hi[1] - lo[1]), True)
        a, c = [k for k in range(3) if k != axis]
        return p[a] / 100, p[c] / 100, False
    return uv_of


# ---------------------------------------------------------------- build
def freeze(held, scale, shift):
    """Apply the bevel of the boards and panes here, then write their face data from the final mesh.

    Byte-reproducibility: the bevel modifier interpolates face data (UVs, material index) of its new
    faces from a representative face that it does not always pick the same way, so the same source
    could export a pane corner UV as 0.75 or 0.74999994 (and with it a different tangent on the
    zero-area sawn-edge UV faces). Here every face that carries data the exporter keeps is written
    from final positions only: material index from the face normal, AUTHORED_UV from the vertex
    position (non-degenerate on every face). The other parts take box-projected UVs from positions
    in the exporter, and their bevel positions and normals do not depend on that choice."""
    import bpy
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    meshes = [bpy.data.meshes.new_from_object(ob.evaluated_get(graph), depsgraph=graph,
                                              preserve_all_data_layers=True) for ob, *_ in held]
    for (ob, name, mat, verts), mesh in zip(held, meshes):
        old = ob.data
        ob.modifiers.clear()
        ob.data = mesh
        bpy.data.meshes.remove(old)
        mesh.name = name
        mesh.materials.clear()
        mesh.materials.append(bpy.data.materials[mat])
        cm = [tuple((v.co[k] * scale[k] + shift[k]) * 100 for k in range(3)) for v in mesh.vertices]
        if mat == WOOD:
            authored(ob, cm, board_uv(1 if '.long.' in name else 0, WOOD_UV_SHIFT.get(name, (0, 0))))
            continue
        # Panes: the two broad faces are glass, everything round the edge takes the green edge finish.
        mesh.materials.append(bpy.data.materials[GLASS_EDGE])
        for poly in mesh.polygons:
            poly.material_index = 0 if abs(poly.normal.z) > .9 else 1
        if mat == GLASS:
            xs = [v[0] for v in verts]
            ys = [v[1] for v in verts]
            authored(ob, cm, pane_uv((min(xs), min(ys)), (max(xs), max(ys))))
        elif mesh.uv_layers.get(AUTHORED_UV) is not None:
            mesh.uv_layers.remove(mesh.uv_layers[AUTHORED_UV])
        mesh.update()


def build(n, b):
    import bpy
    w, d, h = [float(v) for v in b.dims]
    p = b.params
    parts, _ = layout(w, d, h, float(p['opening_width_cm']), float(p['opening_height_cm']),
                      float(p['panel_thickness_cm']))
    scale, shift = fit_of(b.dims)
    to_m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    make_materials()
    held = []
    for name, verts, faces, mat, bevel, smooth in parts:
        ob = b.create(name, [to_m(v) for v in verts], faces, mat, smooth, recalc=True)
        if bevel:
            mod = ob.modifiers.new('eased_arris', 'BEVEL')
            mod.width = bevel / 100 / max(scale)
            mod.segments = 1 if mat in (GLASS, GLASS_INNER) else 2
            mod.limit_method = 'ANGLE'
            mod.angle_limit = math.radians(30)
            mod.use_clamp_overlap = True
            mod.harden_normals = bool(smooth)
        if mat in (WOOD, GLASS, GLASS_INNER):
            held.append((ob, name, mat, verts))
    freeze(held, scale, shift)
