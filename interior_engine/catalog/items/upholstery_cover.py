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

WEAVE = {"linen_oat": ("#A58E6D", "#D4C3A5"), "sofa_fabric": ("#66775D", "#A0AF93"),
         "fabric_clay": ("#925845", "#C38B70")}
WELT = 4.5          # piping radius, mm
WELT_TONE = {"fabric_clay": ("#5E4637", "#7A604E"), "linen_oat": ("#BBA684", "#D2C2A3")}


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
    """Form-local slipcover cloth (r17): the base cloth's own fine thread pitch (the r15 x0.25
    coarse pitch read as a visible houndstooth grid), a low-contrast ramp, a softer bump and a
    low-frequency heathered tone mixed into the ramp so the cover reads as woven upholstery cloth,
    not as one flat colour or a printed check."""
    import bpy
    key = "slipcover_r17_" + textile
    fresh = bpy.data.materials.get("Interior/" + key) is None
    m = material_variant(textile, key, ramp=WEAVE.get(textile), bump_strength=.6)
    if fresh:
        nt = m.node_tree
        ramp = next((n for n in nt.nodes if n.type == "VALTORGB"), None)
        warp = next((n for n in nt.nodes if n.type == "TEX_NOISE"), None)
        if ramp is not None:
            ramp.color_ramp.elements[0].position = .14
            ramp.color_ramp.elements[-1].position = .72
        if ramp is not None and warp is not None and ramp.inputs["Fac"].is_linked and warp.inputs["Vector"].is_linked:
            weave = ramp.inputs["Fac"].links[0].from_socket
            heather = nt.nodes.new("ShaderNodeTexNoise")
            heather.inputs["Scale"].default_value = 22.0
            heather.inputs["Detail"].default_value = 8.0
            heather.inputs["Roughness"].default_value = .6
            nt.links.new(warp.inputs["Vector"].links[0].from_socket, heather.inputs["Vector"])
            mix = nt.nodes.new("ShaderNodeMixRGB")
            mix.blend_type = "MIX"
            mix.inputs[0].default_value = .38
            nt.links.new(weave, mix.inputs[1])
            nt.links.new(heather.outputs["Fac"], mix.inputs[2])
            nt.links.new(mix.outputs["Color"], ramp.inputs["Fac"])
    return m


def _welt_material(piping):
    """Tonal welt cord (r17): the piping choice stays visible but is muted toward a tailored tone
    (clay -> deep cocoa-taupe, oat -> self-tone oat) instead of a bright salmon outline."""
    return material_variant(piping, "slipcover_welt_r17_" + piping, ramp=WELT_TONE.get(piping), bump_strength=.25)


def _prism(o, part, prof, y0, y1, mat, round_cm, axis="y"):
    """Convex profile (cm, closed, no repeated point) extruded from y0 to y1; every cap edge and
    90-degree long edge is rounded by round_cm (arc facets stay below the 30 deg bevel limit).
    axis "y": prof is (x, z); axis "x": prof is (y, z) and y0/y1 are the x limits."""
    import bpy, bmesh
    from interior_engine.catalog.modeling import attach
    n = len(prof)
    if axis == "x":
        verts = [(y0 / 100, u / 100, z / 100) for u, z in prof] + [(y1 / 100, u / 100, z / 100) for u, z in prof]
    else:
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


def _arm_profile(xi, xo, zb, ztop, grow=0.0, taper=0.0):
    """Right-arm front-view outline: straight inner side, outer side tapering in by `taper` toward
    the hem, under a full rolled top."""
    r = (xo - xi) / 2
    cx, cz = (xi + xo) / 2, ztop - r
    return [(xi - grow, zb), (xo - taper + grow, zb)] + _arc(cx, cz, r + grow, 0, 180, 18)


def _back_profile(xb, zb, h, rs, inset=0.0, taper=0.0):
    """Front-view outline of the outside back with rounded shoulders of radius rs; the sides taper
    in by `taper` toward the hem."""
    return ([(-xb + taper + inset, zb), (xb - taper - inset, zb)] + _arc(xb - rs, h - rs, rs - inset, 0, 90, 10)
            + _arc(-xb + rs, h - rs, rs - inset, 90, 180, 10))


