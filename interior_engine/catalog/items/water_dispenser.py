"""S1 slot 82: water_dispenser/floor, true distinct topology and authorized PBR slots.

Bottled-water cooler. Front = -Y, centred on x=y=0, floor at z=0. Inputs in cm.

2026-11-18 repair r11 (review: body was three stacked rounded boxes with seams and an offset
alcove block; the bottle a squat grey barrel with a white blob at the neck; taps tiny and deep in
a dark alcove; blank lower body and back):
- the cabinet is ONE welded shell mesh: a box with the dispensing pocket cut into its front
  (shared rim edges, no stacked blocks, no seams), rounded by one 15 mm bevel; glossy
  Form-local variant of the finish;
- a lower cabinet door with a grip line, a charcoal control strip with three indicator lights,
  side louvres and a rear condenser coil on rails and standoffs give real product detail;
- two readable taps project from the pocket back wall: stainless body, nozzle and a large
  red (hot) / blue (cold) paddle; the drip tray with a stainless grille sits on the pocket floor;
- the inverted 19 l bottle is a 5-gallon PET shape (long neck and shoulder, two grip ribs, dome)
  in alpha-blended clear blue-tinted plastic with tinted water, its capped neck sunk into a
  turned funnel collar on the cabinet top.
"""
import math
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.modeling import root, cube, cylinder, line
from interior_engine.catalog.items.lamp import lathe, _spline
from mathutils import Vector
from interior_engine.catalog.items._decor import mesh_object, add_sweep
from interior_engine.catalog.items.tableware import material_variant, use_material, clear_glass, clear_water
from interior_engine.catalog.items import _win_batch_74_83 as base


def pocket_box(x0, x1, y0, y1, z0, z1, px, pz0, pz1, pd):
    """Closed box [x0,x1]x[y0,y1]x[z0,z1] with a rectangular pocket |x|<=px, pz0<=z<=pz1 cut
    pd deep into its front face (y = y0). One manifold mesh, outward normals. Pure python."""
    yb = y0 + pd
    V = [(x0, y0, z0), (x1, y0, z0), (x1, y0, pz0), (px, y0, pz0), (-px, y0, pz0), (x0, y0, pz0),   # 0-5
         (x0, y0, pz1), (-px, y0, pz1), (px, y0, pz1), (x1, y0, pz1), (x1, y0, z1), (x0, y0, z1),     # 6-11
         (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1),                                      # 12-15
         (-px, yb, pz0), (px, yb, pz0), (px, yb, pz1), (-px, yb, pz1)]                                # 16-19
    A, B, C, D, E, Fv, G, H, I, J, K, L = range(12)
    A2, B2, K2, L2 = 12, 13, 14, 15
    e, dd, i, hh = 16, 17, 18, 19
    # faces whose outline has collinear vertices (front strips, sides) are split into explicit
    # triangles, so no triangulation can ever produce a zero-area sliver
    F = [(A, B, D), (B, C, D), (A, D, E), (A, E, Fv),          # front, below the pocket
         (H, I, K), (I, J, K), (H, K, L), (G, H, L),          # front, above the pocket
         (Fv, E, H, G), (D, C, J, I),    # front cheeks
         (A2, L2, K2, B2),               # back
         (A, A2, B2, B),                 # bottom
         (L, K, K2, L2),                 # top
         (A, Fv, A2), (Fv, G, A2), (G, L, L2), (G, L2, A2),    # left side
         (B2, K2, J), (K2, K, J), (B2, J, C), (B, B2, C),      # right side
         (E, D, dd, e),                  # pocket floor
         (H, hh, i, I),                  # pocket ceiling
         (E, e, hh, H), (D, I, i, dd),   # pocket side walls
         (e, dd, i, hh)]                 # pocket back
    return V, F


