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
* Insulating glass unit: two 4 mm panes (clear, faint grey-green body, strong specular, green sawn
  edges) held apart by a dark edge-seal spacer; the unit is panel_thickness_cm thick overall and
  bears on a black glazing gasket on the curb top.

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
    SEAL: ('3a3f42', .45, .35, .0),
}
WOOD_SRGB = 'cda677'      # light oiled oak/ash tone (visual standard light oak #C99B68)
WOOD_ROUGH = .50
# Per-board shift of the grain tile (UV units, 1 unit = 25 cm). The four boards are cut from
# different parts of the log, so their ring phase and slow figure differ and each butt joint reads
# as two boards meeting rather than one continuous sheet folded round the corner.
WOOD_UV_SHIFT = {
    'curb.board.long.l': (.137, .061),
    'curb.board.long.r': (.412, .233),
    'curb.board.short.f': (.289, .347),
    'curb.board.short.b': (.053, .158),
}
CROWN = 2.4           # height of the cap crown band above its shadow-line soffit
CROWN_OUT = 0.4       # the crown stands this far proud of the apron below it
TEX_PX = 1024

CONTRACT = Path(__file__).resolve().parent / 'contracts' / 'INT-B-398.json'


# ---------------------------------------------------------------- mesh primitives (cm)
def cuboid(lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    assert x1 > x0 and y1 > y0 and z1 > z0, (lo, hi)
    vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    fs = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return vs, fs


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
    cap = [(LIP, lip), (E + .15, lip), (E + .15, zc), (oc - .2, zc), (oc - .2, za + .6),
           (oc + .25, za), (oc + .5, za + .12), (oc, za + .8), (oc, h - CROWN),
           (oc + CROWN_OUT, h - CROWN), (oc + CROWN_OUT, h - .45), (oc - .1, h),
           (2.5, h), (LIP, lip + .5)]
    add('glazing.cap.counterflashing', ring(cap, hx, hy), CAP, .1)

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
    """One half-tile block (12.5 cm square at the 0.25 m export tile) of straight-grained ash.
    Columns run along the grain. Integer frequencies keep the block periodic, so the 2 x 2 tiling is
    unchanged by the export's half-tile cross-fade. Returns sRGB shade multipliers and a relief."""
    import numpy as np
    tau = 2 * math.pi
    rng = np.random.default_rng(seed)
    v, u = np.mgrid[:n, :n].astype(np.float32) / n
    # about 34 growth rings per 12.5 cm (3.7 mm), uneven widths, slow wander along the board
    ring = (34 * v + .9 * np.sin(tau * v + .7) + .35 * np.sin(tau * 2 * v + 2.1)
            + .14 * np.sin(tau * (u + .15 * np.sin(tau * v)) + 1.3) + .03 * np.sin(tau * (2 * u + v) + .4))
    frac = ring - np.floor(ring)
    late = np.exp(-((frac - .82) / .06) ** 2) + .35 * np.exp(-((frac - .60) / .20) ** 2)
    early = np.exp(-frac / .15)
    pores = np.repeat(rng.standard_normal((n, n // 16)).astype(np.float32), 16, axis=1)
    pores = (pores + np.roll(pores, 1, axis=0)) * .5
    pores = np.clip(pores - .9, 0, None) * (.35 + early)
    fibre = .018 * np.sin(tau * (2 * u + v) + .3) + .012 * np.sin(tau * (5 * v - u) + 1.9)
    shade = 1.04 - .24 * late - .06 * early - .12 * pores + fibre
    shade = shade / float(shade.mean())
    relief = np.clip(1 - .55 * late - .9 * pores, 0, 1)
    return shade.astype(np.float32), relief.astype(np.float32)


def wood_material():
    import bpy
    import numpy as np
    mat = bpy.data.materials.get(WOOD)
    if mat is not None:
        return
    mat = bpy.data.materials.new(WOOD)
    mat.use_nodes = True
    nt = mat.node_tree
    p = _principled(mat)
    shade, relief = ash_tile()
    base = np.array([int(WOOD_SRGB[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
    warm = (1 - shade)[:, :, None] * np.array([-.10, 0, .22], np.float32)
    col = np.clip(base[None, None, :] * shade[:, :, None] - warm, 0, 1)
    s = 2 * shade.shape[0]
    tex = np.ones((s, s, 4), np.float32)
    tex[:, :, :3] = np.tile(col, (2, 2, 1))           # byte sRGB image: sRGB values via .pixels
    img = bpy.data.images.new('Texture_' + WOOD, width=s, height=s, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = img
    node.extension = 'REPEAT'
    nt.links.new(node.outputs['Color'], p.inputs['Base Color'])
    tex[:, :, :3] = np.tile(relief, (2, 2))[:, :, None]
    himg = bpy.data.images.new('Relief_' + WOOD, width=s, height=s, alpha=False, is_data=True)
    himg.colorspace_settings.name = 'Non-Color'
    himg.pixels.foreach_set(tex.ravel())
    himg.pack()
    hnode = nt.nodes.new('ShaderNodeTexImage')
    hnode.image = himg
    hnode.extension = 'REPEAT'
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .22
    if 'Distance' in bump.inputs:
        bump.inputs['Distance'].default_value = .0003
    nt.links.new(hnode.outputs['Color'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    _put(p, 'Metallic', 0.0)
    _put(p, 'Roughness', WOOD_ROUGH)
    mat.diffuse_color = (*_rgb(WOOD_SRGB), 1)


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
    # transmissive pane). The outer pane has a faint grey-green body (the tint of a laminated
    # low-e pane, enough to read as a sheet in a neutral studio) under a clear specular and coat
    # layer; the inner pane is nearly black and faint, so the two do not add up to a milky film.
    for key, tint, alpha, rough in ((GLASS, (.11, .16, .15), .23, .01), (GLASS_INNER, (.012, .02, .018), .08, .01),
                                    (GLASS_EDGE, (.10, .28, .20), .65, .10)):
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
        mat.diffuse_color = (*tint, alpha)
        if hasattr(mat, 'surface_render_method'):
            mat.surface_render_method = 'BLENDED'
        mat.use_backface_culling = False
    wood_material()


# ---------------------------------------------------------------- build
def build(n, b):
    import bpy
    w, d, h = [float(v) for v in b.dims]
    p = b.params
    parts, _ = layout(w, d, h, float(p['opening_width_cm']), float(p['opening_height_cm']),
                      float(p['panel_thickness_cm']))
    scale, shift = fit_of(b.dims)
    to_m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    make_materials()
    for name, verts, faces, mat, bevel, smooth in parts:
        ob = b.create(name, [to_m(v) for v in verts], faces, mat, smooth, recalc=True)
        if mat == WOOD and name in WOOD_UV_SHIFT:
            du, dv = WOOD_UV_SHIFT[name]
            for loop_uv in ob.data.uv_layers.active.data:
                loop_uv.uv = (loop_uv.uv[0] + du, loop_uv.uv[1] + dv)
        if mat in (GLASS, GLASS_INNER):
            # The sawn edges of each pane take the green edge finish.
            mesh = ob.data
            mesh.materials.append(bpy.data.materials[GLASS_EDGE])
            for poly in mesh.polygons:
                poly.material_index = 1 if abs(poly.normal.z) < .5 else 0
        if bevel:
            mod = ob.modifiers.new('eased_arris', 'BEVEL')
            mod.width = bevel / 100 / max(scale)
            mod.segments = 1 if mat in (GLASS, GLASS_INNER) else 2
            mod.limit_method = 'ANGLE'
            mod.angle_limit = math.radians(30)
            mod.use_clamp_overlap = True
            mod.harden_normals = bool(smooth)
