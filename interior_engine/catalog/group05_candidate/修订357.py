"""INT-B-357 pillar candle, lit: poured wax pillar with a melt pool, a thin charred cotton wick and a
luminous flame.

All sizes are authored in centimetres at real scale (wick, flame and edge radii do not stretch with the
outline) and turned into metres through the inverse of the contract calibration, so the default build and
an edited build both land exactly on the contract outline.

Vertical layout, all hanging off ``light_position_cm`` (L, the light centre of the flame above the base):

* the flame's bright core is widest at L, the flame base sits ``LIGHT_ABOVE_BASE_CM`` below it, and the
  flame tip is the top of the outline (z = height);
* the liquid pool lies ``WICK_GAP_CM`` below the flame base, the wax rim ``HOLLOW_CM`` above the pool.

The glTF step keeps constant Principled values only (colour, roughness, alpha, emission colour and
strength), so the flame reads by construction: a translucent warm mantle with a faint blue root around a
strongly emissive pale-yellow core. Every flame part is mostly transparent and carries its brightness in
emission (alpha x strength sets the look), because a real flame throws no shadow onto its own melt pool.

Wax: satin body with a fine baked mottle. The glTF has no subsurface scattering, so the light a burning
pillar lets through its top is built from thin bands below the lip whose tint warms and whose faint glow
grows in small steps up to the lip, then the softly glowing inner wall and a glossy, warmer liquid pool.

The two flat discs of the pillar (the standing face underneath and the liquid pool) are filled with
concentric rings whose segment count halves towards the centre, and are flat shaded with a plane UV, so
neither shows the radial wedges a smooth-shaded triangle fan with a cylindrical UV produces.
"""
import math

SEGMENTS = 64            # around the pillar; a multiple of 4 so the outline touches +-X and +-Y exactly
BASE_EDGE_CM = .25       # rounded bottom edge
LIP_CM = .32             # rounded rim crest
HOLLOW_CM = .60          # rim crest above the liquid pool
POOL_SHARE = .66         # liquid pool radius as a share of the pillar radius
WICK_GAP_CM = .30        # visible wick between the pool and the flame base
LIGHT_ABOVE_BASE_CM = 1.15
WICK_EMBED_CM = .55      # wick anchored in the wax below the pool
WICK_STRAIGHT_CM = .18   # straight wick above the pool before it bends
WICK_IN_FLAME_CM = .50   # wick length inside the flame (dark zone), at most .26 of the flame height
WICK_BEND_DEG = 38.0
WICK_R_CM, WICK_TIP_R_CM = .068, .050
FLAME_SEG = 32
FLAME_TAPER = 1.35       # shell profile sqrt(t) * (1-t)^p, widest at t = .5 / (.5 + p)
CORE_TAPER = 1.10
CORE_SPAN = .46          # share of the flame height filled by the core
CORE_WIDTH = .52         # core half width as a share of the mantle half width
ROOT_SHARE = .13         # lower share of the mantle that burns blue
GLOW_CM = 3.2            # outer wall below the lip that warms towards the flame
GLOW_BANDS = 10          # steps of that warming (each well below a visible colour step)
GLOW_TOP = .055          # glow strength of the highest band (lip .06, inner wall .11)
DISC_RINGS = ((1.0, 64), (.68, 32), (.42, 16), (.20, 8))   # (radius share, segments) of a flat disc
AUTHORED_UV = 'authored_m'   # interior_engine.export.gltf_materials.AUTHORED_UV

# Face slots of the pillar mesh.
BODY, INNER, POOL, LIP, GLOW0 = 0, 1, 2, 3, 4


def _shape(t, p):
    t = min(max(t, 0.0), 1.0)
    peak = .5 / (.5 + p)
    return math.sqrt(t) * (1 - t) ** p / (math.sqrt(peak) * (1 - peak) ** p)


def _stations(k):
    """Ring parameters 0..1, denser at both poles."""
    return [(1 - math.cos(math.pi * j / k)) / 2 for j in range(k + 1)]


