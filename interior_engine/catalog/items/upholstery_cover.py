"""A fitted, freestanding slipcover on a conventional armchair.

2026-11-18 repair r11 (review: skirt was four loose slabs with gaps and an open slot at the back,
the back panel stopped short of seat and arms, seam piping stuck out as floating sticks, cushions
floated with mismatched sizes, flat colour, no legs). Rebuilt as one tailored body:
- one continuous covered base (all four sides closed) with a box skirt band at the hem and a
  welt round its top, standing on four short walnut bun feet that peek below the hem;
- two rolled arms and a full-width back that all sit ON the base deck and overlap each other at
  the rear corners (no gaps), each arm front framed by a welt panel seam;
- a seat cushion that fills the space between the arms and runs back to the backrest, and a
  loose back cushion resting on the seat cushion against the backrest;
- all piping is a closed welt loop lying on a flat cover face (half embedded), never a free rod;
- the textile is a Form-local variant of the chosen fabric with stronger weave contrast / bump.
2026-11-19 r15: arms and outside back run down into a dressmaker skirt (no exposed base box),
rolled arms with welted scroll fronts, rounded-shoulder back, welts on real boxing seams,
heathered hopsack-scale weave (see armchair()).
Front = -Y, x centred, floor z = 0.
"""
import math
from interior_engine.catalog.modeling import root, cube, soft, line, tapered_leg, cylinder
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.tableware import material_variant, use_material

WEAVE = {"linen_oat": ("#9A8466", "#DCCBAE"), "sofa_fabric": ("#5E6F56", "#A9B79C"),
         "fabric_clay": ("#8A503F", "#CC9577")}
WELT = 4.5          # piping radius, mm


