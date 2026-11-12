"""Casework helpers shared by the cabinet and shelf families (private module: the registry skips
names starting with "_", so it registers nothing).

Conventions (all inputs in cm): the back of a piece is on +Y (against the wall), the front faces -Y,
x is centred, floor items stand on z=0. Fronts are *inset* into the carcass opening with a 3 mm
reveal on every side, so every door and drawer reads as a separate panel with real seams.
No random numbers: output is deterministic.
"""
import math, json
import bpy
from interior_engine.catalog.modeling import attach, cube, tapered_leg
from interior_engine.catalog.items.lamp import lathe, rod, _round
from interior_engine.materials.pbr import create

GAP = 0.3          # reveal between fronts and carcass (cm)
FRONT_T = 1.9      # door / drawer front thickness
PANEL_T = 1.8      # carcass side / divider thickness
TOP_T = 2.4        # top board thickness
BACK_T = 0.8       # back panel thickness
WOODS = ("oak", "walnut", "dark_wood")
FINISHES = ["oak", "walnut", "dark_wood", "lacquer_cream", "lacquer_sage"]


def panel(o, part, size, center, mat, bevel_mm=2.0):
    """Board with a real 1-4 mm edge radius."""
    return cube(o, part, size, center, mat, bevel_mm, 2)


def boxes(o, part, items, mat, bevel_mm=1.5, segments=2):
    """Many small boxes (size, center) in ONE mesh object (reeds, slats) with a shared bevel."""
    verts, faces = [], []
    for (sx, sy, sz), (cx, cy, cz) in items:
        b = len(verts)
        for dz in (-1, 1):
            for dy in (-1, 1):
                for dx in (-1, 1):
                    verts.append(((cx + dx * sx / 2) / 100, (cy + dy * sy / 2) / 100, (cz + dz * sz / 2) / 100))
        # vertex index = b + (dx>0) + 2*(dy>0) + 4*(dz>0)
        faces += [(b + 0, b + 2, b + 3, b + 1), (b + 4, b + 5, b + 7, b + 6), (b + 0, b + 1, b + 5, b + 4),
                  (b + 2, b + 6, b + 7, b + 3), (b + 0, b + 4, b + 6, b + 2), (b + 1, b + 3, b + 7, b + 5)]
    me = bpy.data.meshes.new(part); me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new(part, me); bpy.context.collection.objects.link(ob)
    attach(ob, o, part)
    if bevel_mm:
        bv = ob.modifiers.new("real_edge_radius", "BEVEL"); bv.width = bevel_mm / 1000; bv.segments = segments
        ob.modifiers.new("weighted_normals", "WEIGHTED_NORMAL")
    me.materials.append(create(mat))
    return ob


def prism(o, part, profile_yz, x0, x1, mat, bevel_mm=1.5):
    """Extrude a closed (y,z) polygon (cm, counter-clockwise seen from +X) along X from x0 to x1."""
    n = len(profile_yz)
    verts = [(x0 / 100, y / 100, z / 100) for y, z in profile_yz] + [(x1 / 100, y / 100, z / 100) for y, z in profile_yz]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me = bpy.data.meshes.new(part); me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new(part, me); bpy.context.collection.objects.link(ob)
    attach(ob, o, part)
    if bevel_mm:
        bv = ob.modifiers.new("real_edge_radius", "BEVEL"); bv.width = bevel_mm / 1000; bv.segments = 2
        ob.modifiers.new("weighted_normals", "WEIGHTED_NORMAL")
    me.materials.append(create(mat))
    return ob


def frame_material(finish):
    """Legs / plinth / shelf-edge wood for a finish (lacquered carcasses stand on oak legs)."""
    return finish if finish in WOODS else "oak"