def layout(w, d, h, light):
    """Every vertical station in cm. Pure arithmetic, used by the build and by offline checks.

    The light centre cannot sit above the top of the outline (the flame tip is z = h), so a request
    above it is held at the top: every light <= h keeps its exact effect, anything higher builds the
    highest flame that fits (1.15 cm, light centre at the tip) instead of an inverted one."""
    light = min(light, h)
    rw = w / 2
    tip = h
    base = light - LIGHT_ABOVE_BASE_CM
    height = tip - base
    pool = base - WICK_GAP_CM
    rim = pool + HOLLOW_CM
    half = min(max(.175 * height, .24), .40)
    peak = .5 / (.5 + CORE_TAPER)
    t_light = min(max((light - base) / height, .40), .56)
    core0 = t_light - peak * CORE_SPAN
    inside = min(WICK_IN_FLAME_CM, .26 * height)
    return dict(rw=rw, sy=d / w, tip=tip, base=base, height=height, pool=pool, rim=rim, half=half,
                core0=core0, core1=core0 + CORE_SPAN, wick_top=base + inside, r_pool=POOL_SHARE * rw)


def glow_share(i):
    """Warming share 0..1 of glow band i (0 = lowest); the lip is share 1."""
    return ((i + 1) / (GLOW_BANDS + 1)) ** 1.6


def wax_side(g):
    """(radius, z, slot) of the turned side from the outer edge of the standing face to the outer edge
    of the pool. Slot of the face band that starts at this station."""
    rw, rim, pool, rp = g['rw'], g['rim'], g['pool'], g['r_pool']
    eb, et = BASE_EDGE_CM, LIP_CM
    pts = [(rw - eb, 0.0, BODY)]
    for k in range(1, 7):
        a = math.radians(-90 + 15 * k)
        pts.append((rw - eb + eb * math.cos(a), eb + eb * math.sin(a), BODY))
    top = rim - et
    glow0 = top - min(GLOW_CM, .45 * (top - eb))
    # Two extra wall rings keep the long side quads well shaped for the export's box projection.
    for f in (1 / 3, 2 / 3):
        pts.append((rw, eb + (glow0 - eb) * f, BODY))
    for i in range(GLOW_BANDS):
        pts.append((rw, glow0 + (top - glow0) * i / GLOW_BANDS, GLOW0 + i))
    pts.append((rw, top, LIP))
    for k in range(1, 11):
        a = math.radians(15 * k)
        pts.append((rw - et + et * math.cos(a), top + et * math.sin(a), LIP if k < 10 else INNER))
    ra, za = pts[-1][0], pts[-1][1]
    # Inner wall: leaves the lip along its tangent and meets the pool flat (a meniscus, no crease).
    k1 = .5 * (za - pool) / .866
    p0, p1, p2, p3 = (ra, za), (ra - .5 * k1, za - .866 * k1), (rp + .5 * (ra - rp), pool), (rp, pool)
    for j in range(1, 9):
        s = j / 8
        c = ((1 - s) ** 3, 3 * s * (1 - s) ** 2, 3 * s * s * (1 - s), s ** 3)
        r = sum(ci * q[0] for ci, q in zip(c, (p0, p1, p2, p3)))
        z = sum(ci * q[1] for ci, q in zip(c, (p0, p1, p2, p3)))
        pts.append((r, z, INNER))
    return pts


class _Mesh:
    """Vertices (cm), faces, face slots, per-face corner UVs (metres) and per-face flat flags."""

    def __init__(self):
        self.verts, self.faces, self.slots, self.uvs, self.flat = [], [], [], [], []

    def ring(self, r, z, n, sy):
        out = []
        for j in range(n):
            a = 2 * math.pi * j / n
            out.append(len(self.verts))
            self.verts.append((r * math.cos(a), sy * r * math.sin(a), z))
        return out

    def face(self, idx, slot, uv, flat):
        self.faces.append(list(idx))
        self.slots.append(slot)
        self.uvs.append(dict(zip(idx, uv)))
        self.flat.append(flat)


def _disc(m, outer, r0, z, slot, sy, down=False):
    """Fill a flat disc inside the existing ring ``outer`` (radius r0, len 64) with concentric rings that
    halve their segment count inwards and a small 8-triangle centre. Plane UV in metres, flat faces,
    wound to face +Z (the pool) or -Z (``down``, the standing face)."""
    def puv(v):
        x, y, _z = m.verts[v]
        return (x / 100, y / 100)

    def add(idx):
        idx = tuple(reversed(idx)) if down else tuple(idx)
        m.face(idx, slot, [puv(v) for v in idx], True)
    prev = outer
    for share, n in DISC_RINGS[1:]:
        cur = m.ring(share * r0, z, n, sy)
        assert len(prev) == 2 * n
        for j in range(n):
            a0, a1, a2 = prev[2 * j], prev[2 * j + 1], prev[(2 * j + 2) % len(prev)]
            b0, b1 = cur[j], cur[(j + 1) % n]
            add((a0, a1, b0))
            add((a1, a2, b1, b0))
        prev = cur
    centre = len(m.verts)
    m.verts.append((0.0, 0.0, z))
    for j in range(len(prev)):
        a, b = prev[j], prev[(j + 1) % len(prev)]
        add((a, b, centre))