def _rrect(c, hu, hv, r, axes, fixed, n=6):
    """Closed rounded rectangle (centre c=(u, v), half sizes hu, hv, corner radius r) in the plane
    spanned by world axes `axes` (e.g. (0, 1) = XY) at world coordinate `fixed` on the third axis.
    Last point repeats the first, so modeling.line() builds a welded cyclic welt."""
    r = min(r, hu * .9, hv * .9)
    pts = []
    for cu, cv, a0 in ((hu - r, hv - r, 0), (-(hu - r), hv - r, 90), (-(hu - r), -(hv - r), 180), (hu - r, -(hv - r), 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((c[0] + cu + r * math.cos(a), c[1] + cv + r * math.sin(a)))
    pts.append(pts[0])
    third = 3 - axes[0] - axes[1]
    out = []
    for u, v in pts:
        q = [0.0, 0.0, 0.0]; q[axes[0]] = u; q[axes[1]] = v; q[third] = fixed
        out.append(tuple(q))
    return out


def _fabric(textile):
    """Form-local coarse woven slipcover cloth (r15): hopsack-scale thread pitch (~6 mm, x0.25 of
    the base cloth), stronger contrast ramp, full bump, plus a low-frequency heathered tone mixed
    into the ramp so the cover is not one flat colour."""
    import bpy
    key = "slipcover_r15_" + textile
    fresh = bpy.data.materials.get("Interior/" + key) is None
    m = material_variant(textile, key, ramp=WEAVE.get(textile), bump_strength=1.0)
    if fresh:
        nt = m.node_tree
        for n in nt.nodes:
            if n.type == "TEX_WAVE":
                n.inputs["Scale"].default_value *= .25
        ramp = next((n for n in nt.nodes if n.type == "VALTORGB"), None)
        warp = next((n for n in nt.nodes if n.type == "TEX_NOISE"), None)
        if ramp is not None and warp is not None and ramp.inputs["Fac"].is_linked and warp.inputs["Vector"].is_linked:
            weave = ramp.inputs["Fac"].links[0].from_socket
            heather = nt.nodes.new("ShaderNodeTexNoise")
            heather.inputs["Scale"].default_value = 7.0
            heather.inputs["Detail"].default_value = 6.0
            heather.inputs["Roughness"].default_value = .62
            nt.links.new(warp.inputs["Vector"].links[0].from_socket, heather.inputs["Vector"])
            mix = nt.nodes.new("ShaderNodeMixRGB")
            mix.blend_type = "MIX"
            mix.inputs[0].default_value = .3
            nt.links.new(weave, mix.inputs[1])
            nt.links.new(heather.outputs["Fac"], mix.inputs[2])
            nt.links.new(mix.outputs["Color"], ramp.inputs["Fac"])
    return m


def _prism(o, part, prof, y0, y1, mat, round_cm):
    """Convex XZ profile (cm, closed, no repeated point) extruded from y0 to y1; every cap edge and
    90-degree long edge is rounded by round_cm (arc facets stay below the 30 deg bevel limit)."""
    import bpy, bmesh
    from interior_engine.catalog.modeling import attach
    n = len(prof)
    verts = [(x / 100, y0 / 100, z / 100) for x, z in prof] + [(x / 100, y1 / 100, z / 100) for x, z in prof]
    faces = [list(range(n)), [n + i for i in range(n)]]
    faces += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    me = bpy.data.meshes.new(part)
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new(part, me)
    bpy.context.collection.objects.link(ob)
    attach(ob, o, part)
    b = ob.modifiers.new("soft_corner_seams", "BEVEL")
    b.width = round_cm / 100
    b.segments = 6
    b.limit_method = "ANGLE"
    ob.modifiers.new("weighted_normals", "WEIGHTED_NORMAL")
    me.materials.append(mat)
    return ob


def _arc(cx, cz, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def _arm_profile(xi, xo, zb, ztop, grow=0.0):
    """Right-arm front-view outline: straight inner/outer sides under a full rolled top."""
    r = (xo - xi) / 2
    cx, cz = (xi + xo) / 2, ztop - r
    return [(xi - grow, zb), (xo + grow, zb)] + _arc(cx, cz, r + grow, 0, 180, 18)


def _back_profile(xb, zb, h, rs, inset=0.0):
    """Front-view outline of the outside back with rounded shoulders of radius rs."""
    return ([(-xb + inset, zb), (xb - inset, zb)] + _arc(xb - rs, h - rs, rs - inset, 0, 90, 10)
            + _arc(-xb + rs, h - rs, rs - inset, 90, 180, 10))


def armchair(p):
    # 2026-11-19 repair r15 (review: box skirt read as a plinth slab wider than the body with a hard
    # bottom lip and a notched corner; flat single-tone cloth with thin placeholder-like piping; tall
    # flat back slab with abrupt wing sides; short tubular arms sitting stiffly against it).
    # - the outside arms and the outside back run down into a 15 cm dressmaker skirt (hem 7 cm off
    #   the floor, walnut legs below), so no base box is exposed; the skirt is only 2-5 mm proud of
    #   the cover above it, with softly rounded corners and a welt on its top seam;
    # - each arm is one rolled-arm body (full-width rounded top, not a tube on a panel) with a proud
    #   scroll front panel outlined by a welt, as on a real slipcover;
    # - the back is one outside-back body with 14 cm rounded shoulders and a 5.5 cm pillowy edge,
    #   welted front and rear; the loose back cushion is raked 10 deg;
    # - box seat cushion welted on both boxing seams; back cushion welted round its front face;
    # - hopsack-scale weave with a heathered tone. Bbox unchanged (84 x 86 x 91 at defaults).
    o = root("upholstery_cover_armchair")
    w, d, h = p["width"], p["depth"], p["height"]
    textile, piping = p["textile"], p["piping"]
    fab = _fabric(textile)
    parts = []
    W = 5.0                          # welt radius, mm
    hem, sk_top = 7.0, 22.0          # skirt hem and top seam
    deck = h * .40                   # seat deck under the cushion
    seat_t = 13.0
    arm_top = h * .70
    SX, SY = w / 2 - .5, d / 2 - .5  # skirt half sizes; the skirt welt reaches exactly w/2, d/2
    xo = SX - .2                     # outer face of the arms
    xi = min(25.0, xo - 14.0)        # inner face of the arms
    xb = xo + .1                     # side face of the outside back (wraps .1 proud of the arm ends)
    yr = SY - .2                     # rear face of the outside back
    bt = 17.3
    yb = yr - bt                     # front face of the back body
    zb = hem + 2.0                   # arms/back start inside the skirt
    # ---- base, skirt, legs
    by0, by1 = -(SY - .5), yb + 5.0  # base ends inside the outside back (no corner poking out)
    parts.append(soft(o, "fitted_base_cover", (2 * (xo - .3), by1 - by0, deck - hem - 1.0),
                      (0, (by0 + by1) / 2, (hem + 1.0 + deck) / 2), textile, 1.5))
    parts.append(soft(o, "box_skirt_band", (2 * SX, 2 * SY, sk_top - hem), (0, 0, (hem + sk_top) / 2), textile, 1.0))
    line(o, "skirt_top_welt", _rrect((0, 0), SX, SY, 1.0, (0, 1), sk_top - .3), W, piping)
    for i, sx in enumerate((-1, 1)):
        for j, sy in enumerate((-1, 1)):
            tapered_leg(o, "bun_foot_%d_%d" % (i, j), 4.2, 3.0, hem + 1.5,
                        (sx * (w / 2 - 6.5), sy * (d / 2 - 6.5), (hem + 1.5) / 2), "walnut", 20)
    # ---- rolled arms with welted scroll front panels
    ya0, ya1 = -SY + 1.1, yb + 7.0   # arm ends past the back's 5.5 cm front roundover
    yp0, yp1 = -SY + .1, -SY + 1.5
    for sign, side in ((-1, "left"), (1, "right")):
        prof = [(sign * x, z) for x, z in _arm_profile(xi, xo, zb, arm_top)]
        parts.append(_prism(o, side + "_fitted_arm_cover", prof, ya0, ya1, fab, 3.0))
        plate = [(sign * x, z) for x, z in _arm_profile(xi, xo, sk_top, arm_top, .3)]
        parts.append(_prism(o, side + "_arm_front_panel", plate, yp0, yp1, fab, .6))
        loop = [(sign * x, yp0, z) for x, z in _arm_profile(xi, xo, sk_top + .9, arm_top, -.6)]
        line(o, side + "_arm_front_welt", loop + [loop[0]], W, piping)
    # ---- outside back with rounded shoulders, welted front and rear edges
    rs, rb = 14.0, 5.5
    parts.append(_prism(o, "back_upper_fitted_panel", _back_profile(xb, zb, h, rs), yb, yr, fab, rb))
    k = .29 * rb
    for tag, y, z0 in (("rear", yr - k, sk_top - .5), ("front", yb + k, arm_top - 4.0)):
        pts = _back_profile(xb, z0, h, rs, k)
        pts = pts[1:] + pts[:1]                      # open path: up the right side, over, down the left
        line(o, "back_%s_welt" % tag, [(x, y, z) for x, z in pts], W, piping)
    # ---- box seat cushion between the arms, welted on both boxing seams
    rc = 2.2
    sy0, sy1 = -SY + .3, yb + .5
    syc = (sy0 + sy1) / 2
    parts.append(soft(o, "seat_fitted_cushion", (2 * xi + .4, sy1 - sy0, seat_t), (0, syc, deck + seat_t / 2), textile, rc))
    kc = .29 * rc
    for tag, z in (("top", deck + seat_t - kc), ("bottom", deck + kc)):
        line(o, "seat_cushion_%s_welt" % tag, _rrect((0, syc), xi + .2 - kc, (sy1 - sy0) / 2 - kc, .71 * rc, (0, 1), z), W, piping)
    # ---- loose back cushion, raked 10 deg, resting on the seat cushion against the back
    th = math.radians(10)
    c, s = math.cos(th), math.sin(th)
    hx, ht, hh = xi + .2, 7.0, 15.5
    cy = yb + 1.5 - ht * c - hh * s
    cz = deck + seat_t - .8 + ht * s + hh * c
    cush = soft(o, "back_loose_cushion", (2 * hx, 2 * ht, 2 * hh), (0, cy, cz), textile, 4.0)
    cush.rotation_euler[0] = -th
    parts.append(cush)
    kb = .29 * 4.0
    ring = _rrect((0, 0), hx - kb, hh - kb, .71 * 4.0, (0, 2), 0.0)
    ly = -ht + kb
    line(o, "back_cushion_welt", [(x, cy + ly * c + z * s, cz - ly * s + z * c) for x, _, z in ring], W, piping)
    for ob in parts:
        use_material(ob, fab)
    return o


def install(register):
    params = {
        "width": number("width", 84, 72, 105, "Overall fitted armchair width in cm"),
        "depth": number("depth", 86, 70, 102, "Overall fitted cover depth in cm"),
        "height": number("height", 91, 76, 108, "Overall fitted cover height in cm"),
        "textile": choice("linen_oat", ("linen_oat", "fabric_clay", "sofa_fabric"), "Fitted woven fabric"),
        "piping": choice("fabric_clay", ("fabric_clay", "linen_oat"), "Visible sewn-edge piping"),
    }
    metadata = {
        "bbox_cm": {"min": [-42, -43, 0], "max": [42, 43, 91], "size": [84, 86, 91]},
        "mount": "floor", "role": "decor",
        "clearance_cm": {"front": 58, "behind": 8}, "support_surfaces": [],
        "description": "Self-generated upholstered armchair slipcover with fitted back, seat, separate draped arms, side/front/back skirts and seams; not load bearing."
    }
    register("upholstery_cover", "armchair", armchair, params, metadata,
             [{"relation": "floor", "description": "Represent textile wrapped on a pre-existing freestanding armchair. Not structurally load-bearing."}],
             catalog_label_params=["width", "depth", "height", "textile"])
