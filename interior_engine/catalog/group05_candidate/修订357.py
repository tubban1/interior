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
emission (alpha x strength sets the look), because a real flame throws no shadow onto its own melt pool. Wax: satin body with a fine baked mottle, a faintly glowing
lip, a softly glowing inner wall and a glossy liquid pool.
"""
import math

SEGMENTS = 64            # around the pillar; a multiple of 4 so the outline touches +-X and +-Y exactly
BASE_EDGE_CM = .25       # rounded bottom edge
LIP_CM = .32             # rounded rim crest
HOLLOW_CM = .60          # rim crest above the liquid pool
POOL_SHARE = .62         # liquid pool radius as a share of the pillar radius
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
AUTHORED_UV = 'authored_m'   # interior_engine.export.gltf_materials.AUTHORED_UV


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


def wax_profile(g):
    """(radius, z, material slot) from the bottom pole to the pool centre. Slot of the face band that
    starts at this station: 0 body wax, 1 inner wall, 2 liquid pool, 3 rounded lip (the thin rim of a
    burning pillar lets a little flame light through, less than the inner wall)."""
    rw, rim, pool, rp = g['rw'], g['rim'], g['pool'], g['r_pool']
    eb, et = BASE_EDGE_CM, LIP_CM
    pts = [(0.0, 0.0, 0), (rw - eb, 0.0, 0)]
    for k in range(1, 7):
        a = math.radians(-90 + 15 * k)
        pts.append((rw - eb + eb * math.cos(a), eb + eb * math.sin(a), 0))
    # Two extra wall rings keep the long side quads well shaped for the export's box projection.
    for f in (1 / 3, 2 / 3):
        pts.append((rw, eb + (rim - et - eb) * f, 0))
    pts.append((rw, rim - et, 3))
    for k in range(1, 11):
        a = math.radians(15 * k)
        pts.append((rw - et + et * math.cos(a), rim - et + et * math.sin(a), 3 if k < 10 else 1))
    ra, za = pts[-1][0], pts[-1][1]
    # Inner wall: leaves the lip along its tangent and meets the pool flat (a meniscus, no crease).
    k1 = .5 * (za - pool) / .866
    p0, p1, p2, p3 = (ra, za), (ra - .5 * k1, za - .866 * k1), (rp + .5 * (ra - rp), pool), (rp, pool)
    for j in range(1, 9):
        s = j / 8
        c = ((1 - s) ** 3, 3 * s * (1 - s) ** 2, 3 * s * s * (1 - s), s ** 3)
        r = sum(ci * q[0] for ci, q in zip(c, (p0, p1, p2, p3)))
        z = sum(ci * q[1] for ci, q in zip(c, (p0, p1, p2, p3)))
        pts.append((r, z, 1 if j < 8 else 2))
    pts.append((.5 * rp, pool, 2))
    pts.append((0.0, pool, 2))
    return pts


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


def wrap_uv(profile, segments, verts, faces, tile_m=.25):
    """Cylindrical coordinates in metres for every face corner of a ``revolve`` mesh: U runs around the
    pillar, V along the profile. The circumference is rounded to whole texture tiles so the periodic
    wax mottle closes without a seam; a box projection would switch axis every 45 degrees around the
    pillar and print faint vertical seams into the mottle."""
    arc, s, prev = [], 0.0, None
    for r, z, _slot in profile:
        if prev is not None:
            s += math.hypot(r - prev[0], z - prev[1])
        arc.append(s / 100)
        prev = (r, z)
    rw = max(r for r, _z, _s in profile) / 100
    span = tile_m * max(1, round(2 * math.pi * rw / tile_m))
    where = []                                    # vertex -> (profile index, angle or None at a pole)
    for i, (r, _z, _slot) in enumerate(profile):
        if r <= 1e-9:
            where.append((i, None))
        else:
            where.extend((i, 2 * math.pi * j / segments) for j in range(segments))
    assert len(where) == len(verts)
    out = []
    for face in faces:
        angles = [where[v][1] for v in face if where[v][1] is not None]
        wraps = max(angles) - min(angles) > math.pi
        if wraps:
            angles = [a + 2 * math.pi if a < math.pi else a for a in angles]
        mean = sum(angles) / len(angles)
        corner = {}
        for v in face:
            i, a = where[v]
            if a is None:
                a = mean
            elif wraps and a < math.pi:
                a += 2 * math.pi
            corner[v] = (a / (2 * math.pi) * span, arc[i])
        out.append(corner)
    return out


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


def _mottle(mat, tint, seed=357, px=1024):
    """Fine, periodic wax mottle (+-2.6 %), darker flecks a touch warmer. Baked by the export step."""
    import bpy
    import numpy as np
    name = 'Texture_' + mat.name + '_mottle'
    img = bpy.data.images.get(name)
    if img is None:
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
        field = (field - field.mean()) / max(float(field.std()), 1e-6)
        shade = 1 + .026 * field
        srgb = np.array([_srgb(c) for c in tint], np.float32)
        tex = np.ones((px, px, 4), np.float32)
        tex[:, :, :3] = srgb[None, None, :] * shade[:, :, None]
        tex[:, :, 2] *= 1 + .6 * (shade - 1)
        img = bpy.data.images.new(name, width=px, height=px, alpha=False)
        img.pixels.foreach_set(np.clip(tex, 0, 1).ravel())
        img.pack()
    p = _principled(mat)
    node = mat.node_tree.nodes.new('ShaderNodeTexImage')
    node.image = img
    mat.node_tree.links.new(node.outputs['Color'], p.inputs['Base Color'])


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

    # Wax: the contract finish, satin, with a fine mottle; inner wall and pool derived from its colour.
    wax = b.material(key)
    p = _principled(wax)
    tint = tuple(p.inputs['Base Color'].default_value[:3])
    _set(p, 'Roughness', .38)
    glow = (tint[0], tint[1] * .66, tint[2] * .34)
    inner = _tune(b, key + '_inner_wall', tint, .36, glow, .06)
    lip = _tune(b, key + '_lip', tint, .38, glow, .03)
    liquid = (tint[0] * .95, tint[1] * .88, tint[2] * .74)
    pool = _tune(b, key + '_melt_pool', liquid, .08, (tint[0], tint[1] * .62, tint[2] * .28), .09)
    if not p.inputs['Base Color'].is_linked:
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

    profile = wax_profile(g)
    pillar = revolve(profile, SEGMENTS, g['sy'])
    ob = emit('poured_wax_pillar', pillar, [key, inner, pool, lip])
    # The export uses a layer of this name (metres, divided by the material tile) instead of its box
    # projection, so the mottle wraps the pillar without seams.
    corners = wrap_uv(profile, SEGMENTS, pillar[0], pillar[1])
    me = ob.data
    layer = me.uv_layers.get(AUTHORED_UV) or me.uv_layers.new(name=AUTHORED_UV)
    by_set = {frozenset(c): c for c in corners}
    for poly in me.polygons:
        corner = by_set[frozenset(poly.vertices)]
        for li in poly.loop_indices:
            layer.data[li].uv = corner[me.loops[li].vertex_index]
    emit('cotton_wick', tube(wick_path(g)), [char, ember])
    shell, heart = flame_profiles(g)
    emit('flame_mantle', revolve(shell, FLAME_SEG), [mantle, root])
    emit('flame_core', revolve(heart, FLAME_SEG - 8), [core])