def pillar(g, segments=SEGMENTS):
    """Closed wax pillar: ring-filled standing face, turned smooth side, ring-filled pool."""
    assert segments == DISC_RINGS[0][1]
    side = wax_side(g)
    sy = g['sy']
    m = _Mesh()
    rings = [m.ring(r, z, segments, sy) for r, z, _slot in side]
    # Cylindrical UV in metres on the turned side: U around (circumference rounded to whole texture
    # tiles so the periodic mottle closes without a seam), V along the profile.
    tile_m = .25
    span = tile_m * max(1, round(2 * math.pi * g['rw'] / 100 / tile_m))
    arc, s = [g['rw'] / 100], g['rw'] / 100
    for (r0, z0, _), (r1, z1, _) in zip(side, side[1:]):
        s += math.hypot(r1 - r0, z1 - z0) / 100
        arc.append(s)
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for j in range(segments):
            k = (j + 1) % segments
            u0, u1 = j / segments * span, (j + 1) / segments * span
            m.face((a[j], a[k], b[k], b[j]), side[i][2],
                   [(u0, arc[i]), (u1, arc[i]), (u1, arc[i + 1]), (u0, arc[i + 1])], False)
    _disc(m, rings[0], side[0][0], 0.0, BODY, sy, down=True)
    _disc(m, rings[-1], side[-1][0], side[-1][1], POOL, sy)
    return m


def flame_profiles(g):
    """Mantle and core as (radius, z, slot) lists from bottom pole to tip pole (slot 1 = blue root)."""
    base, height, half = g['base'], g['height'], g['half']
    mantle = [(half * _shape(t, FLAME_TAPER), base + t * height, 1 if t < ROOT_SHARE else 0)
              for t in _stations(26)]
    core = [(CORE_WIDTH * half * _shape(u, CORE_TAPER), base + (g['core0'] + u * CORE_SPAN) * height, 0)
            for u in _stations(20)]
    return mantle, core


def wick_path(g):
    """Centre line samples (x, z, tangent angle from vertical, radius) of the wick, bending towards +X."""
    z0 = g['pool'] - WICK_EMBED_CM
    z1 = g['pool'] + WICK_STRAIGHT_CM
    bend = math.radians(WICK_BEND_DEG)
    # Arc length chosen so that the bent end rises to the wick top inside the flame.
    rise = g['wick_top'] - z1
    radius = rise / math.sin(bend)
    out = []
    for j in range(4):
        z = z0 + (z1 - z0) * j / 3
        out.append((0.0, z, 0.0))
    for j in range(1, 11):
        a = bend * j / 10
        out.append((radius * (1 - math.cos(a)), z1 + radius * math.sin(a), a))
    total = len(out) - 1
    return [(x, z, a, WICK_R_CM + (WICK_TIP_R_CM - WICK_R_CM) * max(0, (k - 3) / (total - 3)))
            for k, (x, z, a) in enumerate(out)]


def revolve(profile, segments, sy=1.0):
    """Closed surface of revolution about Z: poles at both ends. Returns cm vertices, faces, face slots."""
    verts, rings = [], []
    for r, z, _slot in profile:
        if r <= 1e-9:
            rings.append([len(verts)])
            verts.append((0.0, 0.0, z))
            continue
        ring = []
        for j in range(segments):
            a = 2 * math.pi * j / segments
            ring.append(len(verts))
            verts.append((r * math.cos(a), sy * r * math.sin(a), z))
        rings.append(ring)
    faces, slots = [], []
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for j in range(segments):
            k = (j + 1) % segments
            face = list(dict.fromkeys([a[j % len(a)], a[k % len(a)], b[k % len(b)], b[j % len(b)]]))
            faces.append(face)
            slots.append(profile[i][2])
    return verts, faces, slots