def armchair(p):
    # 2026-11-19 repair r17 (review: chunky skirt/plinth wider than the body with a pink welt read as
    # a box on a base and hid the legs; salmon piping garish on every seam; blocky slab arms and a
    # flat front cushion band, shallow seat; weave read as a small repeating check grid).
    # - no proud skirt band: the arms, outside back and front apron all run down to one tailored hem
    #   13 cm off the floor, on four tapered walnut legs that are clearly visible;
    # - welts only on the arm scroll fronts, the back edges and the back cushion, in a muted tonal
    #   cord (the piping choice still sets its tone), thinner (3.5 mm);
    # - rolled arms whose outer side tapers in 1.5 cm toward the hem, outside back tapering to match;
    #   a bullnose-front seat cushion overhanging a recessed front apron by ~2.5 cm; slimmer back
    #   (15 cm) and back cushion for a deeper visible seat;
    # - fine native thread pitch, low-contrast heathered weave.  Bbox unchanged (84 x 86 x 91).
    o = root("upholstery_cover_armchair")
    w, d, h = p["width"], p["depth"], p["height"]
    textile, piping = p["textile"], p["piping"]
    fab = _fabric(textile)
    welt_mat = _welt_material(piping)
    parts, welts = [], []
    W = 3.5                          # welt radius, mm
    hem = 13.0                       # tailored hem height; legs show below
    zb = hem
    deck = h * .40                   # seat deck under the cushion
    seat_t = 13.0
    arm_top = h * .68
    xb = w / 2                       # side face of the outside back = overall half width
    xo = xb - .4                     # outer face of the arms (back wraps .4 proud; scroll plate +.3)
    xi = min(26.0, xo - 14.0)        # inner face of the arms
    tp = 1.5                         # side taper toward the hem
    yr = d / 2                       # rear face of the outside back
    bt = 15.0
    yb = yr - bt                     # front face of the back body
    yp0 = -d / 2 + W / 10            # arm scroll panel front: its welt reaches exactly -d/2
    # ---- legs
    lh = hem + 1.5
    for i, sx in enumerate((-1, 1)):
        for j, sy in enumerate((-1, 1)):
            tapered_leg(o, "bun_foot_%d_%d" % (i, j), 4.0, 2.6, lh,
                        (sx * (w / 2 - 6.5), sy * (d / 2 - 6.5), lh / 2), "walnut", 16)
    # ---- recessed front apron / seat deck between the arms
    by0, by1 = -d / 2 + 3.5, yb + 5.0
    parts.append(soft(o, "fitted_base_cover", (2 * (xi + 1.0), by1 - by0, deck + .5 - zb),
                      (0, (by0 + by1) / 2, (zb + deck + .5) / 2), textile, 1.5))
    # ---- rolled arms with welted scroll front panels
    ya0, ya1 = yp0 + 1.0, yb + 7.0   # arm ends past the back's 5.5 cm front roundover
    for sign, side in ((-1, "left"), (1, "right")):
        prof = [(sign * x, z) for x, z in _arm_profile(xi, xo, zb, arm_top, 0.0, tp)]
        parts.append(_prism(o, side + "_fitted_arm_cover", prof, ya0, ya1, fab, 3.0))
        plate = [(sign * x, z) for x, z in _arm_profile(xi, xo, zb + .4, arm_top, .3, tp)]
        parts.append(_prism(o, side + "_arm_front_panel", plate, yp0, yp0 + 1.4, fab, .6))
        loop = [(sign * x, yp0, z) for x, z in _arm_profile(xi, xo, zb + 1.6, arm_top, -.7, tp)]
        welts.append(line(o, side + "_arm_front_welt", loop + [loop[0]], W, piping))
    # ---- outside back with rounded shoulders, welted front and rear edges
    rs, rb = 14.0, 5.5
    parts.append(_prism(o, "back_upper_fitted_panel", _back_profile(xb, zb, h, rs, 0.0, tp), yb, yr, fab, rb))
    k = .29 * rb
    for tag, y, z0 in (("rear", yr - k, zb + 6.0), ("front", yb + k, arm_top - 10.0)):
        t = tp * (h - rs - z0) / (h - rs - zb)      # follow the side taper at the welt's start height
        pts = _back_profile(xb, z0, h, rs, k, t)
        pts = pts[1:] + pts[:1]                      # open path: up the right side, over, down the left
        welts.append(line(o, "back_%s_welt" % tag, [(x, y, z) for x, z in pts], W, piping))
    # ---- bullnose-front seat cushion between the arms (overhangs the recessed apron)
    f, bk = -d / 2 + 1.0, yb + .5
    seat = ([(bk, deck), (f + 3.0, deck)] + _arc(f + 3.0, deck + 3.0, 3.0, 270, 180, 6)[1:]
            + _arc(f + 5.5, deck + seat_t - 5.5, 5.5, 180, 90, 9) + [(bk, deck + seat_t)])
    parts.append(_prism(o, "seat_fitted_cushion", seat, -(xi + .2), xi + .2, fab, 2.5, axis="x"))
    # ---- loose back cushion, raked 10 deg, resting on the seat cushion against the back
    th = math.radians(10)
    c, s = math.cos(th), math.sin(th)
    hx, ht, hh = xi + .2, 6.5, 15.5
    cy = yb + 1.5 - ht * c - hh * s
    cz = deck + seat_t - .8 + ht * s + hh * c
    cush = soft(o, "back_loose_cushion", (2 * hx, 2 * ht, 2 * hh), (0, cy, cz), textile, 4.3)
    cush.rotation_euler[0] = -th
    parts.append(cush)
    kb = .29 * 4.3
    ring = _rrect((0, 0), hx - kb, hh - kb, .71 * 4.3, (0, 2), 0.0)
    ly = -ht + kb
    welts.append(line(o, "back_cushion_welt", [(x, cy + ly * c + z * s, cz - ly * s + z * c) for x, _, z in ring], W, piping))
    for ob in parts:
        use_material(ob, fab)
    for ob in welts:
        use_material(ob, welt_mat)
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