# ---------------------------------------------------------------- handles
def handle(o, part, x, z, yf, kind, horizontal, length, finish):
    """Pull on a front whose face is at y=yf (pulls protrude to -Y)."""
    if kind in ("bar_brass", "bar_dark"):
        mat = "brass" if kind == "bar_brass" else "metal_dark"
        L = length; stand = 2.2
        if horizontal:
            a, b = (x - L / 2, yf - stand, z), (x + L / 2, yf - stand, z)
            posts = [(x - L / 2 + 1.2, z), (x + L / 2 - 1.2, z)]
        else:
            a, b = (x, yf - stand, z - L / 2), (x, yf - stand, z + L / 2)
            posts = [(x, z - L / 2 + 1.2), (x, z + L / 2 - 1.2)]
        rod(o, part + "_bar", a, b, .6, .6, mat, 20, .35)
        for i, (px, pz) in enumerate(posts):
            rod(o, part + "_post_%d" % i, (px, yf + .2, pz), (px, yf - stand, pz), .42, .42, mat, 16, .1)
            # 2026-11-11 P2: a 1.5 mm rosette where the post meets the front (fixing seat, contact shadow)
            rod(o, part + "_rosette_%d" % i, (px, yf + .05, pz), (px, yf - .15, pz), .72, .62, mat, 20, .08)
    elif kind == "knob_brass":
        prof = _round([(0, 0), (.62, 0), (.55, 1.1), (1.55, 1.7), (1.65, 2.25), (1.4, 2.6), (0, 2.7)], .25)
        k = lathe(o, part + "_knob", prof, "brass", 32)
        k.location = (x / 100, (yf + .1) / 100, z / 100); k.rotation_euler[0] = math.pi / 2
        rod(o, part + "_rosette", (x, yf + .05, z), (x, yf - .15, z), 1.05, .95, "brass", 28, .08)
    else:  # edge_pull: solid-wood finger lip proud of the front's top edge
        L = length
        panel(o, part + "_edge_pull", (L, 2.0, 1.4), (x, yf - .6, z), frame_material(finish), 2.5)


# ---------------------------------------------------------------- fronts
def front(o, part, x0, x1, z0, z1, yf, finish, style, kind, handle_kind, handle_side=0):
    """Inset door / drawer front filling opening [x0,x1]x[z0,z1]; face at y=yf (the carcass front).
    kind 'drawer' -> horizontal pull centred near the top; 'door' -> pull at the free edge
    (handle_side -1 = left edge, +1 = right edge); 'flap' -> horizontal pull at the top centre."""
    fx0, fx1, fz0, fz1 = x0 + GAP, x1 - GAP, z0 + GAP, z1 - GAP
    w, h = fx1 - fx0, fz1 - fz0; cx, cz = (fx0 + fx1) / 2, (fz0 + fz1) / 2
    panel(o, part, (w, FRONT_T, h), (cx, yf + FRONT_T / 2, cz), finish, 1.6)
    face = yf
    if style == "reeded":
        # vertical half-round-looking reeds: 1.6 cm pitch, 0.6 cm proud, rounded by a deep bevel
        pitch = 1.6; n = max(3, int((w - 1.6) / pitch))
        start = cx - (n - 1) * pitch / 2
        boxes(o, part + "_reeds", [((1.3, .6, h - 1.6), (start + i * pitch, yf - .3, cz)) for i in range(n)], finish, 2.8, 3)
        face = yf - .6
    if handle_kind == "edge_pull":
        L = min(max(w * .45, 8), 22)
        hx = cx if kind != "door" else (fx1 - L / 2 - 1.5 if handle_side > 0 else fx0 + L / 2 + 1.5)
        handle(o, part + "_pull", hx, fz1 - .4, face, handle_kind, True, L, finish)
        return
    if kind == "drawer" or kind == "flap":
        L = min(16.0, max(8.0, w * .32))
        hz = cz if h < 18 or kind == "flap" and h < 30 else fz1 - min(7.0, h * .3)
        if kind == "flap":hz = fz1 - min(5.0, h * .2)
        handle(o, part + "_pull", cx, hz, face, handle_kind, True, L, finish)
    else:
        L = min(16.0, max(9.0, h * .25))
        hx = fx1 - 4.0 if handle_side > 0 else fx0 + 4.0
        hz = fz1 - max(L / 2 + 4, h * .22) if h > 45 else cz
        handle(o, part + "_pull", hx, hz, face, handle_kind, False, L, finish)