def tube(path, around=12):
    """Closed tapered tube along an XZ path: flat anchored end, rounded tip. Slot 1 = glowing tip."""
    verts, faces, slots = [], [], []
    rings = []
    for x, z, a, r in path:
        nx, nz = math.cos(a), -math.sin(a)          # in-plane normal of the centre line
        ring = []
        for j in range(around):
            t = 2 * math.pi * j / around
            ring.append(len(verts))
            verts.append((x + r * math.cos(t) * nx, r * math.sin(t), z + r * math.cos(t) * nz))
        rings.append(ring)
    x, z, a, r = path[-1]
    tx, tz = math.sin(a), math.cos(a)
    for f in (.55, .88):                            # rounded, charred-and-glowing end
        rr = r * math.sqrt(1 - f * f)
        cx, cz = x + tx * r * f, z + tz * r * f
        nx, nz = math.cos(a), -math.sin(a)
        ring = []
        for j in range(around):
            t = 2 * math.pi * j / around
            ring.append(len(verts))
            verts.append((cx + rr * math.cos(t) * nx, rr * math.sin(t), cz + rr * math.cos(t) * nz))
        rings.append(ring)
    pole = len(verts)
    verts.append((x + tx * r, 0.0, z + tz * r))
    faces.append(list(reversed(rings[0])))
    slots.append(0)
    glow_from = len(rings) - 4                      # last tube band and the rounded cap
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for j in range(around):
            k = (j + 1) % around
            faces.append([a[j], a[k], b[k], b[j]])
            slots.append(1 if i >= glow_from else 0)
    last = rings[-1]
    for j in range(around):
        faces.append([last[j], last[(j + 1) % around], pole])
        slots.append(1)
    return verts, faces, slots


def _principled(mat):
    return next(node for node in mat.node_tree.nodes if node.type == 'BSDF_PRINCIPLED')


def _set(p, name, value):
    if name in p.inputs:
        p.inputs[name].default_value = value


def _srgb(c):
    c = max(0.0, min(1.0, c))
    return c * 12.92 if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055


def _tune(b, key, base, roughness, emit=None, strength=0.0, alpha=1.0, specular=None):
    mat = b.material(key)
    p = _principled(mat)
    _set(p, 'Base Color', (*base, 1))
    _set(p, 'Metallic', 0.0)
    _set(p, 'Roughness', roughness)
    _set(p, 'Transmission Weight', 0.0)
    _set(p, 'Alpha', alpha)
    if specular is not None:
        _set(p, 'Specular IOR Level', specular)
    _set(p, 'Emission Color', (*(emit or (0, 0, 0)), 1))
    _set(p, 'Emission Strength', strength if emit else 0.0)
    mat.diffuse_color = (*(emit or base), alpha)
    if alpha < 1 and hasattr(mat, 'surface_render_method'):
        mat.surface_render_method = 'BLENDED'
    return key


_FIELD = {}


def _mottle_field(seed, px):
    """Periodic +-1 sigma wax mottle field, computed once per build and shared by every wax band."""
    import numpy as np
    if (seed, px) not in _FIELD:
        rng = np.random.default_rng(seed)
        v, u = np.mgrid[:px, :px].astype(np.float32) / px
        field = np.zeros((px, px), np.float32)
        for _ in range(56):
            rho = math.exp(rng.uniform(math.log(3), math.log(110)))
            ang = rng.uniform(0, math.pi)
            kx, ky = round(rho * math.cos(ang)), round(rho * math.sin(ang))
            if kx == 0 and ky == 0:
                continue
            field += np.float32(math.hypot(kx, ky) ** -.75) * np.cos(2 * math.pi * (kx * u + ky * v) + rng.uniform(0, 2 * math.pi)).astype(np.float32)
        _FIELD[(seed, px)] = (field - field.mean()) / max(float(field.std()), 1e-6)
    return _FIELD[(seed, px)]


def _mottle(mat, tint, seed=357, px=1024):
    """Fine, periodic wax mottle (+-2.6 %), darker flecks a touch warmer. Baked by the export step."""
    import bpy
    import numpy as np
    p = _principled(mat)
    if p.inputs['Base Color'].is_linked:
        return
    name = 'Texture_' + mat.name + '_mottle'
    img = bpy.data.images.get(name)
    if img is None:
        shade = 1 + .026 * _mottle_field(seed, px)
        srgb = np.array([_srgb(c) for c in tint], np.float32)
        tex = np.ones((px, px, 4), np.float32)
        tex[:, :, :3] = srgb[None, None, :] * shade[:, :, None]
        tex[:, :, 2] *= 1 + .6 * (shade - 1)
        img = bpy.data.images.new(name, width=px, height=px, alpha=False)
        img.pixels.foreach_set(np.clip(tex, 0, 1).ravel())
        img.pack()
    node = mat.node_tree.nodes.new('ShaderNodeTexImage')
    node.image = img
    mat.node_tree.links.new(node.outputs['Color'], p.inputs['Base Color'])


