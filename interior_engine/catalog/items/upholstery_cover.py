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
2026-11-19 r19: scroll fronts are one piece with the arms (no proud plates); back front welt
starts where it leaves the arm roll; full-size back cushion; loose flared dressmaker skirt with
soft folds and a free hem; seat tucked short of the arms; slubbed matte linen (see _fabric()).
Front = -Y, x centred, floor z = 0.
"""
import math
from interior_engine.catalog.modeling import root, cube, soft, line, tapered_leg, cylinder
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.tableware import material_variant, use_material

WEAVE = {"linen_oat": ("#957D5D", "#DCCBAE"), "sofa_fabric": ("#66775D", "#A0AF93"),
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
    """Form-local slipcover cloth (r19; r17 read as flat mottled suede): a coarser (x0.6) thread
    pitch, a contrastier ramp, slub streaks along warp and weft (anisotropic noise, the irregular
    thick threads that make linen read as linen, not a check grid), only a faint heather, the slubs
    embossed in the bump, and a matte dry hand (high roughness, almost no sheen, low specular)."""
    import bpy
    key = "slipcover_r19_" + textile
    fresh = bpy.data.materials.get("Interior/" + key) is None
    m = material_variant(textile, key, ramp=WEAVE.get(textile), rough=.9, bump_strength=.85)
    if fresh:
        nt = m.node_tree
        p = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if p is not None:
            p.inputs["Sheen Weight"].default_value = .04
            p.inputs["Specular IOR Level"].default_value = .3
        for n in nt.nodes:
            if n.type == "TEX_WAVE":
                n.inputs["Scale"].default_value *= .6
        ramp = next((n for n in nt.nodes if n.type == "VALTORGB"), None)
        warp = next((n for n in nt.nodes if n.type == "TEX_NOISE"), None)
        bump = next((n for n in nt.nodes if n.type == "BUMP"), None)
        if ramp is not None:
            ramp.color_ramp.elements[0].position = .12
            ramp.color_ramp.elements[-1].position = .6
        if ramp is not None and warp is not None and ramp.inputs["Fac"].is_linked and warp.inputs["Vector"].is_linked:
            weave = ramp.inputs["Fac"].links[0].from_socket
            vec = warp.inputs["Vector"].links[0].from_socket

            def slub(stretch, scale=1.0, lo=.42, hi=.68):
                vm = nt.nodes.new("ShaderNodeVectorMath")
                vm.operation = "MULTIPLY"
                vm.inputs[1].default_value = stretch
                nt.links.new(vec, vm.inputs[0])
                nz = nt.nodes.new("ShaderNodeTexNoise")
                nz.inputs["Scale"].default_value = scale
                nz.inputs["Detail"].default_value = 3.0
                nz.inputs["Roughness"].default_value = .5
                nt.links.new(vm.outputs["Vector"], nz.inputs["Vector"])
                mr = nt.nodes.new("ShaderNodeMapRange")
                mr.clamp = True
                mr.inputs["From Min"].default_value = lo
                mr.inputs["From Max"].default_value = hi
                nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
                return mr.outputs["Result"]

            def mix(a, b, f):
                mx = nt.nodes.new("ShaderNodeMixRGB")
                mx.blend_type = "MIX"
                mx.inputs[0].default_value = f
                nt.links.new(a, mx.inputs[1])
                nt.links.new(b, mx.inputs[2])
                return mx.outputs["Color"]

            weft = slub((28.0, 380.0, 380.0))       # ~3.5 cm long, ~2.5 mm wide streaks along X
            warp_s = slub((380.0, 28.0, 380.0))     # same along Y (and Z through X-stretch)
            heather = slub((7.0, 7.0, 7.0), 1.0, .3, .7)
            cloth = mix(mix(weave, weft, .34), warp_s, .22)
            nt.links.new(mix(cloth, heather, .1), ramp.inputs["Fac"])
            if bump is not None:
                nt.links.new(cloth, bump.inputs["Height"])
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


def _skirt(o, part, along, fixed, out, a0, a1, z0, z1, flare, amp, folds, mat, t_cm=.6):
    """Loose dressmaker skirt panel (r19): a cloth sheet t_cm thick hanging from z1 (tucked into
    the body) to a free hem at z0. Its top lies in the plane `fixed` on the axis across `along`;
    toward the hem it flares out by `flare` (direction `out` = +1/-1) and falls into `folds` soft
    outward folds of depth up to `amp` that die out at the panel ends (corner kick pleats)."""
    import bpy, bmesh
    from interior_engine.catalog.modeling import attach
    nu, nv = folds * 8, 8
    verts = []
    for j in range(nv + 1):
        s = j / nv
        for i in range(nu + 1):
            t = i / nu
            u = a0 + (a1 - a0) * t
            fold = .5 - .5 * math.cos(2 * math.pi * folds * t)
            z = z1 - (z1 - z0) * s + .5 * s * s * fold          # fold crowns lift the hem a little
            q = fixed + out * (flare * s + amp * s ** 1.4 * fold)
            verts.append((u / 100, q / 100, z / 100) if along == "x" else (q / 100, u / 100, z / 100))
    row = nu + 1
    faces = [[j * row + i, j * row + i + 1, (j + 1) * row + i + 1, (j + 1) * row + i]
             for j in range(nv) for i in range(nu)]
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
    so = ob.modifiers.new("cloth_thickness", "SOLIDIFY")
    so.thickness = t_cm / 100
    so.offset = 0.0
    so.use_even_offset = True
    ob.modifiers.new("weighted_normals", "WEIGHTED_NORMAL")
    me.materials.append(mat)
    return ob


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
    # ---- rolled arms; the slipcover's scroll front is one piece with the arm (r19: the separate
    # proud front plates read as loose paddles), its seam welt half-buried in the front roundover
    # and running from skirt seam to skirt seam (open ends tuck at the skirt top)
    ra = 3.0
    ka = .29 * ra
    ya0, ya1 = -d / 2, yb + 7.0      # arm ends past the back's 5.5 cm front roundover
    sk_top, sk_hem = 18.0, 5.0       # loose skirt: tucked under the body at 18, free hem at 5
    for sign, side in ((-1, "left"), (1, "right")):
        prof = [(sign * x, z) for x, z in _arm_profile(xi, xo, zb, arm_top, 0.0, tp)]
        parts.append(_prism(o, side + "_fitted_arm_cover", prof, ya0, ya1, fab, ra))
        ring = _arm_profile(xi, xo, zb, arm_top, -ka, tp)
        zs = zb + 2.0                # runs down to the body hem, where the skirt emerges
        x_in = xi + ka
        x_out = xo - ka - tp * (1 - (zs - zb) / (arm_top - (xo - xi) / 2 - zb))
        path = [(x_out, zs)] + ring[2:] + [(x_in, zs)]   # up the outer side, over the roll, down
        welts.append(line(o, side + "_arm_front_welt", [(sign * x, ya0 + ka, z) for x, z in path], W, piping))
    # ---- outside back with rounded shoulders, welted front and rear edges
    rs, rb = 14.0, 5.5
    parts.append(_prism(o, "back_upper_fitted_panel", _back_profile(xb, zb, h, rs, 0.0, tp), yb, yr, fab, rb))
    k = .29 * rb
    rr = (xo - xi) / 2
    acx, acz = (xi + xo) / 2, arm_top - rr

    def welt_x(z):                                   # back side edge (welt line) at height z
        return xb - k - tp * (h - rs - z) / (h - rs - zb)

    # r19: the front welt starts where it emerges from the rolled arm top (it used to run on down
    # through the arm volume and show as a stray kinked line); its end is buried 0.3 cm in the arm.
    zf = arm_top
    for _ in range(30):
        dx = welt_x(zf) - acx
        zf = acz + math.sqrt(max(0.0, rr * rr - dx * dx)) - .3
    for tag, y, z0 in (("rear", yr - k, zb + 2.0), ("front", yb + k, zf)):
        t = tp * (h - rs - z0) / (h - rs - zb)      # follow the side taper at the welt's start height
        pts = _back_profile(xb, z0, h, rs, k, t)
        pts = pts[1:] + pts[:1]                      # open path: up the right side, over, down the left
        welts.append(line(o, "back_%s_welt" % tag, [(x, y, z) for x, z in pts], W, piping))
    # ---- loose dressmaker skirt all round: flares and falls into soft folds toward a free hem,
    # its top planes ~2 cm inside the body so it emerges from under the body's rounded hem edge and
    # its folds can be 1.3-1.5 cm deep within the 84 x 86 bbox; panels cross at the corners
    xs, ys = xb - tp - 1.9, d / 2 - 2.2
    parts.append(_skirt(o, "front_skirt", "x", -ys, -1, -(xs + .7), xs + .7, sk_hem, sk_top, .5, 1.3, 6, fab))
    parts.append(_skirt(o, "back_skirt", "x", ys, 1, -(xs + .7), xs + .7, sk_hem, sk_top, .5, 1.3, 6, fab))
    for sign, side in ((-1, "left"), (1, "right")):
        parts.append(_skirt(o, side + "_skirt", "y", sign * xs, sign, -(ys + .7), ys + .7, sk_hem, sk_top, .6, 1.5, 6, fab))
    # hidden header behind the front skirt between the arms (closes the recess above the hem)
    parts.append(cube(o, "front_skirt_header", (2 * (xi + 1.0), by0 + 1.0 - (-ys + .1), sk_top + 1.0 - zb),
                      (0, (by0 + 1.0 + (-ys + .1)) / 2, (zb + sk_top + 1.0) / 2), textile, 0))
    # ---- bullnose-front seat cushion between the arms (overhangs the recessed apron); it stops
    # 0.7 cm short of each arm so the cover reads tucked down into the seat/arm crevice
    f, bk = -d / 2 + 1.0, yb + .5
    seat = ([(bk, deck), (f + 3.0, deck)] + _arc(f + 3.0, deck + 3.0, 3.0, 270, 180, 6)[1:]
            + _arc(f + 5.5, deck + seat_t - 5.5, 5.5, 180, 90, 9) + [(bk, deck + seat_t)])
    parts.append(_prism(o, "seat_fitted_cushion", seat, -(xi - .7), xi - .7, fab, 2.5, axis="x"))
    # ---- loose back cushion, raked 10 deg, resting on the seat cushion against the back; r19 full
    # back cushion (52 x 36 x 15 cm, top ~6 cm under the back crest) instead of a lumbar pillow
    th = math.radians(10)
    c, s = math.cos(th), math.sin(th)
    hx, ht, hh = xi - .4, 7.5, 18.0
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
