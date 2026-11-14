"""Table linen: fitted_drop (a cloth sized to a table top that falls over the edge) and runner.

Both are HOST items (mount: host, metadata.attach targets "table"): origin = centre of the table
top SURFACE (z=0 is the wood); the cloth lies on it (top face at z = thickness) and hangs to -Z
over the edge. Place the item at the table's support-surface centre; the layout engine sizes the
cloth from the table footprint (table_width / table_depth / shape) - see metadata.attach.

fitted_drop: one closed cloth shell (real ~3 mm thickness, underside follows a 1 cm rounded table
edge), a skirt with gravity folds whose amplitude grows toward the hem (seeded, continuous around
the table), deeper cascades at the corners of a rectangular cloth (the corners hang lower), a
rolled hem with a stitched ridge, optional gathered ruffle at the bottom.
runner: flat band lying along X over the centre of the table, hanging over both short ends,
optional knotted fringe. Approximate shapes (not a cloth simulation). Deterministic.
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import rng, mesh_object, add_sweep, decor_meta
from interior_engine.catalog.items._festive import strip, lathe_into, sphere_profile
from interior_engine.catalog.items._tabletop import contour, contour_lathe, flat_planar

FABRICS = ["linen", "linen_oat", "cotton_white", "sofa_fabric", "fabric_clay"]
T = .3          # cloth thickness (double-hemmed linen, cm)
R = .6          # cloth roll radius over the table edge (cm)
EASE = .4       # cloth outline sits this far outside the table edge (covers square corners)


def fitted_drop(p):
    o = root("tablecloth_fitted_drop")
    r = rng(p["seed"], 211)
    rnd = p["shape"] == "round"
    W = p["table_width"]; D = W if rnd else p["table_depth"]
    drop = p["drop"]; ruffle = p["edge"] == "ruffle"
    out, total = contour(W + 2 * EASE, D + 2 * EASE, (W / 2 + EASE) if rnd else 1.2, .8 if ruffle else 1.2)
    # skirt depth samples (z below the table top, both layers use the same list)
    m = max(8, int(drop / 2.2))
    zs = [-(R + (drop - R) * (j / m) ** 1.0) for j in range(1, m + 1)]
    sec = []
    sec.append((-R, 0))
    for k in range(1, 6):
        a = math.pi / 2 * k / 6
        sec.append((-R + R * math.sin(a), -R + R * math.cos(a)))
    sec.append((0, -R))
    sec += [(0, z) for z in zs]                                   # inner face going down
    sec += [(T * .5, -drop - T * .45)]                            # rolled hem
    outer = [(T, z) for z in reversed(zs)]
    # stitched hem ridge 2.5 cm above the hem (or at the ruffle seam)
    seam_z = -drop + (8.0 if ruffle else 2.5)
    outer = [(d + (.07 if abs(z - seam_z) < (drop - R) / m * .55 else 0), z) for d, z in outer]
    sec += outer + [(T, -R)]
    for k in range(1, 6):
        a = math.pi / 2 * (6 - k) / 6
        sec.append((-R + (R + T) * math.sin(a), -R + (R + T) * math.cos(a)))
    sec.append((-R, T))
    # folds: integer numbers of waves around the closed outline, seeded phases
    waves = []
    for wl, amp in ((26, .6), (14, .32), (41, .3)):
        n = max(3, round(total / wl)); waves.append((n, amp, r.uniform(0, 2 * math.pi)))
    if ruffle:
        nrf = max(12, round(total / 4.6))
    fold = p["fold"]
    # corner centres (arc length) of a rectangle: the cloth corners hang lower and fold deeper
    corners = []
    if not rnd:
        rc = 1.2; hx, hy = W / 2 + EASE - rc, D / 2 + EASE - rc; q = math.pi / 2 * rc
        s0 = hy
        corners = [s0 + q / 2, s0 + q + 2 * hx + q / 2, s0 + 2 * q + 2 * hx + 2 * hy + q / 2, s0 + 3 * q + 4 * hx + 2 * hy + q / 2]

    def cfac(sk):
        best = 0.0
        for c in corners:
            dd = min(abs(sk - c), total - abs(sk - c))
            best = max(best, math.exp(-(dd / max(6.0, drop * .9)) ** 2))
        return best

    cf = [cfac(sk) for _, _, sk in out]
    fval = [sum(a * math.sin(2 * math.pi * n * sk / total + ph) for n, a, ph in waves) for _, _, sk in out]

    def warp(k, i, q):
        z = q.z
        if z >= -R + 1e-6:
            return q
        u = min(1.0, (-z - R) / max(1.0, drop - R))
        nrm = out[k][1]
        disp = fold * u ** 1.4 * fval[k] * (1 + 1.1 * cf[k]) + fold * .9 * cf[k] * u ** 1.2
        zz = -R + (z + R) * (1 + .28 * cf[k])
        if ruffle:
            ur = max(0.0, (u * (drop - R) - (drop - R - 8.0)) / 8.0)
            if ur > 0:
                disp += ur ** .8 * (1.1 * math.sin(2 * math.pi * nrf * out[k][2] / total) + 1.6)
        return Vector((q.x + nrm.x * disp, q.y + nrm.y * disp, zz))

    V, F, FM = [], [], []
    contour_lathe(V, F, FM, 0, out, sec, warp=warp, ngon=True)
    flat_planar(mesh_object(o, "cloth", V, F, [p["fabric"]], FM))
    top = T
    set_dynamic(o, support_surfaces=[{"name": "cloth_top", "max_load_kg": 40, "surface_height_cm": top, "kind": "top",
                                      "size_cm": [round(W - 2 * R, 1), round(D - 2 * R, 1)], "center_cm": [0, 0, top]}],
                decor=decor_meta(o, "table_linen", "round" if rnd else "rect", "surface", 0))
    return o


RUN_R = 1.2      # runner roll radius over the table end (stiffer woven band than the cloth)
RUN_EASE = 1.0   # the hang stands this far off the table end so the roll clears the table edge


def runner(p):
    """2026-11-14 form-QA r2: the hanging ends are a real draped textile (curved roll over the
    table end, outward swing, deep soft gravity folds whose amplitude grows to the hem, a hem
    that dips and curls in at the corners instead of a planar sheet with sharp corners) and the
    knotted fringe is modelled as tassels: a knot bead at the hem and a bundle of three thick
    twisted strands per tassel (was a comb of 2 mm slivers)."""
    o = root("tablecloth_runner")
    L, wd, drop = p["table_length"], p["width"], p["drop"]
    hx = L / 2 + RUN_EASE
    rr = RUN_R + T / 2
    hanging_end = drop >= 1.5
    path = []
    if hanging_end:
        nh = 14
        for j in range(nh, 0, -1):
            path.append(Vector((-(hx + T / 2), 0, -RUN_R - (drop - RUN_R) * j / nh)))
        for k in range(0, 9):
            a = math.pi / 2 * (1 - k / 8)
            path.append(Vector((-hx + RUN_R - rr * math.sin(a), 0, -RUN_R + rr * math.cos(a))))
    else:
        path.append(Vector((-hx + 3 + RUN_EASE, 0, T / 2)))
    n = max(4, int(L / 6))
    x0 = path[-1].x
    x1 = -x0
    for k in range(1, n):
        path.append(Vector((x0 + (x1 - x0) * k / n, 0, T / 2)))
    path += [Vector((-q.x, 0, q.z)) for q in reversed(path[:len(path) - n + 1])]
    V, F, FM = [], [], []
    across = 28
    span = max(.1, drop - RUN_R)
    hem_pts = {-1: [], 1: []}
    for i, q in enumerate(path):
        hanging = q.z < -RUN_R
        u = min(1.0, max(0.0, (-q.z - RUN_R) / span)) if hanging else 0.0
        sgn = -1 if q.x < 0 else 1
        for j in range(across + 1):
            v = j / across - .5                      # -.5 .. .5 across the width
            y = wd * v
            # three soft folds of uneven depth (not symmetric between the two ends)
            fold = (math.sin(2 * math.pi * 1.5 * v + .9 * sgn) * .75 + math.sin(2 * math.pi * 2.5 * v + 1.8 + .6 * sgn) * .35
                    + .25 * math.cos(2 * math.pi * v))
            x = q.x + sgn * (u ** 1.5 * .09 * drop + u ** 1.2 * fold * (1.6 + .07 * drop))
            # the free hem: the cloth gathers into the folds (width contracts) and the outer
            # corners curl back toward the table end instead of standing as sharp planar corners
            edge = (2 * abs(v)) ** 4
            y = y * (1 - .07 * u ** 1.3)
            x -= sgn * edge * u ** 2.2 * 1.6
            z = q.z + u ** 1.3 * (.6 * math.sin(2 * math.pi * 1.2 * v + sgn) - .35 * math.cos(2 * math.pi * 2.1 * v)) \
                + edge * u ** 3 * 1.4
            if not hanging:
                z += .055 * math.sin(y * .19 + q.x * .07)
            V.append((x, y, z))
            if hanging_end and (i == 0 or i == len(path) - 1):
                hem_pts[sgn].append(Vector((x, y, z)))
    for i in range(len(path) - 1):
        for j in range(across):
            a = i * (across + 1) + j
            b = a + across + 1
            F.append((a, b, b + 1, a + 1)); FM.append(0)
    # hem stitch ridges along both long edges
    for sgn in (-1, 1):
        rid = [q + Vector((0, sgn * (wd / 2 - 1.2), T / 2 + .02)) if abs(q.z - T / 2) < 1e-6 else None for q in path]
        rid = [q for q in rid if q is not None]
        if len(rid) > 1:
            add_sweep(V, F, FM, 0, rid, [.05] * len(rid), 4)
    runner_obj = mesh_object(o, "runner", V, F, [p["fabric"]], FM)
    thickness = runner_obj.modifiers.new("woven_fabric_thickness", "SOLIDIFY")
    thickness.thickness = T / 100; thickness.offset = 0.0
    if p["end"] == "fringe":
        V, F, FM = [], [], []
        r = rng(7, 223)
        pitch = 1.7
        cnt = max(4, int((wd - 1.6) / pitch) + 1)
        for sgn in (-1, 1):
            e = path[0] if sgn < 0 else path[-1]
            for i in range(cnt):
                t = i / (cnt - 1)
                ln = 5.2 + r.uniform(-.5, .5)
                lean = r.uniform(-.25, .25)
                if hanging_end:
                    hp = hem_pts[sgn]
                    fpos = t * (len(hp) - 1); i0 = min(len(hp) - 2, int(fpos)); ff = fpos - i0
                    h0 = hp[i0].lerp(hp[i0 + 1], ff)
                    if abs(h0.y) > wd / 2 - .6:
                        h0 = Vector((h0.x, math.copysign(wd / 2 - .6, h0.y), h0.z))
                    knot = h0 + Vector((0, 0, -.55))
                    lathe_into(V, F, FM, 0, sphere_profile(.42, 6, 0), knot - Vector((0, 0, .42)), 10)
                    for k, (dy, dx) in enumerate(((-.2, .05), (.2, .05), (0, -.12))):
                        tw = .12 * math.sin(i * 1.7 + k * 2.1)
                        pts = [h0 + Vector((dx * .3, dy * .5, .15)),
                               knot + Vector((dx, dy * .6, -.25)),
                               knot + Vector((dx + sgn * .15 + tw, dy * .9 + lean * .4, -ln * .5)),
                               knot + Vector((dx + sgn * .3 + tw, dy * 1.3 + lean, -ln))]
                        add_sweep(V, F, FM, 0, pts, [.15, .15, .14, .13], 6)
                else:
                    y = -wd / 2 + .8 + (wd - 1.6) * t
                    base = Vector((e.x, y, T / 2))
                    knot = Vector((base.x + sgn * .7, y, .33))
                    ln = min(ln, 2.2)            # stays on the table top (ends 3 cm inside the edge)
                    lathe_into(V, F, FM, 0, sphere_profile(.3, 6, 0), knot - Vector((0, 0, .3)), 10)
                    for k, dy in enumerate((-.2, .2, 0)):
                        pts = [base + Vector((-sgn * .3, dy * .5, 0)), knot + Vector((0, dy * .6, 0)),
                               knot + Vector((sgn * ln * .5, dy * 1.1 + lean * .5, -.12)),
                               knot + Vector((sgn * ln, dy * 1.5 + lean, -.2))]
                        pts = [Vector((q.x, q.y, max(.14, q.z))) for q in pts]
                        add_sweep(V, F, FM, 0, pts, [.15, .15, .14, .13], 6)
        mesh_object(o, "fringe", V, F, [p["fabric"]], FM)
    set_dynamic(o, support_surfaces=[{"name": "runner_top", "max_load_kg": 20, "surface_height_cm": T, "kind": "top",
                                      "size_cm": [round(L - 2 * R, 1), round(wd, 1)], "center_cm": [0, 0, T]}],
                decor=decor_meta(o, "table_linen", "rect", "surface", 0))
    return o


def install(register):
    seed = {"type": "integer", "default": 4, "minimum": 0, "maximum": 9999, "unit": "unitless",
            "description": "Variation seed (fold phases)"}
    attach_rule = {"relation": "attach_to", "description": "Depends on a table: placed at the table's table_top support-surface centre, same yaw; size it from the table (table_width / table_depth / shape = the table's top). Never placed on its own or on the floor",
                   "room_functions": ["dining", "living", "multi_use", "kitchen"]}
    register("tablecloth", "fitted_drop", fitted_drop, {
        "shape": choice("rect", ["rect", "round"], "Shape of the table top it is cut for"),
        "table_width": number("table_width", 160, 60, 240, "Table top width X (diameter when round)"),
        "table_depth": number("table_depth", 84, 50, 120, "Table top depth Y (ignored when round)"),
        "drop": number("drop", 25, 8, 60, "Overhang hanging below the table top edge (corners of a rect cloth hang ~28% lower)"),
        "fabric": choice("linen", FABRICS, "Cloth: linen, oat linen, white cotton, sage, clay"),
        "fold": number("fold", 1.8, .4, 4, "Gravity-fold amplitude at the hem"),
        "edge": choice("hem", ["hem", "ruffle"], "Plain rolled hem or a gathered 8 cm ruffle at the bottom"),
        "seed": seed},
        {"bbox_cm": {"min": [-84, -46, -32], "max": [84, 46, .3], "size": [168, 92, 32]}, "mount": "host",
         "clearance_cm": {"floor_min": 15}, "role": "decor",
         "support_surfaces": [{"name": "cloth_top", "max_load_kg": 40, "surface_height_cm": .3, "kind": "top", "size_cm": [158, 82], "center_cm": [0, 0, .3]}],
         "attach": {"targets": ["table"], "extend_cm": {"left": 25, "right": 25, "front": 25, "back": 25},
                    "size_rule": "table_width/table_depth = the table top; drop = overhang on every side; keep >= 15 cm above the floor and above chair seats"},
         "description": "Tablecloth cut to a table top (rect or round) falling over the edge with gravity folds, lower cascading corners, rolled hem; optional ruffle. Origin = table-top surface centre; items standing on the table move up by 0.3 cm.",
         "decor": {"category": "table_linen", "footprint_cm": [168, 92], "footprint_area_cm2": 15456, "footprint_shape": "rect",
                   "groups": 0, "host_surface": "surface", "canopy_cm": [168, 92]}},
        [attach_rule, {"relation": "on_top", "description": "Everything on the table (place settings, cake, candles, trays) stands on cloth_top; the cloth does not count as a decor group and does not reduce the free table area"}],
        catalog_label_params=["shape", "drop", "edge"])
    register("tablecloth", "runner", runner, {
        "table_length": number("table_length", 160, 60, 240, "Length of the table along the runner (X)"),
        "width": number("width", 35, 25, 50, "Runner width"),
        "drop": number("drop", 20, 0, 40, "Overhang below the table top at each end (0 = lies flat, ends 3 cm inside the edge)"),
        "fabric": choice("sofa_fabric", FABRICS, "Fabric: linen, oat linen, white cotton, sage, clay"),
        "end": choice("fringe", ["fringe", "hem"], "Knotted fringe or plain hem at both ends")},
        {"bbox_cm": {"min": [-81, -18, -24], "max": [81, 18, .3], "size": [162, 36, 24]}, "mount": "host",
         "clearance_cm": {"floor_min": 20}, "role": "decor",
         "support_surfaces": [{"name": "runner_top", "max_load_kg": 20, "surface_height_cm": .3, "kind": "top", "size_cm": [158, 35], "center_cm": [0, 0, .3]}],
         "attach": {"targets": ["table", "sideboard", "coffee_table"], "extend_cm": {"left": 20, "right": 20},
                    "size_rule": "runs along the long axis of the table, centred; table_length = table length; drop = overhang at each end"},
         "description": "Table runner along the centre of a table, hanging over both short ends, knotted fringe. Origin = table-top surface centre, long axis = X.",
         "decor": {"category": "table_linen", "footprint_cm": [162, 35], "footprint_area_cm2": 5670, "footprint_shape": "rect",
                   "groups": 0, "host_surface": "surface", "canopy_cm": [162, 35]}},
        [dict(attach_rule, description="Depends on a table (or sideboard / coffee table): centred on the top along its long axis, same yaw; can lie on top of a tablecloth (raise by the cloth thickness)"),
         {"relation": "on_top", "description": "Centrepiece (flowers, candles, tray) stands on the runner; place settings stay beside it"}],
        catalog_label_params=["table_length", "width", "end"])