def _warm(tint, share):
    """Wax tint warmed towards the flame: a little less blue and green as the share grows."""
    return (tint[0], tint[1] * (1 - .032 * share), tint[2] * (1 - .10 * share))


def build(n, b):
    w, d, h = b.dims
    light = b.params['light_position_cm']
    try:
        from .runtime import definition
        ref = definition(n)['calibration']
        fit, shift = ref['fit_scale'], ref['fit_offset_relative']
    except Exception:
        fit, shift = (1.0, 1.0, 1.0), (0.0, 0.0, 0.0)
    dims = (w, d, h)

    def to_m(p):
        return tuple((p[j] / 100 - shift[j] * dims[j] / 100) / fit[j] for j in range(3))

    g = layout(w, d, h, light)
    key = b.params.get('primary_material_ref') or b.layout['material']['proposed_default']

    # Wax: the contract finish, satin, with a fine mottle; glow bands, lip, inner wall and pool derived
    # from its colour.
    wax = b.material(key)
    p = _principled(wax)
    tint = tuple(p.inputs['Base Color'].default_value[:3])
    _set(p, 'Roughness', .38)
    glow = (tint[0], tint[1] * .66, tint[2] * .34)
    bands = []
    for i in range(GLOW_BANDS):
        share = glow_share(i)
        band_tint = _warm(tint, share)
        bands.append(_tune(b, f'{key}_glow_{i + 1}', band_tint, .38, glow, GLOW_TOP * share))
        _mottle(b.material(bands[-1]), band_tint)
    top = _warm(tint, 1.0)
    inner = _tune(b, key + '_inner_wall', top, .34, glow, .11)
    lip = _tune(b, key + '_lip', top, .36, glow, .06)
    liquid = (tint[0] * .94, tint[1] * .86, tint[2] * .70)
    pool = _tune(b, key + '_melt_pool', liquid, .05, (tint[0], tint[1] * .62, tint[2] * .28), .11)
    _mottle(wax, tint)

    mantle = _tune(b, 'candle_flame_mantle', (.90, .45, .12), 1.0, (1.0, .46, .10), 13.2, .12, 0.0)
    root = _tune(b, 'candle_flame_root', (.08, .12, .40), 1.0, (.12, .24, 1.0), 3.6, .10, 0.0)
    core = _tune(b, 'candle_flame_core', (1.0, .86, .60), 1.0, (1.0, .80, .45), 30.0, .30, 0.0)
    char = _tune(b, 'candle_wick_char', (.020, .016, .013), .92, specular=.15)
    ember = _tune(b, 'candle_wick_ember', (.06, .02, .01), .90, (1.0, .30, .04), 3.0, 1.0, .15)

    def emit(name, mesh, mats):
        verts, faces, slots = mesh
        ob = b.create(name, [to_m(v) for v in verts], faces, mats[0], True, recalc=True)
        me = ob.data
        for extra in mats[1:]:
            me.materials.append(b.material(extra))
        for poly, slot in zip(me.polygons, slots):
            poly.material_index = slot
        return ob

    m = pillar(g)
    ob = emit('poured_wax_pillar', (m.verts, m.faces, m.slots), [key, inner, pool, lip, *bands])
    me = ob.data
    # Faces keyed by their vertex set (normal recalculation may reverse a face's corner order).
    by_set = {frozenset(f): k for k, f in enumerate(m.faces)}
    assert len(by_set) == len(m.faces) == len(me.polygons)
    # The export uses a layer of this name (metres, divided by the material tile) instead of its box
    # projection: cylindrical on the turned side so the mottle wraps without seams, a plane on the
    # standing face and the pool.
    layer = me.uv_layers.get(AUTHORED_UV) or me.uv_layers.new(name=AUTHORED_UV)
    for poly in me.polygons:
        k = by_set[frozenset(poly.vertices)]
        poly.material_index = m.slots[k]
        # Flat discs carry the face normal on every corner: no interpolated wedges.
        poly.use_smooth = not m.flat[k]
        corner = m.uvs[k]
        for li in poly.loop_indices:
            layer.data[li].uv = corner[me.loops[li].vertex_index]
    me.update()
    emit('cotton_wick', tube(wick_path(g)), [char, ember])
    shell, heart = flame_profiles(g)
    emit('flame_mantle', revolve(shell, FLAME_SEG), [mantle, root])
    emit('flame_core', revolve(heart, FLAME_SEG - 8), [core])
