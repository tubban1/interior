"""Tableware: place_setting, glass, teapot_set. Real-world sizes (dinner plate 26-28 cm, soup bowl
~15 cm, table knife ~23 cm, fork / spoon ~20 cm, tumbler 7.5 x 9.5 cm, wine glass ~20 cm).

- Dishes are turned sections with a real body: plates have a flat well, a rising rim, a rounded lip
  and a foot ring underneath; bowls / cups use _decor.vessel_profile (true wall + recessed foot).
- Cutlery is swept along its length with an elliptical cross-section (thin blades, thicker handles,
  rounded edges); the spoon bowl is a cupped blade; fork tines are separate tapered prongs.
- Glass has a 2-5 mm wall (parameter), a heavy base and optional water with a flat waterline.
- The napkin is a soft two-layer folded cloth (throw._sheet).

place_setting is ONE item centred on the dinner plate (x=y=0, diner on the -Y side), resting on z=0.
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.lamp import lathe, _spline
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import mesh_object, add_leaf, add_sweep, vessel_profile, decor_meta, bisque_foot, GLAZED
from interior_engine.catalog.items.throw import _sheet, _line, _arc

CERAMICS = ["ceramic", "ceramic_sage", "ceramic_charcoal", "terracotta"]
METALS = ["stainless", "brass", "metal_dark"]
NAPKINS = ["linen_oat", "cotton_white", "fabric_clay", "sofa_fabric", "fabric_ochre"]


# ------------------------------------------------------------------ material variants
def material_variant(base, key, color=None, ramp=None, rough=None, transmission=None, noise_scale=None,
                     noise_detail=None, bump_strength=None, bump_distance=None, preview_alpha=None):
    """Named variant "Interior/<key>" of an existing pbr material (same procedural graph, so it
    keeps its texture / bake path in gltf_materials): optional constant colour, first colour-ramp
    pair, roughness, transmission, first noise scale / detail and bump. Cached by name, so every
    item that asks for the same key shares one material. 2026-11-17 repair round 3 (opt-in, used
    only by the forms that call it; pbr.create() and the published forms are unchanged)."""
    import bpy
    from interior_engine.materials.pbr import create, rgba
    name = "Interior/" + key
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = create(base).copy()
    m.name = name
    nodes = list(m.node_tree.nodes)
    p = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    if color is not None:
        p.inputs["Base Color"].default_value = rgba(color)
        m.diffuse_color = rgba(color)[:3] + (m.diffuse_color[3],)
    if rough is not None:
        p.inputs["Roughness"].default_value = rough
        m.roughness = rough
    if transmission is not None:
        p.inputs["Transmission Weight"].default_value = transmission
    if ramp is not None:
        cr = next((n for n in nodes if n.type == "VALTORGB"), None)
        if cr is not None:
            cr.color_ramp.elements[0].color = rgba(ramp[0])
            cr.color_ramp.elements[-1].color = rgba(ramp[1])
            m.diffuse_color = tuple((a + b) / 2 for a, b in zip(rgba(ramp[0])[:3], rgba(ramp[1])[:3])) + (m.diffuse_color[3],)
    tex = next((n for n in nodes if n.type == "TEX_NOISE"), None)
    if tex is not None and noise_scale is not None:
        tex.inputs["Scale"].default_value = noise_scale
    if tex is not None and noise_detail is not None:
        tex.inputs["Detail"].default_value = noise_detail
    bump = next((n for n in nodes if n.type == "BUMP"), None)
    if bump is not None and bump_strength is not None:
        bump.inputs["Strength"].default_value = bump_strength
    if bump is not None and bump_distance is not None:
        bump.inputs["Distance"].default_value = bump_distance
    if preview_alpha is not None:
        m.diffuse_color = tuple(m.diffuse_color[:3]) + (preview_alpha,)
    return m


def tinted_glass(key, color, rough=.05, transmission=.9, wall_cm=.5):
    """Thick, faintly tinted glass (round 3: plain white clear glass rendered as a dark tube in
    EEVEE and nearly vanished in three.js; the gate also counted it as white-untextured). The tint
    gives the transmission a colour the viewer can see, a little roughness softens the refraction
    noise, and the refraction depth matches the real wall."""
    m = material_variant("glass", key, color=color, rough=rough, transmission=transmission, preview_alpha=.32)
    m.refraction_depth = wall_cm / 100
    return m


def tinted_water(key="water_tinted", color="#D3E5E1", rough=.02):
    """Still water with a faint aqua body colour (derived from the refractive water_clear)."""
    return material_variant("water_clear", key, color=color, rough=rough, transmission=.95, preview_alpha=.35)


def clear_glass(key, color="#9CBFB7", alpha=.3, rough=.04):
    """Alpha-blended clear glass (2026-11-17 repair r5). The r3 tinted TRANSMISSION glass still
    rendered as an opaque grey-green solid in the QA rig: on the re-imported GLB EEVEE refracts a
    transmissive mesh as one solid lens of the object's size, so nothing inside the vessel
    (water, stems, a tealight) is ever seen and the body just shows the tinted world colour.
    Here the glass has no transmission; it is a thin, faintly aqua, glossy film exported as glTF
    alphaMode BLEND (constant Alpha < 1) and single-sided, so every renderer simply blends the
    near outer wall and the far inner wall over whatever is really behind / inside it: contents
    stay visible, the wall and the heavy base read as glass, in EEVEE and in three.js alike.
    Opt-in: only the Forms that call it change; pbr 'glass' and tinted_glass() are untouched."""
    import bpy
    name = "Interior/" + key
    done = bpy.data.materials.get(name) is not None
    m = material_variant("glass", key, color=color, rough=rough, transmission=0.0, preview_alpha=alpha)
    if done:
        return m
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Alpha"].default_value = alpha
    p.inputs["Specular IOR Level"].default_value = .5
    m.surface_render_method = "BLENDED"
    m.use_raytrace_refraction = False
    m.use_backface_culling = True          # glTF doubleSided = false: two layers, not four
    return m


def clear_water(key="water_blend", color="#86BDD0", alpha=.42, rough=.03):
    """Still water as an alpha-blended pale blue body (r5, same reasoning as clear_glass): it
    tints what is seen through it, so the fill level reads as a clear waterline."""
    return clear_glass(key, color, alpha, rough)


def use_material(ob, mat):
    """Replace every material slot of ob with mat (a bpy material)."""
    for i in range(len(ob.data.materials)):
        ob.data.materials[i] = mat
    return ob


# ------------------------------------------------------------------ helpers
def _offset(ob, dx, dy, dz):
    ob.location = (dx / 100, dy / 100, dz / 100)
    return ob


def dish_profile(R, well_frac, H, t, foot_frac=.5, foot_h=.35, n=18):
    """Plate / saucer section (cm). Top surface: flat well, rising rim (sine ease) to height H at R;
    underside follows the top offset by t; foot ring at foot_frac*R. Counter-clockwise for lathe."""
    rw, rf = R * well_frac, R * foot_frac
    base = foot_h + t

    def ztop(r):
        if r <= rw:
            return base
        s = (r - rw) / (R - rw)
        return base + (H - t / 2 - base) * math.sin(s * math.pi / 2) ** 1.3

    prof = [(0, foot_h + .05), (rf - .45, foot_h), (rf - .15, .02), (rf + .15, 0), (rf + .45, foot_h * .9)]
    for k in range(1, n + 1):
        r = rf + .45 + (R - rf - .45) * k / n
        prof.append((r, ztop(r) - t))
    zc = ztop(R) - t / 2
    for k in range(1, 8):
        a = -math.pi / 2 + math.pi * k / 8
        prof.append((R + t / 2 * math.cos(a), zc + t / 2 * math.sin(a)))
    for k in range(n, -1, -1):
        r = rw + (R - rw) * k / n
        prof.append((r, ztop(r)))
    prof += [(rw * .5, base), (0, base)]
    return prof, H


def _ellip_strip(V, F, FM, mat, st, ring=12):
    """Swept solid along stations st = [(x, y, z, half_width, half_thickness)], cross-section an
    ellipse in the X / Z plane. Ends closed with fans."""
    rings = []
    for x, y, z, hw, ht in st:
        r = []
        for k in range(ring):
            a = 2 * math.pi * k / ring
            r.append(len(V)); V.append((x + hw * math.cos(a), y, z + ht * math.sin(a)))
        rings.append(r)
    for a, b in zip(rings, rings[1:]):
        for k in range(ring):
            F.append((a[k], b[k], b[(k + 1) % ring], a[(k + 1) % ring])); FM.append(mat)
    for r, s, flip in ((rings[0], st[0], False), (rings[-1], st[-1], True)):
        c = len(V); V.append(s[:3])
        for k in range(ring):
            f = (r[(k + 1) % ring], r[k], c)
            F.append(tuple(reversed(f)) if flip else f); FM.append(mat)


def _lerp(a, b, t):
    return a + (b - a) * t


def _stations(L, spec, n=40):
    """spec(u) -> (x, z_lift, half_width, half_thickness) for u in [0,1]; rests on z=0."""
    out = []
    for i in range(n + 1):
        u = i / n
        x, lift, hw, ht = spec(u)
        out.append((x, u * L, ht + lift, hw, ht))
    return out


def knife(V, F, FM, L=23.0):
    def spec(u):
        if u < .45:                                   # handle, slightly swelling
            hw = .55 + .12 * math.sin(math.pi * u / .45)
            return (0, 0, hw, .32)
        if u < .5:                                    # bolster
            return (0, 0, _lerp(.6, .45, (u - .45) / .05), _lerp(.32, .14, (u - .45) / .05))
        s = (u - .5) / .5                             # blade: straight spine at +x, edge curves to the tip
        hw = _lerp(1.05, .06, s ** 2.2)
        return (1.05 - hw - .45 * (1 - s) * 0, .25 * s * s, hw, _lerp(.12, .05, s))
    _ellip_strip(V, F, FM, 0, _stations(L, spec, 48))


def fork(V, F, FM, L=20.0, ring=12):
    """ring: cross-section segments (12 = original; place_setting r23 passes 24, tines 16)."""
    head0, tine0 = .68, .8

    def spec(u):
        if u < .6:
            hw = .48 + .3 * (1 - u / .6) ** 2           # wider at the handle end
            return (0, 0, hw, .22)
        if u < head0:
            return (0, .5 * (u - .6) / .08, _lerp(.42, .55, (u - .6) / .08), .16)
        s = (u - head0) / (tine0 - head0 + .005)
        return (0, .5 + .4 * s, _lerp(.55, 1.25, min(1, s) ** .7), .13)
    _ellip_strip(V, F, FM, 0, _stations(L * (tine0 + .01), lambda u: spec(u * (tine0 + .01)), 40), ring)
    tn = 8 if ring == 12 else 16                      # tine stations / ring (original: 8)
    for k in (-1.5, -.5, .5, 1.5):                    # four tapered tines, curving up
        st = []
        for i in range(tn + 1):
            s = i / tn
            y = L * (tine0 - .005 + (1 - tine0 + .005) * s)
            st.append((k * .62, y, .13 + .9 + .55 * s * s, _lerp(.17, .08, s), _lerp(.12, .07, s)))
        _ellip_strip(V, F, FM, 0, st, tn)


def spoon(V, F, FM, L=20.0):
    def spec(u):
        if u < .62:
            hw = .48 + .3 * (1 - u / .62) ** 2
            return (0, 0, hw, .22)
        return (0, .6 * (u - .62) / .08, _lerp(.42, .3, (u - .62) / .08), .15)
    _ellip_strip(V, F, FM, 0, _stations(L * .7, lambda u: spec(u * .7), 36))
    add_leaf(V, F, FM, 0, (0, L * .66, .62), math.pi / 2, math.radians(4), L * .36, 4.2, "ovate", .0, .55, 12, 4)


def napkin(o, part, W, D, mat, x, y, z=0.0, layers=2, th=.18):
    gap = th * 1.6
    half = D / 2 - gap / 2
    P = _line((-half, th / 2), (half, th / 2), 1.0)
    for k in range(1, layers):
        z0 = th / 2 + (k - 1) * gap
        fwd = k % 2 == 1
        cy = half if fwd else -half
        P += _arc(cy, z0 + gap / 2, gap / 2, -math.pi / 2 if fwd else 3 * math.pi / 2, math.pi / 2, 7)[1:]
        P += _line((cy, z0 + gap), (-cy * .88, z0 + gap), 1.0)[1:]

    def deform(xx, yy, zz, i, nrm):
        # 2026-11-18 r11 (gate: 1 face with opposed normals on the fold): the cloth ripple used to
        # switch on as a step at zz > th, so at the fold the inner skin dropped 1.2 mm below its
        # neighbours and the end-cap quad folded over. The ripple now ramps in linearly with
        # height over one layer spacing (slope 0.42 < 1, so no station can overtake another).
        xn = 2 * xx / W
        wz = min(1.0, max(0.0, (zz - th / 2) / gap))
        return (xx, yy + .15 * math.sin(2.7 * xn + 1.1), zz + .12 * math.sin(3.3 * xn + yy * .2) * wz)
    Vn, Fn = _sheet(P, W, 30, lambda xx, i: th, deform)
    return _offset(mesh_object(o, part, Vn, Fn, [mat]), x, y, z)


def tumbler_profile(R, H, wall, floor_t, taper=.9):
    outer = [(R * taper * .97, 0), (R * taper, .4), (R * (taper + (1 - taper) * .5), H * .5), (R, H)]
    return vessel_profile(outer, wall, floor_t, .15, .5)


def wine_profile(R, H, wall):
    """Stemmed wine glass: foot disc, stem, bowl with an inner cavity (cm)."""
    foot_r, stem_r, bowl_z = R * .85, .32, H * .42
    bowl = _spline([(stem_r * 2.2, bowl_z), (R * .82, bowl_z + H * .1), (R, bowl_z + H * .27), (R * .84, H)], 22)
    prof = [(0, .05), (foot_r - .4, .02), (foot_r, .12), (foot_r - .3, .3), (stem_r * 3, .55), (stem_r * 1.4, 1.1),
            (stem_r, 2.0), (stem_r, bowl_z - 1.6), (stem_r * 1.5, bowl_z - .5)] + bowl
    r_lip, z_lip = bowl[-1]
    for k in range(1, 6):
        a = math.pi * k / 6
        prof.append((r_lip - wall / 2 + wall / 2 * math.cos(a), z_lip + wall / 2 * math.sin(a)))
    inner = [(max(.15, r - wall), z) for r, z in reversed(bowl[:-1]) if z > bowl_z + .9]
    prof += [(r_lip - wall, z_lip)] + inner + [(0, bowl_z + .8)]
    return prof, bowl, bowl_z + .8


GLASS_SIZES = {"tumbler": (3.75, 9.5), "highball": (3.4, 14.5), "wine": (4.3, 20.0)}


def _lathe_cut(o, part, prof, seg, cut):
    """lathe() twin for the hero tumbler: same vertex / face order (so _film_segments applies),
    but every ring point may be drawn in by cut(k, r, z, angle) cm (cut flutes). r == 0 -> pole."""
    V, rings = [], []
    for k, (r, z) in enumerate(prof):
        if r < 1e-4:
            rings.append([len(V)]); V.append((0.0, 0.0, z))
        else:
            ring = []
            for i in range(seg):
                a = 2 * math.pi * i / seg
                rr = r - cut(k, r, z, a)
                ring.append(len(V)); V.append((rr * math.cos(a), rr * math.sin(a), z))
            rings.append(ring)
    F = []
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            F += [(a[0], b[(k + 1) % seg], b[k]) for k in range(seg)]
        elif len(b) == 1:
            F += [(a[k], a[(k + 1) % seg], b[0]) for k in range(seg)]
        else:
            F += [(a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]) for k in range(seg)]
    return mesh_object(o, part, V, F, ["glass"], smooth=True)


def _hero_tumbler(o, part, R, H, wall, fill, x, y, z):
    """tableware/glass only (round 3 QA: glass vanished in three.js, base showed a faceted kink,
    water had no cue). Heavy solid base, a smoothly rounded heel (arc) instead of a 0.4 cm
    corner, lip ending exactly at H, tinted glass films and tinted water with a meniscus that
    follows the real inner wall at 0.3 mm clearance.
    2026-11-17 repair r9 (review: a ghost-faint plain cylinder with no highlights, no edge
    definition and an imperceptible base). It is now a cut-glass tumbler:
    - tapered body (base 82 % of the rim) on a heavier solid base (>= 1.4 cm);
    - sixteen cut flutes round the lower half of the outside (up to 1 mm deep, fading out
      upward): their ridges catch highlights and draw the form even where the film is clear;
    - denser films, on the pattern of the approved vase/bud glass (30 % wall): wall 32 %, rim
      62 %, solid base and inner floor 55 %, water body 36 % with a 60 % waterline."""
    taper = .82
    floor_t = max(1.4, .15 * H)
    rb, rh = R * taper, .45
    outer = [(rb - rh + rh * math.sin(math.pi / 2 * k / 6), rh - rh * math.cos(math.pi / 2 * k / 6)) for k in range(7)]
    top_z = H - wall / 2
    # the straight wall gets a ring exactly at the top of the solid base (same line, no shape
    # change), so the base band below it can carry its own, denser glass film.
    zs = [rh + (top_z - rh) * k / 18 for k in range(1, 19)]
    if min(abs(zz - floor_t) for zz in zs) > .12:               # never a sliver ring next to a station
        zs = sorted(zs + [floor_t])
    for zz in zs:
        t = (zz - rh) / (top_z - rh)
        outer.append((rb + (R - rb) * t, zz))
    prof = vessel_profile(outer, wall, floor_t, .1, .45)
    seg = 96
    # 2026-11-18 repair r12 (review: water body milky / nearly opaque, speckled noise in the
    # base): back to the pattern of the approved, published vase/bud glass. No cut flutes and no
    # stacked denser films (rim / base / water-surface layers sorted over each other into a
    # speckled, milky mass); the whole tumbler is ONE alpha-blended clear glass (the vase's
    # values) and the water is ONE pale-blue clear body (clear_water, the vase's water). The
    # smooth taper, rounded heel, heavy solid base and meniscus geometry are kept.
    ob = _offset(_lathe_cut(o, part, prof, seg, lambda k, r, zz, a: 0.0), x, y, z)
    use_material(ob, clear_glass("glass_tumbler_plain"))
    if fill > 0:
        n_lip = 4 + len(outer) + 5
        chain = list(reversed(prof[n_lip:]))                   # inner wall, z ascending
        last_r = chain[2][0]
        rin = lambda zz: _ring_r(chain[2:], zz)
        top = floor_t + (H - floor_t) * fill
        g = .03
        wp = [(0, floor_t + g), (last_r - .3 - g, floor_t + g), (last_r - g, floor_t + .3 + g)]
        wp += [(r - g, zz) for r, zz in chain[3:] if floor_t + .45 < zz < top - .15]
        # meniscus: the surface climbs ~1 mm up the wall, flat in the middle
        wp += [(rin(top + .1) - g, top + .1), (rin(top) - .16, top + .03), (rin(top) - .45, top + .006), (0, top)]
        w = _offset(lathe(o, part + "_water", wp, "water_clear", seg), x, y, z)
        use_material(w, clear_water())
    return H


def _film_segments(ob, prof, seg, mat, pred):
    """Give the lathe faces of the profile segments k (prof[k] -> prof[k+1]) with pred(k, a, b)
    true their own material slot. lathe() emits `seg` faces per profile segment, in order
    (no pole-pole segments in these profiles)."""
    polys = ob.data.polygons
    pairs = list(zip(prof, prof[1:]))
    if len(polys) != seg * len(pairs):
        return ob
    slot = len(ob.data.materials)
    ob.data.materials.append(mat)
    for k, (a, b) in enumerate(pairs):
        if pred(k, a, b):
            for f in range(k * seg, (k + 1) * seg):
                polys[f].material_index = slot
    return ob


def build_glass(o, part, style, scale, wall_mm, fill, x=0.0, y=0.0, z=0.0, hero=False):
    """hero=True: opt-in round-3 rebuild used only by tableware/glass (place_setting unchanged)."""
    R, H = GLASS_SIZES[style]
    R, H = R * scale, H * scale
    wall = wall_mm / 10
    if hero and style != "wine":
        return _hero_tumbler(o, part, R, H, wall, fill, x, y, z)
    if style == "wine":
        prof, bowl, inner_floor = wine_profile(R, H, wall)
        gob = _offset(lathe(o, part, prof, "glass", 64), x, y, z)
        if hero:
            use_material(gob, clear_glass("glass_tumbler_clear"))
        if fill > 0:
            top = inner_floor + (H - inner_floor) * fill
            wp = [(0, inner_floor + .02)] + [(max(.1, r - wall - .03), zz) for r, zz in bowl if inner_floor < zz < top] + \
                 [(max(.1, _ring_r(bowl, top) - wall - .03), top), (0, top)]
            wob = _offset(lathe(o, part + "_water", wp, "water_clear", 64), x, y, z)
            if hero:
                use_material(wob, clear_water())
        return H
    floor_t = max(.6, .09 * H)
    outer_taper = .88
    prof = tumbler_profile(R, H, wall, floor_t, outer_taper)
    _offset(lathe(o, part, prof, "glass", 64), x, y, z)
    if fill > 0:
        top = floor_t + (H - floor_t) * fill
        rb, rt = R * outer_taper - wall - .03, R * (outer_taper + (1 - outer_taper) * top / H) - wall - .03
        wp = [(0, floor_t + .02), (rb - .2, floor_t + .02), (rb, floor_t + .25), (rt, top), (0, top)]
        _offset(lathe(o, part + "_water", wp, "water_clear", 64), x, y, z)
    return H


def _ring_r(curve, z):
    for (r0, z0), (r1, z1) in zip(curve, curve[1:]):
        if z0 <= z <= z1 and z1 > z0:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return curve[-1][0]


def glazed(o, part, prof, mat, seg):
    """Lathe a ceramic piece; glazed finishes get an unglazed bisque foot ring (2026-11-11 P2)."""
    ob = lathe(o, part, prof, mat, seg)
    return bisque_foot(ob, prof) if mat in GLAZED else ob


def cup_with_handle(o, part, R, H, mat, x, y, z=0.0, yaw=0.0, wall=.35):
    outer = [(R * .62, 0), (R * .8, H * .12), (R * .97, H * .55), (R, H)]
    _offset(glazed(o, part, vessel_profile(_spline(outer, 16), wall, .5, .2, .45), mat, 48), x, y, z)
    HV, HF, HM = [], [], []
    pts = []
    for k in range(13):                                   # C-shaped handle
        a = -math.pi / 2 + math.pi * k / 12
        pts.append(Vector((R * .97 - .15 + H * .3 * math.cos(a), 0, H * .5 + H * .26 * math.sin(a))))
    add_sweep(HV, HF, HM, 0, pts, [.32] * len(pts), 8)
    c, s = math.cos(yaw), math.sin(yaw)
    HV = [(px * c - py * s, px * s + py * c, pz) for px, py, pz in HV]
    h = mesh_object(o, part + "_handle", HV, HF, [mat])
    return _offset(h, x, y, z)


# ------------------------------------------------------------------ forms
RIM_GLAZE = {"ceramic": (("#E7DECC", "#F8F2E6"), ("#D3C5AC", "#E0D4BE")),   # r17: softer lip (thin dark line aliased in three.js)
             "ceramic_sage": (None, ("#66725B", "#7E8A72")),
             "ceramic_charcoal": (None, ("#34322F", "#45433F"))}


def _ps_glaze(ob, cer, prof, seg, rim_k):
    """place_setting only (2026-11-19 r13: plate and bowl read plain matte cream): a glossy
    coated glaze variant on the glazed faces, and a toasted/darker glaze edge where the glaze
    thins over the rolled lip (profile segments rim_k). The bisque foot slot stays as it is."""
    if cer not in RIM_GLAZE:
        return ob
    import bpy
    body_ramp, rim_ramp = RIM_GLAZE[cer]
    fresh = bpy.data.materials.get("Interior/place_glaze_" + cer) is None
    gl = material_variant(cer, "place_glaze_" + cer, ramp=body_ramp, rough=.12, bump_strength=.06)
    rim = material_variant(cer, "place_glaze_rim_" + cer, ramp=rim_ramp, rough=.14, bump_strength=.06)
    if fresh:
        for m in (gl, rim):
            p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            p.inputs["Coat Weight"].default_value = .55
            p.inputs["Coat Roughness"].default_value = .06
    for i, m in enumerate(ob.data.materials):
        if m is not None and m.name == "Interior/" + cer:
            ob.data.materials[i] = gl
    return _film_segments(ob, prof, seg, rim, lambda k, a, b: k in rim_k)


def _ps_dish(o, part, prof, cer, seg, foot_k):
    """place_setting only (2026-11-19 r19, review: grainy grey bisque band under the plate rim,
    tan bisque disc on the bowl's inner floor, dotted rim in three.js from the separate darker lip
    film). One continuous glossy glaze over the whole dish (top, lip, underside and the bowl's
    inner floor); raw bisque only on the narrow foot-ring contact segments foot_k. No separate
    rim material, so no thin contrasting band to alias at the silhouette."""
    """2026-11-19 r20 (review: dark dots along the bowl / plate rims, silhouettes, the plate's
    well edge and the bowl's inner-floor ring in three.js). Cause: the glaze's micro-bump was
    baked into a tangent-space normal map; the flat well / inner floor discs got box-projected UVs
    (only faces spanning several ring heights get the turned UVs), so the tangent frame jumped at
    those rings, and at grazing silhouettes the sub-mm normal noise turned facets away from the
    viewer (dark specks). Now: (1) the glaze has NO bump (a fired glaze is mirror-smooth), so no
    normal map is exported; (2) the flat run that ends at the axis (plate well, bowl inner floor) is
    re-sampled as a 0.3 mm dish with rings down to 6 % of its radius, so the whole visible surface
    gets one continuous turned UV map (only a tiny hidden pole cap stays box-mapped). Segment
    indices before that run are unchanged, so foot_k still addresses the foot ring."""
    if len(prof) >= 2 and prof[-1][0] < 1e-4 and abs(prof[-2][1] - prof[-1][1]) < 1e-6:
        z0 = prof[-1][1]
        i = len(prof) - 1
        while i > 0 and abs(prof[i - 1][1] - z0) < 1e-6:
            i -= 1
        r0 = prof[i][0]
        dz = .03
        prof = list(prof[:i + 1]) + [(r0 * f, z0 - dz * (1 - f)) for f in (.75, .5, .32, .18, .06)] + [(0, z0 - dz)]
    ob = lathe(o, part, prof, cer, seg)
    if cer not in RIM_GLAZE:
        return ob
    import bpy
    from interior_engine.materials.pbr import create
    # r21 (review: dotted dark pixels on the bowl lip, the bowl's inner floor ring, the plate rim
    # and the plate's well ring in the production three.js viewer). Every dish is ONE closed
    # lathe (no second shell), so these were not two coincident surfaces: the stock glaze was
    # exported doubleSided, and the viewer's sun shadow map (castShadow + receiveShadow, no
    # bias) then renders the lit FRONT faces into the shadow map, so the glossy glaze shadowed
    # itself in dots wherever it turns towards grazing light (lip, rim, well / floor rings).
    # The r21 glaze is single-sided (glTF doubleSided false -> three.js FrontSide, whose shadow
    # pass draws the BACK faces, 4-5 mm below the lit surface): no self-shadow acne. The dishes
    # are closed solids, so no back face is ever seen.
    key = "ps_glaze_r21_" + cer
    gl = bpy.data.materials.get("Interior/" + key)
    if gl is None:
        gl = material_variant(cer, key, ramp=RIM_GLAZE[cer][0], rough=.12)
        p = next(n for n in gl.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        p.inputs["Coat Weight"].default_value = .55
        p.inputs["Coat Roughness"].default_value = .06
        for lnk in list(p.inputs["Normal"].links):
            gl.node_tree.links.remove(lnk)
        for lnk in list(p.inputs["Coat Normal"].links) if "Coat Normal" in p.inputs else []:
            gl.node_tree.links.remove(lnk)
        gl.use_backface_culling = True
    ob.data.materials[0] = gl
    return _film_segments(ob, prof, seg, create("ceramic_bisque"), lambda k, a, b: k in foot_k)


def _ps_plate_profile(R, well_frac, H, t, foot_frac, foot_h, lift=.03, n=18):
    """place_setting plate only (r21, review: grey speckled halo on the table round the plate
    base in EEVEE). dish_profile() (still used unchanged by teapot_set's tray) ends the foot ring
    in a 3 mm band only 0-0.2 mm above z = 0, i.e. near-coplanar with the table plane, which
    z-fought into a speckled ring. Here the foot ring is a rounded bead whose single lowest ring
    stands `lift` (0.3 mm) clear of z = 0 and whose flanks rise 0.3 mm within 0.8 mm and 0.8 mm
    within 2.2 mm, so no face of the dish lies within 0.3 mm of the table. Top surface, rim, lip
    and underside are those of dish_profile. Foot-ring segments are 1..6."""
    rw, rf = R * well_frac, R * foot_frac
    base = foot_h + t

    def ztop(r):
        if r <= rw:
            return base
        s = (r - rw) / (R - rw)
        return base + (H - t / 2 - base) * math.sin(s * math.pi / 2) ** 1.3

    prof = [(0, foot_h + .05), (rf - .45, foot_h), (rf - .22, .11), (rf - .08, lift + .03), (rf, lift),
            (rf + .08, lift + .03), (rf + .22, .11), (rf + .45, foot_h * .9)]
    for k in range(1, n + 1):
        r = rf + .45 + (R - rf - .45) * k / n
        prof.append((r, ztop(r) - t))
    zc = ztop(R) - t / 2
    for k in range(1, 8):
        a = -math.pi / 2 + math.pi * k / 8
        prof.append((R + t / 2 * math.cos(a), zc + t / 2 * math.sin(a)))
    for k in range(n, -1, -1):
        r = rw + (R - rw) * k / n
        prof.append((r, ztop(r)))
    prof += [(rw * .5, base), (0, base)]
    return prof, H


def _ps_glass_r21():
    """place_setting tumbler films (r21, review: transmission 0 with an opaque blue-grey base
    colour read as frosted pale plastic in three.js, waterline barely visible). New names (the
    published tableware/glass r16 films are untouched): a near-neutral, very light tint, low
    alpha, glossy (roughness 0.07) with transmission 0.5 (the QA rig only converts > 0.5 to a
    raytraced lens), so three.js renders it as a clear physical transmissive glass; the rim bead
    and the heavy base stay a little denser so the edges read. Water: a clearly bluer, slightly
    denser alpha body, so the waterline contrasts with the clear glass above it."""
    import bpy
    out = {}
    for src, key, color, alpha, rough, spec, trans in (
            ("glass_r16_wall", "ps_r21_glass_wall", "#E4EEF0", .20, .07, .8, .5),
            ("glass_r16_rim", "ps_r21_glass_rim", "#D2E2E6", .42, .07, .9, .5),
            ("glass_r16_base", "ps_r21_glass_base", "#DCE9EC", .36, .08, .8, .5),
            ("glass_r16_water", "ps_r21_glass_water", "#8EC4DA", .40, .05, .7, 0.0)):
        name = "Interior/" + key
        m = bpy.data.materials.get(name)
        if m is None:
            m = bpy.data.materials["Interior/" + src].copy()
            m.name = name
            from interior_engine.materials.pbr import rgba
            p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            p.inputs["Base Color"].default_value = rgba(color)
            p.inputs["Alpha"].default_value = alpha
            p.inputs["Roughness"].default_value = rough
            p.inputs["Specular IOR Level"].default_value = spec
            p.inputs["Transmission Weight"].default_value = trans
            m.diffuse_color = rgba(color)[:3] + (alpha,)
            m.roughness = rough
            m.surface_render_method = "BLENDED"
            m.use_raytrace_refraction = False
            m.use_backface_culling = True
        out["Interior/" + src] = m
    return out


def _ps_spoon(V, F, FM, L=20.0, ring=12):
    """place_setting spoon (r13: the leaf-shaped blade read as a spade): the r11 handle with a
    real oval, dished spoon bowl (6.4 x 4.2 cm, 0.8 cm deep, 1.2 mm shell) resting on the table."""
    def spec(u):
        if u < .62:
            hw = .48 + .3 * (1 - u / .62) ** 2
            return (0, 0, hw, .22)
        return (0, .55 * (u - .62) / .08, _lerp(.42, .32, (u - .62) / .08), .15)
    _ellip_strip(V, F, FM, 0, _stations(L * .7, lambda u: spec(u * .7), 36), ring)
    R, dep, t = 2.1, .8, .12
    prof = [(0, 0), (R * .5, dep * .22), (R * .8, dep * .6), (R, dep)]
    prof += [(R - t / 2 + t / 2 * math.cos(a), dep + t / 2 * math.sin(a)) for a in (math.pi / 3, 2 * math.pi / 3)]
    prof += [(R - t, dep), (R * .8 - t * .9, dep * .6 + t), (R * .5 - t * .5, dep * .22 + t), (0, t)]
    seg = 48
    rings = []
    ky = 3.2 / R
    yc = L * .7 + 3.2 - .45
    for r, z in prof:
        if r < 1e-6:
            rings.append([len(V)]); V.append((0.0, yc, z))
        else:
            ring = []
            for k in range(seg):
                a = 2 * math.pi * k / seg
                ring.append(len(V)); V.append((r * math.cos(a), yc + ky * r * math.sin(a), z))
            rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            F += [(a[0], b[(k + 1) % seg], b[k]) for k in range(seg)]
        elif len(b) == 1:
            F += [(a[k], a[(k + 1) % seg], b[0]) for k in range(seg)]
        else:
            F += [(a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]) for k in range(seg)]
        FM += [0] * seg


def _ps_napkin(o, part, W, D, mat, x, y, z=0.0, layers=3, th=.2, loft=2.4):
    """place_setting only (2026-11-19 r15, review: napkin a flat slab with minimal folds). A
    Z-folded linen napkin: three lofted layers (centre spacing 2.4 x the cloth thickness) joined
    by round fold rolls at both ends, the top layer stopping short so the stepped edges read. The
    upper layers droop softly towards the side edges (0 at the centre line, where the fork rests)
    with a gentle lengthwise wave, and the side edges ripple in plan. The droop ramps in with
    height over one layer spacing (max slope 0.4 < 1) and never exceeds the 2.8 mm air gap above
    the flat bottom layer, so no layer or fold overtakes another."""
    # r23 (review, three.js: jagged napkin edges): the path is sampled every 4 mm (was 1 cm) with
    # 16-segment fold rolls (was 9), the sheet has 96 columns (was 40), and the two side edges are
    # a rounded hem: over the last 5 mm the cloth thins on a quarter-ellipse to 45 % (no square
    # 2 mm cap whose averaged normals shaded as a dark, stepped line). Same fold shape and height.
    gap = th * loft
    half = D / 2 - gap / 2
    P = _line((-half, th / 2), (half, th / 2), .4)
    for k in range(1, layers):
        z0 = th / 2 + (k - 1) * gap
        fwd = k % 2 == 1
        cy = half if fwd else -half
        P += _arc(cy, z0 + gap / 2, gap / 2, -math.pi / 2 if fwd else 3 * math.pi / 2, math.pi / 2, 16)[1:]
        end = -cy if k < layers - 1 else -cy * .78
        P += _line((cy, z0 + gap), (end, z0 + gap), .4)[1:]

    def hem(xx, i):
        e = (abs(xx) - (W / 2 - .5)) / .5
        return th if e <= 0 else th * (.45 + .55 * math.sqrt(max(0.0, 1 - e * e)))

    def deform(xx, yy, zz, i, nrm):
        xn = 2 * xx / W
        wz = min(1.0, max(0.0, (zz - th / 2) / gap))
        dz = wz * (.1 * (math.cos(2.4 * xn) - 1) + .07 * xn * xn * math.sin(.55 * yy + 1.3 * xn))
        return (xx + .12 * xn * xn * math.sin(.45 * yy + .7), yy + .12 * math.sin(2.7 * xn + 1.1), zz + dz)
    Vn, Fn = _sheet(P, W, 96, hem, deform)
    _offset(mesh_object(o, part, Vn, Fn, [mat]), x, y, z)
    return th + (layers - 1) * gap


# ------------------------------------------------------------------ r22 place_setting dishes
# 2026-11-20 r22 (review, production three.js viewer: broken dark dotted line round the bowl lip
# and the bowl's inner floor ring, dark specks near the plate's well edge; EEVEE: grainy grey
# ring on the table under the plate rim). The three.js QA viewer has no shadow map, so the dots
# are shading, not z-fighting or shadow acne: smooth vertex normals averaged across the old
# profiles' creases (6-segment 4 mm lip, 45-degree floor chamfer, sin^1.3 well edge with an
# infinite-curvature start, 0.4 mm-wide foot steps) point away from the camera on front-facing
# facets near grazing angles, and the near-mirror clear coat (roughness 0.06) turned each such
# facet into a dark sub-pixel speck. The r22 dishes are built from curvature-continuous curves
# (no creases anywhere, every turn an arc or a C1 Hermite / power blend), densely sampled, with
# a 2.25 mm rounded lip, and a single satin glaze (roughness 0.35, no coat, no normal map),
# single-sided (three.js FrontSide; in the production viewer's shadow pass the back faces 4.5 mm
# below the lit surface are drawn, so there is no self-shadow acne either).
def _r22_hermite(knots, n):
    """C1 curve through knots [(r, z, tr, tz)] (unit-ish tangent directions); cubic Hermite per
    span with tangent length = chord. n samples per span; returns points incl. both ends."""
    out = [(knots[0][0], knots[0][1])]
    for (r0, z0, a0, b0), (r1, z1, a1, b1) in zip(knots, knots[1:]):
        c = math.hypot(r1 - r0, z1 - z0)
        l0, l1 = math.hypot(a0, b0), math.hypot(a1, b1)
        m0 = (a0 / l0 * c, b0 / l0 * c)
        m1 = (a1 / l1 * c, b1 / l1 * c)
        for i in range(1, n + 1):
            t = i / n
            h00, h10, h01, h11 = 2 * t ** 3 - 3 * t * t + 1, t ** 3 - 2 * t * t + t, -2 * t ** 3 + 3 * t * t, t ** 3 - t * t
            out.append((h00 * r0 + h10 * m0[0] + h01 * r1 + h11 * m1[0], h00 * z0 + h10 * m0[1] + h01 * z1 + h11 * m1[1]))
    return out


def _r22_plate_profile(R, well_frac, H, t, foot_frac, foot_h, lift=.05, n=32):
    """place_setting plate (r22). Top: flat well, then a cavetto / flange rising by a
    sin(pi/2 * smoothstep) ease (zero slope at the well edge AND at the lip, finite curvature), so
    there is no crease at the well edge. Underside: the top offset by t, slightly domed inside the
    foot, with a foot ring that is a cosine bead (C1) whose single lowest ring stands `lift` clear
    of z = 0; the plate body under the foot is foot_h above the table. Lip: an 18-segment
    semicircle of radius t / 2 joining top and underside tangentially (outer edge at R + t / 2,
    as before, so the bbox is unchanged). Counter-clockwise for lathe()."""
    rw, rf, hw = R * well_frac, R * foot_frac, .8
    base = foot_h + t
    A = H - t / 2 - base

    def ztop(r):
        if r <= rw:
            return base
        s = min(1.0, (r - rw) / (R - rw))
        return base + A * math.sin(math.pi / 2 * s * s * (3 - 2 * s))

    def zund(r):
        z = ztop(r) - t
        if r < rw:
            z += .04 * (1 - r / rw) ** 2                     # slight dome inside the foot
        if abs(r - rf) < hw:
            w = .5 * (1 + math.cos(math.pi * (r - rf) / hw))
            z -= (z - lift) * w
        return z

    rs = [(rf - hw * 1.4) * k / 12 for k in range(13)]
    rs += [rf + hw * (k / 14 - 1) for k in range(29)]          # foot bead, 0.57 mm steps
    rs += [rf + hw * 1.4]
    rs += [rf + hw * 1.4 + (R - rf - hw * 1.4) * k / n for k in range(1, n + 1)]
    prof = [(r, zund(r)) for r in rs]
    zc = ztop(R) - t / 2
    for k in range(1, 18):
        a = -math.pi / 2 + math.pi * k / 18
        prof.append((R + t / 2 * math.cos(a), zc + t / 2 * math.sin(a)))
    for k in range(n, -1, -1):
        r = rw + (R - rw) * k / n
        prof.append((r, ztop(r)))
    prof += [(rw * .5, base), (0, base)]
    return prof


def _r22_bowl_profile(bR, wall=.45, Hb=5.8):
    """place_setting bowl (r22). Outer: domed recess under the floor, a rounded foot ring (single
    lowest ring at z = 0, ~1.3 mm bead radius), a C1 Hermite body (the r13-r21 silhouette, lifted
    onto the foot) arriving vertical at the rim; an 18-segment semicircular lip of radius wall / 2
    (2.25 mm); inside: the body offset by `wall` along its normals down to the floor, then a
    power-curve floor (z = zf + d (r / r0)^p, p matched to the wall slope: one smooth fillet into a
    flat floor, no chamfer). Counter-clockwise for lathe()."""
    k = bR / 7.5
    K = [(0.0, .36, 1, 0), (2.45 * k, .30, 1, -.05), (2.9 * k, 0.0, 1, 0), (3.35 * k, .42, 1, 1.2),
         (4.2 * k, .85, 1, .62), (5.4 * k, 1.55, 1, .95), (6.95 * k, 3.75, .4, 1), (bR, Hb, 0, 1)]
    foot = _r22_hermite(K[:4], 12)
    body = _r22_hermite(K[3:], 14)
    outer = foot + body[1:]
    prof = list(outer)
    for j in range(1, 18):
        a = math.pi * j / 18
        prof.append((bR - wall / 2 + wall / 2 * math.cos(a), Hb + wall / 2 * math.sin(a)))
    # inner wall: offset of the body samples (top -> K4) by `wall` along the inward normal
    inner = []
    for i in range(len(body) - 1, -1, -1):
        r, z = body[i]
        pa, pb = body[max(0, i - 1)], body[min(len(body) - 1, i + 1)]
        tr, tz = pb[0] - pa[0], pb[1] - pa[1]
        L = math.hypot(tr, tz)
        if i == len(body) - 1:
            tr, tz, L = 0.0, 1.0, 1.0                         # rim arrives vertical (K7)
        inner.append((r - wall * tz / L, z + wall * tr / L))
        if i == 14:                                          # body[14] = K4: floor starts here
            break
    r0, z0 = inner[-1]
    tr, tz = K[4][2], K[4][3]
    slope = tz / tr
    zf = .95
    p = slope * r0 / (z0 - zf)
    for j in range(1, 17):
        u = 1 - (j / 16) ** 1.6
        inner.append((r0 * u, zf + (z0 - zf) * u ** p))
    prof += inner[:-1] + [(0.0, zf)]
    return prof


def _r22_glaze(cer):
    """Satin glaze for the r22 dishes: the stock glazed-stoneware graph (baked speckle colour),
    the RIM_GLAZE body ramp, roughness 0.35, no clear coat, no bump (no normal map), single-sided."""
    import bpy
    key = "ps_glaze_r22_" + cer
    gl = bpy.data.materials.get("Interior/" + key)
    if gl is None:
        # cream: a narrower speckle ramp than RIM_GLAZE (v1 browser check: the darkest speckle
        # texels read as faint dots on the bowl at viewer distance); sage / charcoal unchanged.
        ramp = ("#ECE4D4", "#F7F1E5") if cer == "ceramic" else RIM_GLAZE[cer][0]
        gl = material_variant(cer, key, ramp=ramp, rough=.35)
        p = next(n for n in gl.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        p.inputs["Coat Weight"].default_value = 0.0
        for lnk in list(p.inputs["Normal"].links):
            gl.node_tree.links.remove(lnk)
        for lnk in list(p.inputs["Coat Normal"].links) if "Coat Normal" in p.inputs else []:
            gl.node_tree.links.remove(lnk)
        gl.use_backface_culling = True
    return gl


def _r22_dish(o, part, prof, cer, seg, foot_z):
    """Lathe one r22 dish. A flat run ending at the axis (plate well) is re-sampled as a 0.3 mm
    dish (as r20, so the turned UV map covers it). Glazed finishes get _r22_glaze everywhere
    except the foot-ring contact faces (both profile ends at z <= foot_z), which stay bisque."""
    if len(prof) >= 2 and prof[-1][0] < 1e-4 and abs(prof[-2][1] - prof[-1][1]) < 1e-6:
        z0 = prof[-1][1]
        i = len(prof) - 1
        while i > 0 and abs(prof[i - 1][1] - z0) < 1e-6:
            i -= 1
        r0 = prof[i][0]
        prof = list(prof[:i + 1]) + [(r0 * f, z0 - .03 * (1 - f)) for f in (.75, .5, .32, .18, .06)] + [(0, z0 - .03)]
    ob = lathe(o, part, prof, cer, seg)
    if cer not in RIM_GLAZE:
        return ob, prof
    from interior_engine.materials.pbr import create
    ob.data.materials[0] = _r22_glaze(cer)
    _film_segments(ob, prof, seg, create("ceramic_bisque"), lambda k, a, b: max(a[1], b[1]) <= foot_z)
    return ob, prof


def place_setting(p):
    """2026-11-19 r13 (review: faceted opaque glass, spade-shaped spoon, fork stranded far left on
    the napkin, plain matte dishes): the spoon has a real oval dished bowl, the cutlery follows the
    classic layout, and plate and bowl have a glossy glaze with a darker glazed lip.
    2026-11-19 r15 (review: spoon bowl overlapping the glass, knife tip against the plate rim,
    ghostly glass with a flat blue water block, flat slab napkin):
    - knife edge now faces the plate (straight spine outside), handle 4 cm off the plate rim
      line, spoon 5 cm beyond it;
    - handle ends on the plate front line (y = -14), so the knife tip (y 9) and spoon bowl
      (y <= 6) stop 9-12 cm short of the glass, which stands above the knife tip (x R+3,
      y 22): no cutlery lies under, behind or visually against it in the QA views;
    - the tumbler is the r14 tableware/glass tumbler (rolled rim bead, thick base with punt,
      denser rim / base films, transmissive water with a meniscus), moved into place;
    - the napkin is a lofted three-layer Z-fold (_ps_napkin)."""
    """2026-11-19 r17 (review: sprawling 52 x 40 cm layout with the glass 25 cm off the plate,
    fork / knife read as pointing the wrong way, blurry glass base and jagged rims in three.js,
    noisy contact shadow under the plate):
    - compact classic layout: fork (on its napkin) 1.2 cm left of the plate, knife 2 cm right of
      it with spoon beside it, all handle ends on one line 1.5 cm inside the plate front edge;
      the glass stands just above the knife tip, 2 cm beyond it;
    - _r17_knife: a real table knife with a straight cutting edge facing the plate and a spine
      that curves down to a rounded tip on the outside (the r15 dagger read edge-out);
    - the tumbler is the approved tableware/glass r16 body (pure alpha films, no transmission
      blur in three.js) via _r17_ps_tumbler;
    - plate turned at 128 segments with a wider, lower foot (less dark, noisy gap under the rim),
      softer lip glaze tone."""
    o = root("tableware_place_setting")
    D = p["plate_diameter"]; R = D / 2
    cer, met = p["ceramic"], p["cutlery"]
    # r22: dishes rebuilt for the three.js viewer (see _r22_plate_profile / _r22_bowl_profile):
    # crease-free, densely turned sections, 2.25 mm rounded lips, satin single-sided glaze. The
    # plate body now stands 4 mm clear of the table (foot_h 0.25 -> 0.4) on a cosine foot bead
    # whose lowest ring is 0.5 mm up, so no face is near-coplanar with the table and more light
    # reaches under the rim (softer, cleaner shadow than the old 2.5 mm slot).
    foot_h, t = .4, .45
    pprof = _r22_plate_profile(R, .6, 2.0, t, .72, foot_h)
    _r22_dish(o, "plate", pprof, cer, 160, .09)
    top = foot_h + t
    if p["bowl"] == "on":
        bR = p["bowl_diameter"] / 2
        bprof = _r22_bowl_profile(bR)
        # the bowl's foot bead (lowest ring at local z 0, radius rc) sits 0.4 mm into the well,
        # whose re-sampled 0.3 mm dish is linear in r: the well crosses the bead flanks, no
        # parallel overlap.
        rw, rc = R * .6, 2.9 * bR / 7.5
        well_z = top - .03 * (1 - rc / rw)
        bob, _ = _r22_dish(o, "bowl", bprof, cer, 128, .05)
        _offset(bob, 0, 0, well_z - .04)
    nap_w, nap_d = 12.0, 24.0
    nap_x = -(R + 1.2 + nap_w / 2)
    nap_top = 0.0
    y0 = -(R - 1.5)                              # common line of the handle ends
    if p["napkin"] == "left":
        nap_top = _ps_napkin(o, "napkin", nap_w, nap_d, p["napkin_fabric"], nap_x, y0 + 11.0)
    # r23 (review, three.js: steel cutlery dotted / beaded): 24-segment cross-sections (tines 16,
    # was 12 / 8) and a Form-local satin metal (_r23_cutlery_mat: roughness 0.42, constant alloy
    # colour, no baked speckle / brushed normal map, whose box-projected UV seams on these thin
    # curved bodies shaded as rows of dots).
    cm = _r23_cutlery_mat(met)
    fV, fF, fM = [], [], []
    fork(fV, fF, fM, ring=24)
    fx = nap_x if p["napkin"] == "left" else -(R + 2.8)
    use_material(mesh_object(o, "fork", [(a + fx, b + y0, c + nap_top) for a, b, c in fV], fF, [met]), cm)
    kV, kF, kM = [], [], []
    _r17_knife(kV, kF, kM, ring=24)
    kx = R + 2.45                                # cutting edge (local x -0.45) 2 cm off the rim
    use_material(mesh_object(o, "knife", [(a + kx, b + y0, c) for a, b, c in kV], kF, [met]), cm)
    sV, sF, sM = [], [], []
    _ps_spoon(sV, sF, sM, ring=24)
    use_material(mesh_object(o, "spoon", [(a + R + 7.0, b + y0, c) for a, b, c in sV], sF, [met]), cm)
    if p["napkin"] == "on_plate":
        _ps_napkin(o, "napkin", 12, 20, p["napkin_fabric"], 0, 0, top if p["bowl"] == "off" else top + 5.4)
    gx, gy = R + 2.5, y0 + 23.0 + 2.0 + GLASS_SIZES["tumbler"][0]
    if p["glass"] == "tumbler":
        # r23: the same tumbler as tableware/glass (_r23_tumbler, approved bathroom-glass recipe),
        # moved into place.
        before = set(o.children)
        gR, gH = GLASS_SIZES["tumbler"]
        _r23_tumbler(o, "glass", gR, gH, .25, .6)
        for ob in o.children:
            if ob not in before:
                ob.location = (gx / 100, gy / 100, 0.0)
    elif p["glass"] == "wine":
        build_glass(o, "glass", "wine", 1.0, 2.5, .35, gx, gy + .6, hero=True)
    set_dynamic(o, decor=decor_meta(o, "tableware", "rect", "surface", groups=0))
    return o


def _r23_cutlery_mat(met):
    """place_setting cutlery finish (r23): the stock metal with roughness 0.42 (satin / brushed),
    Base Color, Roughness and Normal unlinked (constant alloy colour, no normal map)."""
    import bpy
    from interior_engine.materials.pbr import rgba
    # v2 (browser check of v1 at roughness 0.3: the thin handles still sparkled into a beaded
    # edge on mobile, sub-pixel env-map reflections): roughness 0.42, a brushed satin.
    key = "ps_r23b_cutlery_" + met
    m = bpy.data.materials.get("Interior/" + key)
    if m is not None:
        return m
    col = {"stainless": "#C4C3BF", "brass": "#B18A51", "metal_dark": "#4B4A43"}.get(met, "#C4C3BF")
    m = material_variant(met, key, color=col, rough=.42)
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for sock in ("Base Color", "Roughness", "Normal"):
        for lnk in list(p.inputs[sock].links):
            m.node_tree.links.remove(lnk)
    p.inputs["Base Color"].default_value = rgba(col)
    p.inputs["Roughness"].default_value = .42
    p.inputs["Metallic"].default_value = 1.0 if not p.inputs["Metallic"].is_linked else p.inputs["Metallic"].default_value
    return m


def _r17_knife(V, F, FM, L=23.0, ring=12):
    """place_setting only (r17): dinner knife with a STRAIGHT cutting edge on -x (towards the
    plate) and a spine on +x that curves down to a rounded tip on the edge line; 2 cm deep blade,
    slim bolster, swelling handle. Rests on z = 0, handle end at y = 0, tip at y = L."""
    edge = -.45

    def spec(u):
        if u < .45:
            hw = .55 + .12 * math.sin(math.pi * u / .45)
            return (0, 0, hw, .32)
        if u < .5:
            t = (u - .45) / .05
            return (0, 0, _lerp(.6, .45, t), _lerp(.32, .14, t))
        s = (u - .5) / .5
        hw = _lerp(.45, 1.0, min(1.0, s / .1))
        if s > .1:
            q = (s - .1) / .9
            # v2: tip width floor 2.2 mm (a 0.9 mm tip ring sheared into opposed corner normals)
            hw = max(.22, 1.0 * (1 - q ** 2.2) ** .5)
        return (edge + hw, .12 * s * s, hw, _lerp(.12, .08, s))
    _ellip_strip(V, F, FM, 0, _stations(L, spec, 72), ring)


def _r17_ps_tumbler(o, part, R, H, wall, fill):
    """place_setting only (r17, review: the r14 tumbler's transmission-0.5 films rendered as a
    blurry smear at the base in three.js). Uses the approved tableware/glass r16 tumbler body
    and alpha-only films unchanged (called, not modified).
    r20 (review: a thin bright vertical seam line up the wall in three.js): the near-mirror films
    (roughness 0.05, specular 1.0) reflected the viewer's environment as one razor-thin vertical
    streak on the outer wall and again on the inner wall. place_setting now swaps in its own
    copies of the r16 films (new names, tableware/glass untouched) with a satin roughness and a
    lower specular level, so the cylinder shows a soft, broad sheen instead of a hairline."""
    import bpy
    before = set(o.children)
    h = _r16_tumbler(o, part, R, H, wall, fill)
    swap = {}
    for src, rough, spec in (("glass_r16_wall", .2, .55), ("glass_r16_rim", .16, .6),
                             ("glass_r16_base", .18, .55), ("glass_r16_water", .12, .5)):
        name = "Interior/ps_r20_" + src
        m = bpy.data.materials.get(name)
        if m is None:
            m = bpy.data.materials["Interior/" + src].copy()
            m.name = name
            p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            p.inputs["Roughness"].default_value = rough
            p.inputs["Specular IOR Level"].default_value = spec
            m.roughness = rough
        swap["Interior/" + src] = m
    for ob in o.children:
        if ob in before or ob.type != "MESH":
            continue
        for i, m in enumerate(ob.data.materials):
            if m is not None and m.name in swap:
                ob.data.materials[i] = swap[m.name]
    return h


def _r14_glass_mat(key, color, alpha, transmission=.5, rough=.05, spec=.85, ior=1.5):
    """2026-11-19 r14, tableware/glass only (new material names, so place_setting's cached
    'glass_tumbler_plain' / 'water_blend' are untouched). Alpha-blended, single-sided film with a
    light blue-grey tint, IOR 1.5, low roughness and a raised specular level so the rim, heel and
    wall catch the key light. Transmission 0.5 (not higher): the QA rig converts any material with
    transmission > 0.5 to a raytraced refractive lens, which rendered the r3 tumbler as an opaque
    grey-green solid; at 0.5 the film stays a see-through glass in EEVEE and three.js."""
    import bpy
    name = "Interior/" + key
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = material_variant("glass", key, color=color, rough=rough, transmission=transmission, preview_alpha=alpha)
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Alpha"].default_value = alpha
    p.inputs["IOR"].default_value = ior
    p.inputs["Specular IOR Level"].default_value = spec
    m.surface_render_method = "BLENDED"
    m.use_raytrace_refraction = False
    m.use_backface_culling = True
    return m


def _r14_water_mat(key="glass_r14_water", color="#C6E4EE", rough=.02, transmission=.9):
    """Transmissive still water (transmission 0.9, IOR 1.333), light blue body colour."""
    m = material_variant("water_clear", key, color=color, rough=rough, transmission=transmission, preview_alpha=.35)
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["IOR"].default_value = 1.333
    p.inputs["Specular IOR Level"].default_value = .7
    return m


def _r14_tumbler(o, part, R, H, wall, fill, seg=96):
    """2026-11-19 r14 tableware/glass tumbler / highball (review: wall an invisible grey haze with no
    rim, thickness or refraction; water an opaque milky solid with a flat top; base a dark smudge).
    One watertight turned glass body traced counter-clockwise:
      - a thick solid base (0.8-1.2 cm) with a 2 mm punt underneath and a rounded heel (r 4 mm);
      - a tapered wall of the real wall thickness;
      - a rolled rim bead: a circle of radius 0.75 x wall centred on the wall, outer edge exactly at
        R and its top exactly at H (bbox unchanged), slightly thicker than the wall like a fire-
        polished rim;
      - the inside wall runs down into a 3.5 mm fillet onto the inner floor.
    Rim bead and base carry denser films of the same tint, the wall a lighter one. Water follows the
    inner wall / fillet 0.4 mm inside it (no coincident faces) and climbs ~1.2 mm up the wall in a
    meniscus before flattening out."""
    b = wall * .75                       # rim bead radius
    r_c = R - b                          # bead centre radius (outer bead edge = R)
    z_c = H - b                          # bead centre height (bead top = H)
    r_top = r_c + wall / 2               # outer wall radius at the bead
    rb = R * .86                         # outer radius at the heel
    rh = .4                              # heel radius
    floor_t = min(1.2, max(.8, .11 * H))
    punt = .2
    a0, a1 = math.radians(-40), math.radians(220)
    z_bead0 = z_c + b * math.sin(a0)

    def r_out(z):
        return rb + (r_top - rb) * (z - rh) / (z_c - rh)

    prof = [(0, punt), (rb * .3, punt * .92), (rb * .55, punt * .6), (rb * .75, punt * .22), (rb - rh - .08, .015)]
    prof += [(rb - rh + rh * math.sin(math.pi / 2 * k / 6), rh - rh * math.cos(math.pi / 2 * k / 6)) for k in range(7)]
    n_out = 18
    z_last = z_bead0 - .2
    zo = [rh + (z_last - rh) * k / n_out for k in range(1, n_out + 1)]
    if min(abs(z - floor_t) for z in zo) > .1:       # ring at the top of the solid base (base film edge)
        zo = sorted(zo + [floor_t])
    prof += [(r_out(z), z) for z in zo]
    n_bead0 = len(prof)
    nb = 20
    prof += [(r_c + b * math.cos(a0 + (a1 - a0) * k / nb), z_c + b * math.sin(a0 + (a1 - a0) * k / nb)) for k in range(nb + 1)]
    n_bead1 = len(prof)
    fr = .35
    z_in_top = z_c + b * math.sin(a1) - .2
    z_in_bot = floor_t + fr
    ri = lambda z: r_out(z) - wall
    n_in = 16
    inner = [(ri(z_in_top - (z_in_top - z_in_bot) * k / n_in), z_in_top - (z_in_top - z_in_bot) * k / n_in) for k in range(n_in + 1)]
    prof += inner
    rf = ri(z_in_bot)
    fil = [(rf - fr + fr * math.cos(-math.pi / 2 * k / 6), floor_t + fr + fr * math.sin(-math.pi / 2 * k / 6)) for k in range(1, 7)]
    prof += fil + [((rf - fr) * .5, floor_t), (0, floor_t)]

    ob = lathe(o, part, prof, "glass", seg)
    use_material(ob, _r14_glass_mat("glass_r14_wall", "#86A1AD", .34, spec=1.0))
    _film_segments(ob, prof, seg, _r14_glass_mat("glass_r14_rim", "#5E7C88", .68),
                   lambda k, a, c: n_bead0 - 1 <= k < n_bead1)
    _film_segments(ob, prof, seg, _r14_glass_mat("glass_r14_base", "#C3D5DB", .60),
                   lambda k, a, c: max(a[1], c[1]) <= floor_t + 1e-6 or k < 12)
    g, men = .04, .12
    top = floor_t + (H - floor_t) * fill
    if fill > 0 and top - floor_t > .15 and top - men <= z_in_bot + .1:
        # shallow water: a flat disc inside the fillet zone
        wp = [(0, floor_t + g), (rf - fr, floor_t + g), (rf - fr, top), (0, top)]
        use_material(lathe(o, part + "_water", wp, "water_clear", seg), _r14_water_mat())
    elif fill > 0 and top - floor_t > .15:
        wp = [(0, floor_t + g), ((rf - fr) * .5, floor_t + g)]
        wp += [(rf - fr + (fr - g) * math.cos(-math.pi / 2 + math.pi / 2 * k / 6), floor_t + fr + (fr - g) * math.sin(-math.pi / 2 + math.pi / 2 * k / 6)) for k in range(7)]
        zs =[z_in_bot + (top - men - z_in_bot) * k / 10 for k in range(1, 11)]
        wp += [(ri(z) - g, z) for z in zs]
        wp += [(ri(top + men * .5) - g, top + men * .5), (ri(top + men) - g - .03, top + men),
               (ri(top) - .14, top + .035), (ri(top) - .4, top + .008), (ri(top) - 1.0, top), (0, top)]
        w = lathe(o, part + "_water", wp, "water_clear", seg)
        use_material(w, _r14_water_mat())
    return H


def _r16_glass_mat(key, color, alpha, rough=.05, spec=1.0, transmission=0.0):
    """2026-11-19 r16, tableware/glass only (new names; _r14_* stay untouched for place_setting and
    water_jug). Same alpha-blended single-sided film as r14, transmission kept below the QA rig's
    0.5 refraction threshold so no view turns it into a dark refractive lens. v2: transmission 0\n    (pure alpha film, as the approved vase glass): any transmission left screen-space noise in the\n    base."""
    import bpy
    name = "Interior/" + key
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = material_variant("glass", key, color=color, rough=rough, transmission=transmission, preview_alpha=alpha)
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Alpha"].default_value = alpha
    p.inputs["IOR"].default_value = 1.5
    p.inputs["Specular IOR Level"].default_value = spec
    m.surface_render_method = "BLENDED"
    m.use_raytrace_refraction = False
    m.use_backface_culling = True
    return m


def _r16_water_mat(key="glass_r16_water", color="#B9DCE8", alpha=.30):
    """r16 water (review: r14's transmission-0.9 DITHERED / raytraced water rendered as grainy
    speckle from above and as an opaque dark-teal block in the straight-on views). Now an
    alpha-blended pale-blue body like the glass film (transmission 0, no raytraced refraction,
    no dithering), so it reads the same light, see-through tint in every view and in three.js."""
    import bpy
    name = "Interior/" + key
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = material_variant("water_clear", key, color=color, rough=.02, transmission=0.0, preview_alpha=alpha)
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Alpha"].default_value = alpha
    p.inputs["IOR"].default_value = 1.333
    p.inputs["Specular IOR Level"].default_value = .8
    m.surface_render_method = "BLENDED"
    m.use_raytrace_refraction = False
    m.use_backface_culling = True
    return m


def _r16_tumbler(o, part, R, H, wall, fill, seg=96):
    """2026-11-19 r16 tableware/glass tumbler / highball (review of r14: speckled water and base,
    water an opaque dark-teal block with a dark rim band in the straight views, and a water column
    that bellied inward at the bottom). Same watertight turned body as _r14_tumbler (thick base with
    a punt, rounded heel, rolled rim bead with outer edge at R and top at H) but:
      - nearly straight walls (heel radius 0.95 R instead of 0.86 R) and a small 2 mm inner fillet,
        so the water column is a straight, barely tapered cylinder with a flat bottom edge;
      - one light film over the wall, a slightly denser (but light, not dark) rim and base film;
      - alpha-blended water (no dithered refraction noise) with a flat top and a 1 mm meniscus."""
    b = wall * .75
    r_c = R - b
    z_c = H - b
    r_top = r_c + wall / 2
    rb = R * .95
    rh = .35
    floor_t = min(1.2, max(.8, .11 * H))
    punt = .2
    a0, a1 = math.radians(-40), math.radians(220)
    z_bead0 = z_c + b * math.sin(a0)

    def r_out(z):
        return rb + (r_top - rb) * (z - rh) / (z_c - rh)

    prof = [(0, punt), (rb * .3, punt * .92), (rb * .55, punt * .6), (rb * .75, punt * .22), (rb - rh - .08, .015)]
    prof += [(rb - rh + rh * math.sin(math.pi / 2 * k / 6), rh - rh * math.cos(math.pi / 2 * k / 6)) for k in range(7)]
    n_out = 18
    z_last = z_bead0 - .2
    zo = [rh + (z_last - rh) * k / n_out for k in range(1, n_out + 1)]
    if min(abs(z - floor_t) for z in zo) > .1:
        zo = sorted(zo + [floor_t])
    prof += [(r_out(z), z) for z in zo]
    n_bead0 = len(prof)
    nb = 20
    prof += [(r_c + b * math.cos(a0 + (a1 - a0) * k / nb), z_c + b * math.sin(a0 + (a1 - a0) * k / nb)) for k in range(nb + 1)]
    n_bead1 = len(prof)
    fr = .2
    z_in_top = z_c + b * math.sin(a1) - .2
    z_in_bot = floor_t + fr
    ri = lambda z: r_out(z) - wall
    n_in = 16
    prof += [(ri(z_in_top - (z_in_top - z_in_bot) * k / n_in), z_in_top - (z_in_top - z_in_bot) * k / n_in) for k in range(n_in + 1)]
    rf = ri(z_in_bot)
    prof += [(rf - fr + fr * math.cos(-math.pi / 2 * k / 6), floor_t + fr + fr * math.sin(-math.pi / 2 * k / 6)) for k in range(1, 7)]
    prof += [((rf - fr) * .5, floor_t), (0, floor_t)]

    ob = lathe(o, part, prof, "glass", seg)
    use_material(ob, _r16_glass_mat("glass_r16_wall", "#9DB6BF", .30))
    _film_segments(ob, prof, seg, _r16_glass_mat("glass_r16_rim", "#A9C0C8", .50),
                   lambda k, a, c: n_bead0 - 1 <= k < n_bead1)
    _film_segments(ob, prof, seg, _r16_glass_mat("glass_r16_base", "#CFDFE4", .48),
                   lambda k, a, c: max(a[1], c[1]) <= floor_t + 1e-6 or k < 12)
    g, men = .04, .1
    top = floor_t + (H - floor_t) * fill
    if fill > 0 and top - floor_t > .15 and top - men <= z_in_bot + .1:
        wp = [(0, floor_t + g), (rf - fr, floor_t + g), (rf - fr, top), (0, top)]
        use_material(lathe(o, part + "_water", wp, "water_clear", seg), _r16_water_mat())
    elif fill > 0 and top - floor_t > .15:
        wp = [(0, floor_t + g), ((rf - fr) * .5, floor_t + g)]
        wp += [(rf - fr + (fr - g) * math.cos(-math.pi / 2 + math.pi / 2 * k / 6), floor_t + fr + (fr - g) * math.sin(-math.pi / 2 + math.pi / 2 * k / 6)) for k in range(7)]
        zs = [z_in_bot + (top - men - z_in_bot) * k / 8 for k in range(1, 9)]
        wp += [(ri(z) - g, z) for z in zs]
        wp += [(ri(top) - g - .02, top + men * .4), (ri(top) - .12, top + .02), (ri(top) - .35, top), (0, top)]
        use_material(lathe(o, part + "_water", wp, "water_clear", seg), _r16_water_mat())
    return H


def _r23_glass_mats():
    """2026-11-20 r23 tumbler glass (tableware/glass and the place_setting tumbler; review: r16 /
    r21 films read as a faint ghost or grey / milky plastic in three.js and EEVEE, water vanished,
    the base was an opaque milky disc, and a hard vertical white streak ran up the wall).
    Same recipe as the published, reviewer-approved bathroom glass (zz_chatgpt_night_bath10
    _r15_glass_pane via _r14_glass_mat): an alpha-blended single-sided film with transmission 0.5
    (three.js renders it in its physical transmission pass, the QA rig keeps it a see-through
    film), a very light near-neutral face tint at alpha 0.17 and specular 1.0, while the THICK
    glass (rolled rim bead, side of the solid base) carries the pane's denser green "cut edge"
    film, which is what draws a real glass outline in both renderers. The curved wall uses a
    satin-glossy roughness of 0.07 instead of the flat pane's 0.03, so the room environment
    reflects as a soft, broad sheen rather than one razor-thin vertical streak.
    Water is NOT transmissive: an alpha-blended aqua body (three.js draws it in the transparent
    pass after the transmissive glass, so it stays visible through the wall) with a denser
    waterline / meniscus band. New material names; r14 / r16 / bath materials are untouched."""
    import bpy
    # v2 (browser check of v1: the pane's full-strength #2F6A58 edge film read as a saturated green
    # plastic ring on a round rim and as a green plastic band round the base): the same green
    # glass hue, desaturated and lighter, at the density of thick clear glass seen edge-on.
    m = {"face": _r14_glass_mat("r23_tumbler_glass_face", "#B9CCCB", .19, rough=.07, spec=1.0),
         "edge": _r14_glass_mat("r23_tumbler_glass_edge_v2", "#7C9F95", .55, rough=.03, spec=1.0),
         "base": _r14_glass_mat("r23_tumbler_glass_base_v2", "#A3C1B8", .38, rough=.04, spec=1.0)}
    for k, key, color, alpha in (("water", "r23_tumbler_water", "#78B2C8", .40),
                                 ("line", "r23_tumbler_waterline", "#4A8CA6", .70)):
        name = "Interior/" + key
        w = bpy.data.materials.get(name)
        if w is None:
            w = material_variant("water_clear", key, color=color, rough=.03, transmission=0.0, preview_alpha=alpha)
            p = next(n for n in w.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            p.inputs["Alpha"].default_value = alpha
            p.inputs["IOR"].default_value = 1.333
            p.inputs["Specular IOR Level"].default_value = .8
            w.surface_render_method = "BLENDED"
            w.use_raytrace_refraction = False
            w.use_backface_culling = True
        m[k] = w
    return m


def _r23_tumbler(o, part, R, H, wall, fill, seg=96):
    """r23 tumbler / highball: exactly the _r16_tumbler body and water geometry (thick base with a
    punt, rounded heel, rolled rim bead with outer edge at R and top at H, flat-bottomed water
    column with a 1 mm meniscus; same bbox), re-dressed with the _r23_glass_mats recipe:
    rim bead = green cut-edge film, heel + side of the solid base = denser green base film,
    everything else (wall, punt, inner floor) = light face film; water body + waterline band."""
    M = _r23_glass_mats()
    b = wall * .75
    r_c = R - b
    z_c = H - b
    r_top = r_c + wall / 2
    rb = R * .95
    rh = .35
    floor_t = min(1.2, max(.8, .11 * H))
    punt = .2
    a0, a1 = math.radians(-40), math.radians(220)
    z_bead0 = z_c + b * math.sin(a0)

    def r_out(z):
        return rb + (r_top - rb) * (z - rh) / (z_c - rh)

    prof = [(0, punt), (rb * .3, punt * .92), (rb * .55, punt * .6), (rb * .75, punt * .22), (rb - rh - .08, .015)]
    prof += [(rb - rh + rh * math.sin(math.pi / 2 * k / 6), rh - rh * math.cos(math.pi / 2 * k / 6)) for k in range(7)]
    n_out = 18
    z_last = z_bead0 - .2
    zo = [rh + (z_last - rh) * k / n_out for k in range(1, n_out + 1)]
    if min(abs(z - floor_t) for z in zo) > .1:
        zo = sorted(zo + [floor_t])
    prof += [(r_out(z), z) for z in zo]
    n_bead0 = len(prof)
    nb = 20
    prof += [(r_c + b * math.cos(a0 + (a1 - a0) * k / nb), z_c + b * math.sin(a0 + (a1 - a0) * k / nb)) for k in range(nb + 1)]
    n_bead1 = len(prof)
    fr = .2
    z_in_top = z_c + b * math.sin(a1) - .2
    z_in_bot = floor_t + fr
    ri = lambda z: r_out(z) - wall
    n_in = 16
    prof += [(ri(z_in_top - (z_in_top - z_in_bot) * k / n_in), z_in_top - (z_in_top - z_in_bot) * k / n_in) for k in range(n_in + 1)]
    rf = ri(z_in_bot)
    prof += [(rf - fr + fr * math.cos(-math.pi / 2 * k / 6), floor_t + fr + fr * math.sin(-math.pi / 2 * k / 6)) for k in range(1, 7)]
    prof += [((rf - fr) * .5, floor_t), (0, floor_t)]

    ob = lathe(o, part, prof, "glass", seg)
    use_material(ob, M["face"])
    _film_segments(ob, prof, seg, M["edge"], lambda k, a, c: n_bead0 - 1 <= k < n_bead1)
    _film_segments(ob, prof, seg, M["base"], lambda k, a, c: 4 <= k < n_bead0 - 1 and max(a[1], c[1]) <= floor_t + 1e-6)
    g, men = .04, .1
    top = floor_t + (H - floor_t) * fill
    if fill > 0 and top - floor_t > .15 and top - men <= z_in_bot + .1:
        wp = [(0, floor_t + g), (rf - fr, floor_t + g), (rf - fr, top), (0, top)]
        use_material(lathe(o, part + "_water", wp, "water_clear", seg), M["water"])
    elif fill > 0 and top - floor_t > .15:
        wp = [(0, floor_t + g), ((rf - fr) * .5, floor_t + g)]
        wp += [(rf - fr + (fr - g) * math.cos(-math.pi / 2 + math.pi / 2 * k / 6), floor_t + fr + (fr - g) * math.sin(-math.pi / 2 + math.pi / 2 * k / 6)) for k in range(7)]
        zs = [z_in_bot + (top - men - z_in_bot) * k / 8 for k in range(1, 9)]
        wp += [(ri(z) - g, z) for z in zs]
        wp += [(ri(top) - g - .02, top + men * .4), (ri(top) - .12, top + .02), (ri(top) - .35, top), (0, top)]
        w = use_material(lathe(o, part + "_water", wp, "water_clear", seg), M["water"])
        # waterline: the last 1 mm of the water wall and the meniscus ring (not the flat centre)
        n = len(wp)
        _film_segments(w, wp, seg, M["line"], lambda k, a, c: n - 5 <= k < n - 2)
    return H


def glass(p):
    o = root("tableware_glass")
    if p["style"] != "wine":
        # r23: _r16 body with the approved bathroom-glass recipe (_r23_tumbler / _r23_glass_mats).
        R, H = GLASS_SIZES[p["style"]]
        _r23_tumbler(o, "glass", R * p["scale"], H * p["scale"], p["wall_mm"] / 10, p["fill"])
    else:
        build_glass(o, "glass", p["style"], p["scale"], p["wall_mm"], p["fill"], hero=True)
    set_dynamic(o, decor=decor_meta(o, "tableware", "round", "surface", groups=0, base_part="glass"))
    return o


def teapot_set(p):
    o = root("tableware_teapot_set")
    cer = p["ceramic"]
    tray = p["tray"] != "none"
    z0 = 0.0
    if tray:
        # round tray: shallow turned dish with a raised rim
        prof, _ = dish_profile(19, .86, 2.2, .5, .7, .3, 10)
        lathe(o, "tray", prof, p["tray"], 96)
        z0 = .3 + .5
    s = p["scale"]
    Rb, Hb = 7.5 * s, 11.0 * s
    body = _spline([(Rb * .62, 0), (Rb * .92, Hb * .18), (Rb, Hb * .45), (Rb * .82, Hb * .82), (Rb * .58, Hb)], 24)
    _offset(glazed(o, "teapot", vessel_profile(body, .45, .6, .25, .7), cer, 64), -3.0, 2.5, z0)
    # lid with knob
    lid_prof = [(0, Hb + .5 * s), (Rb * .52, Hb + .05), (Rb * .52, Hb - .3), (Rb * .6, Hb - .3), (Rb * .6, Hb + .15),
                (Rb * .35, Hb + .8 * s), (.9 * s, Hb + 1.1 * s), (1.0 * s, Hb + 1.6 * s), (.6 * s, Hb + 1.9 * s), (0, Hb + 1.95 * s)]
    _offset(lathe(o, "teapot_lid", lid_prof, cer, 48), -3.0, 2.5, z0)
    SV, SF, SM = [], [], []
    # spout: tapering S-curve from the lower body towards +X
    sp = [Vector((Rb * .85, 0, Hb * .3)), Vector((Rb + 2.0 * s, 0, Hb * .42)), Vector((Rb + 3.6 * s, 0, Hb * .66)), Vector((Rb + 4.6 * s, 0, Hb * .9)), Vector((Rb + 5.3 * s, 0, Hb * 1.0))]
    add_sweep(SV, SF, SM, 0, sp, [1.3 * s, 1.0 * s, .75 * s, .55 * s, .5 * s], 14)
    # handle: loop on -X
    hp = []
    for k in range(15):
        a = math.pi / 2 + math.pi * k / 14
        hp.append(Vector((-Rb * .9 + 3.4 * s * math.cos(a) * 1.05, 0, Hb * .52 + Hb * .3 * math.sin(a))))
    add_sweep(SV, SF, SM, 0, hp, [.5 * s] * len(hp), 10)
    _offset(mesh_object(o, "teapot_spout_handle", SV, SF, [cer]), -3.0, 2.5, z0)
    # two cups (handle-less tea bowls or handled cups)
    for k, (cx, cy) in enumerate(((8.5, -6.5), (-7.5, -9.0))):
        cR, cH = 4.0 * s, 5.5 * s
        name = "cup_%d" % k
        if p["cups"] == "handled":
            cup_with_handle(o, name, cR, cH, cer, cx, cy, z0, yaw=-.6 if k == 0 else .5)
        else:
            outer = _spline([(cR * .55, 0), (cR * .8, cH * .2), (cR * .97, cH * .6), (cR, cH)], 14)
            _offset(glazed(o, name, vessel_profile(outer, .3, .45, .2, .4), cer, 48), cx, cy, z0)
    set_dynamic(o, decor=decor_meta(o, "tableware", "round" if tray else "rect", "surface", groups=1))
    return o


def install(register):
    rules = [{"relation": "on_top", "description": "On a dining table support_surface, one per seat: plate centre 22-26 cm in from the table edge in front of the chair, -Y towards the diner; settings >= 60 cm apart centre to centre; table settings are NOT counted as decor groups (metadata.decor.groups = 0)",
              "room_functions": ["dining", "living", "multi_use"]}]
    pp = {"plate_diameter": number("plate_diameter", 27, 24, 30, "Dinner plate diameter (real plates 26-28)"),
          "bowl": choice("on", ["on", "off"], "Soup / salad bowl stacked on the plate"),
          "bowl_diameter": number("bowl_diameter", 15, 12, 19, "Bowl rim diameter"),
          "napkin": choice("left", ["left", "on_plate", "none"], "Folded napkin under the fork (left), on the plate, or none"),
          "glass": choice("tumbler", ["tumbler", "wine", "none"], "Glass at the top right of the plate"),
          "ceramic": choice("ceramic", CERAMICS, "Glazed stoneware colour (cream / sage / charcoal) or terracotta"),
          "cutlery": choice("stainless", METALS, "Cutlery finish"),
          "napkin_fabric": choice("linen_oat", NAPKINS, "Napkin fabric")}
    register("tableware", "place_setting", place_setting, pp,
             {"bbox_cm": {"min": [-26.82, -13.73, 0], "max": [22.6, 20.5, 9.5], "size": [49.42, 34.23, 9.5]}, "mount": "surface",
              "clearance_cm": {"front": 35}, "support_surfaces": [], "role": "decor",
              "description": "One place setting as a single item: dinner plate, bowl, folded napkin with fork, knife (edge to the plate), spoon and a water glass. Origin = plate centre; diner on -Y.",
              "decor": {"category": "tableware", "footprint_cm": [59, 35], "footprint_area_cm2": 2065, "footprint_shape": "rect", "groups": 0, "host_surface": "surface", "canopy_cm": [59, 35]}},
             rules, catalog_label_params=["plate_diameter", "glass", "ceramic"])

    gp = {"style": choice("tumbler", list(GLASS_SIZES), "tumbler 7.5x9.5 cm, highball 6.8x14.5 cm, stemmed wine glass 8.6x20 cm"),
          "scale": dict(number("scale", 1.0, .8, 1.25, "Uniform size factor on the style's real size"), unit="unitless"),
          "wall_mm": dict(number("wall_mm", 2.5, 2, 5, "Glass wall thickness in millimetres"), unit="unitless"),
          "fill": dict(number("fill", .6, 0, .85, "Water level as a fraction of the inner height (0 = empty)"), unit="unitless")}
    register("tableware", "glass", glass, gp,
             {"bbox_cm": {"min": [-3.75, -3.75, 0], "max": [3.75, 3.75, 9.5], "size": [7.5, 7.5, 9.5]}, "mount": "surface",
              "clearance_cm": {"top": 5}, "support_surfaces": [], "role": "decor",
              "description": "Clear drinking glass with a real 2-5 mm wall, heavy base and optional water (waterline).",
              "decor": {"category": "tableware", "footprint_cm": [7.5, 7.5], "footprint_area_cm2": 44.2, "footprint_shape": "round", "groups": 0, "host_surface": "surface", "canopy_cm": [7.5, 7.5]}},
             [{"relation": "on_top", "description": "Top right of a place setting (above the knife tip), or on a coffee / side table >= 5 cm from the edge; not counted as a decor group",
               "room_functions": ["dining", "living", "bedroom", "multi_use"]}],
             catalog_label_params=["style", "wall_mm", "fill"])

    tp = {"scale": dict(number("scale", 1.0, .8, 1.2, "Size factor (teapot ~0.9 l at 1.0)"), unit="unitless"),
          "ceramic": choice("ceramic_sage", CERAMICS, "Glaze colour"),
          "cups": choice("handled", ["handled", "bowls"], "Handled tea cups or handle-less tea bowls"),
          "tray": choice("oak", ["oak", "walnut", "brass", "none"], "Round tray under the set")}
    register("tableware", "teapot_set", teapot_set, tp,
             {"bbox_cm": {"min": [-19, -19, 0], "max": [19, 19, 15], "size": [38, 38, 15]}, "mount": "surface",
              "clearance_cm": {"top": 15}, "support_surfaces": [], "role": "decor",
              "description": "Teapot (body, lid with knob, spout, loop handle) and two cups on a round tray.",
              "decor": {"category": "tableware", "footprint_cm": [38, 38], "footprint_area_cm2": 1134, "footprint_shape": "round", "groups": 1, "host_surface": "surface", "canopy_cm": [38, 38]}},
             [{"relation": "on_top", "description": "Centre of a coffee table or on a sideboard / dining table; a tray with its tea set = one decor group",
               "room_functions": ["living", "dining", "multi_use"]}],
             catalog_label_params=["scale", "cups", "tray"])