def generate(p):
    o = root("water_dispenser_floor")
    w, d, h, m = p["width"], p["depth"], p["height"], p["finish"]
    shell = material_variant(m, "dispenser_shell_" + m, rough=.28)
    # 2026-11-19 r13 (review: squat 27 cm bottle, ladder-like rack on the back, plain white box,
    # faint water): the cabinet is lowered so the bottle gets the real 18.9 l proportions (~27 cm
    # across, ~48 cm tall); a dark glass fascia carries the controls above the pocket, a
    # stainless frame trims the pocket mouth, the rear coil is a real wire-on-tube condenser
    # (serpentine tube with round U-bends and a comb of fine vertical wires) and the water is a
    # deeper blue.
    base_h = h - 48.0
    foot = 1.2
    zl, zu = base_h * .44, base_h * .80            # pocket floor / ceiling
    pd = 10.0                                       # pocket depth
    xs = w / 2 - .15                                # shell half width (louvres stand .1 proud)
    y0, y1 = -d / 2 + .3, d / 2 - 1.8               # shell front / back (door, coil in front / behind)
    px = w / 2 - 3.5
    yb = y0 + pd
    V, F = pocket_box(-xs, xs, y0, y1, foot, base_h, px, zl, zu, pd)
    body = mesh_object(o, "cabinet_shell", V, F, [m], bevel_mm=15)
    use_material(body, shell)
    for i, x in enumerate((-w / 2 + 4, w / 2 - 4)):
        for j, y in enumerate((-d / 2 + 4, d / 2 - 5)):
            cylinder(o, "foot_%d_%d" % (i, j), 1.8, foot + .3, (x, y, (foot + .3) / 2), "rubber_black", 24, 1.5)
    # lower cabinet door with a dark grip line
    dz0, dz1 = foot + 4.0, zl - 5.0
    use_material(cube(o, "cabinet_door", (w - 7, .2, dz1 - dz0), (0, -d / 2 + .2, (dz0 + dz1) / 2), m, 1.0, 2), shell)
    cube(o, "door_grip_line", (12, .1, 1.2), (0, -d / 2 + .05, dz1 - 3.0), "ceramic_charcoal", .3, 1)
    # pocket: dark back panel, drip tray with grille, two taps
    cube(o, "alcove_back_panel", (2 * px - 1.0, .4, zu - zl - 1.0), (0, yb - .2, (zl + zu) / 2), "ceramic_charcoal", 1.5, 2)
    tw = 2 * px - 1.6
    cube(o, "drip_tray", (tw, pd - 1.6, 1.8), (0, y0 + .8 + (pd - 1.6) / 2, zl + .9), "ceramic_charcoal", 4, 3)
    for j in range(9):
        cube(o, "drip_grille_rib_%d" % j, (.5, pd - 2.6, .35), (-tw / 2 + 1.2 + j * (tw - 2.4) / 8, y0 + .8 + (pd - 1.6) / 2, zl + 1.95), "stainless", .5, 2)
    for i, (x, cap) in enumerate(((-w * .2, "berry_red"), (w * .2, "fabric_ink"))):
        tz = zu - 6.5
        t = cylinder(o, "tap_body_%d" % i, 1.5, 5.0, (x, yb - .4 - 2.5, tz), "stainless", 32, 2)
        t.rotation_euler[0] = math.pi / 2
        cylinder(o, "tap_nozzle_%d" % i, .6, 2.6, (x, yb - 4.2, tz - 1.9), "stainless", 24, 1)
        # colour cap closes the tap front; the push paddle hangs from it, in front of the nozzle
        cylinder(o, "tap_colour_cap_%d" % i, 1.55, .6, (x, yb - 5.7, tz), cap, 32, 1.5).rotation_euler[0] = math.pi / 2
        cube(o, "tap_push_lever_%d" % i, (2.4, .8, 5.5), (x, yb - 6.4, tz - 1.55), cap, 3, 2)
    # dark glass control fascia over the head front, indicator lights on it
    cz = zu + (base_h - zu) * .5
    fh = base_h - zu - 4.0
    cube(o, "control_fascia", (w - 6.0, .25, fh), (0, -d / 2 + .175, zu + 2.0 + fh / 2), "glass_ceramic_black", 1.5, 2)
    for i, (x, mat) in enumerate(((-w * .14, "berry_red"), (0.0, "leaf_green"), (w * .14, "fabric_ink"))):
        led = cylinder(o, "indicator_light_%d" % i, .75, .1, (x, -d / 2 + .07, cz), mat, 24, .2)
        led.rotation_euler[0] = math.pi / 2
    # stainless trim frame round the pocket mouth
    fr = 1.0
    for nm, sz, c in (("top", (2 * px + 2 * fr, .3, fr), (0, zu + fr / 2)), ("bottom", (2 * px + 2 * fr, .3, fr), (0, zl - fr / 2)),
                      ("left", (fr, .3, zu - zl + .2), (-px - fr / 2, (zl + zu) / 2)), ("right", (fr, .29, zu - zl + .2), (px + fr / 2, (zl + zu) / 2))):
        cube(o, "pocket_trim_" + nm, sz, (c[0], y0 - .1, c[1]), "stainless", .4, 1)
    # side louvres
    for s in (-1, 1):
        for j in range(6):
            cube(o, "side_louvre_%d_%d" % (s, j), (.2, d * .4, .7), (s * (w / 2 - .15), d * .12, foot + 6 + j * 2.0), "ceramic_charcoal", .3, 1)
    # rear wire-on-tube condenser: serpentine tube with round U-bends, a comb of fine vertical
    # wires on its outer face, held on two brackets off the back panel
    yc = d / 2 - .6
    cx0, cx1 = -w * .3, w * .3
    cz0, cz1 = foot + 12.0, base_h - 14.0
    n = 12
    gap = (cz1 - cz0) / (n - 1)
    pts = []
    for k in range(n):
        z = cz0 + gap * k
        a, b = (cx0, cx1) if k % 2 == 0 else (cx1, cx0)
        pts += [Vector((a, yc, z)), Vector((b, yc, z))]
        if k < n - 1:
            sg = 1 if b > a else -1
            for q in range(1, 10):
                t = math.pi * q / 10
                pts.append(Vector((b + sg * gap / 2 * math.sin(t), yc, z + gap / 2 * (1 - math.cos(t)))))
    CV, CF, CM = [], [], []
    add_sweep(CV, CF, CM, 0, pts, [.35] * len(pts), 10)
    nw = int((cx1 - cx0) / 1.1)
    for k in range(nw + 1):
        x = cx0 + .4 + (cx1 - cx0 - .8) * k / nw
        add_sweep(CV, CF, CM, 0, [Vector((x, yc + .4, cz0 - 1.0)), Vector((x, yc + .4, cz1 + 1.0))], [.1, .1], 6)
    for zz in (cz0, cz1):                                  # tube ends run into the back panel
        add_sweep(CV, CF, CM, 0, [Vector((cx0, yc, zz)), Vector((cx0, y1 - .4, zz))], [.35, .35], 10)
    mesh_object(o, "rear_condenser_coil", CV, CF, ["metal_dark"])
    for s in (-1, 1):
        x = s * (w * .3 + gap / 2 + .5)                    # overlaps the U-bends by 3.5 mm
        cube(o, "coil_bracket_%d" % s, (1.0, (yc + .2) - (y1 - .2), cz1 - cz0 + 3.0), (x, ((yc + .2) + (y1 - .2)) / 2, (cz0 + cz1) / 2), "metal_dark", .5, 1)
    # funnel collar on the cabinet top
    col = [(3.4, base_h - .1), (8.5, base_h - .1), (8.5, base_h + 2.2), (8.2, base_h + 2.6), (7.6, base_h + 2.6),
           (3.4, base_h + 1.1), (3.4, base_h - .1)]
    lathe(o, "bottle_collar", col, "stainless", 64)
    # inverted 5-gallon PET bottle (neck down), capped neck sunk into the collar
    z0 = base_h + .3
    bh = h - z0
    R = min(w * .34, d * .34)
    nr = 2.9
    outer = _spline([(nr, 0), (nr, bh * .10), (nr * 1.25, bh * .13), (R * .72, bh * .22), (R * .97, bh * .32), (R, bh * .38),
                     (R, bh * .50), (R * .965, bh * .53), (R, bh * .56), (R, bh * .74), (R * .965, bh * .77), (R, bh * .80),
                     (R, bh * .88), (R * .92, bh * .96), (R * .55, bh * .995), (0.0, bh)], 72)
    prof = [(r, z0 + z) for r, z in outer]
    bottle = lathe(o, "water_bottle", prof, "glass", 64, .3)
    use_material(bottle, clear_glass("dispenser_bottle_pet_r13", "#86B3C8", .28, .05))
    cap = [(0, z0 - .2), (nr + .3, z0 - .2), (nr + .3, z0 + 2.4), (0, z0 + 2.4)]
    lathe(o, "bottle_neck_cap", cap, "fabric_ink", 32)
    lvl = bh * .70
    wprof = [(0.0, z0 + 2.5)] + [(max(.05, r - .4), z0 + z) for r, z in outer if 2.6 < z < lvl] + [(0.0, z0 + lvl)]
    if len(wprof) > 3:
        wprof.insert(-1, (wprof[-2][0], z0 + lvl))
        wat = lathe(o, "bottle_water", wprof, "water", 64)
        use_material(wat, clear_water("dispenser_water_r13", "#5F9FC6", .46))
    return base.metadata(o, w, d, h, None, parts={"water_bottle": "inverted PET shell with water", "hot_cold_taps": 2,
                                                  "drip_tray": "on the pocket floor", "fluid": "illustrative only"})


def install(register):
    w, d, h = 40, 42, 125
    params = {
        "width": number("width", w, round(w * .80, 1), round(w * 1.20, 1), "Physical overall width (cm)"),
        "depth": number("depth", d, round(d * .80, 1), round(d * 1.20, 1), "Physical front-to-rear depth (cm)"),
        "height": number("height", h, round(h * .82, 1), round(h * 1.18, 1), "Physical overall height (cm)"),
        "finish": choice("lacquer_cream", base.MATS, "Native PBR finish for exterior body")
    }
    metadata = {"bbox_cm": {"min": [-w / 2, -d / 2, 0], "max": [w / 2, d / 2, h], "size": [w, d, h]},
                "mount": "floor", "role": "appliances", "clearance_cm": {"front": 42, "side": 10, "behind": 15},
                "support_surfaces": [], "description": "water_dispenser/floor: independent physical subassemblies including functional geometry, true part names and assembly constraints. Illustrative only, no operating or safety certification."}
    register("water_dispenser", "floor", generate, params, metadata,
             [{"relation": "floor", "description": "Position and clearances must follow installation constraints; decorative model not a safety-certified device."}],
             catalog_label_params=["width", "depth", "height", "finish"])