# ---------------------------------------------------------------- carcass and base
def carcass(o, w, d, z0, h, finish, dividers=(), shelves=()):
    """Box carcass from z0 (underside of bottom) to h (top of top board). Returns the opening
    z-range (zi0, zi1) and the front plane y. dividers: x positions of vertical partitions;
    shelves: (x0,x1,z) visible interior shelves."""
    yf = -d / 2
    panel(o, "top", (w, d + .8, TOP_T), (0, .4 - .8, h - TOP_T / 2), finish, 2.5)
    for s, name in ((-1, "side_left"), (1, "side_right")):
        panel(o, name, (PANEL_T, d, h - TOP_T - z0), (s * (w / 2 - PANEL_T / 2), 0, (z0 + h - TOP_T) / 2), finish, 2.0)
    panel(o, "bottom", (w - 2 * PANEL_T, d - BACK_T, PANEL_T), (0, -BACK_T / 2, z0 + PANEL_T / 2), finish, 1.2)
    panel(o, "back_panel", (w - 2 * PANEL_T, BACK_T, h - TOP_T - z0 - PANEL_T), (0, d / 2 - BACK_T / 2, (z0 + PANEL_T + h - TOP_T) / 2), finish, 0.8)
    zi0, zi1 = z0 + PANEL_T, h - TOP_T
    for i, x in enumerate(dividers):
        panel(o, "divider_%d" % i, (PANEL_T, d - BACK_T, zi1 - zi0), (x, -BACK_T / 2, (zi0 + zi1) / 2), finish, 1.2)
    for i, (x0, x1, z) in enumerate(shelves):
        panel(o, "inner_shelf_%d" % i, (x1 - x0, d - BACK_T - 1.0, PANEL_T), ((x0 + x1) / 2, -BACK_T / 2 + .5, z - PANEL_T / 2), finish, 1.2)
    return zi0, zi1, yf


def base(o, w, d, height, kind, finish):
    """Legs (tapered, turned) or a recessed plinth under a carcass of footprint w x d."""
    mat = frame_material(finish)
    if height <= 0:
        return
    if kind == "plinth":
        panel(o, "plinth", (w - 4, d - 5, height), (0, 1.0, height / 2), mat, 1.5)
        return
    ix, iy = min(6.0, w * .12), min(5.0, d * .14)
    top_d = 4.4 if height > 8 else 5.0
    for i, x in enumerate((-w / 2 + ix, w / 2 - ix)):
        for j, y in enumerate((-d / 2 + iy, d / 2 - iy)):
            tapered_leg(o, "leg_%d_%d" % (i, j), top_d, 2.8, height, (x, y, height / 2), mat, 16)
    if w > 150:  # long pieces get a centre pair so the span does not sag
        for j, y in enumerate((-d / 2 + iy, d / 2 - iy)):
            tapered_leg(o, "leg_mid_%d" % j, top_d, 2.8, height, (0, y, height / 2), mat, 16)


def bays(w, n):
    """Equal bay edges (inner faces) for n bays across a carcass of width w."""
    inner = w - 2 * PANEL_T
    bw = (inner - (n - 1) * PANEL_T) / n
    edges = []; x = -w / 2 + PANEL_T
    for i in range(n):
        edges.append((x, x + bw)); x += bw + PANEL_T
    dividers = [edges[i][1] + PANEL_T / 2 for i in range(n - 1)]
    return edges, dividers


def surface(name, kind, z, size, center, load, clear=None):
    s = {"name": name, "kind": kind, "max_load_kg": load, "surface_height_cm": round(z, 2),
         "size_cm": [round(size[0], 2), round(size[1], 2)], "center_cm": [round(c, 2) for c in center]}
    if clear is not None:
        s["clear_height_cm"] = round(clear, 2)
    return s


def set_dynamic(o, **meta):
    o["interior_dynamic_metadata"] = json.dumps(meta, sort_keys=True, separators=(",", ":"))
