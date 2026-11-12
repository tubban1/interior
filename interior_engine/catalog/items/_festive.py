"""Shared helpers for the task08 festive families (cake, candle, gift_box, string_lights, flowers).
Private module (leading "_"): the registry registers nothing from it.

- lathe_into(): turned (r, z) section appended to vertex / face lists (cm) at an offset, so many
  small turned parts (birthday candles, berries, bulbs, flames) become ONE named mesh child.
- rounded_box(): box with a real baked edge radius (bmesh bevel, no modifiers -> it survives the
  glTF export, which does not apply modifiers).
- strip(): flat ribbon of width w and thickness t swept along a polyline with a given width
  direction per point (gift ribbons, bow loops and tails).
- bead_ring(): piped frosting border: a torus whose tube radius pulses n times around.
- flame_profile() / flame_light(): teardrop candle flame (Interior/flame, 1900 K) and its
  metadata.light_sources entry.
All inputs are centimetres; deterministic (no random numbers here).
"""
import math
import bmesh, bpy
from mathutils import Vector
from interior_engine.catalog.modeling import attach
from interior_engine.materials.pbr import create

FLAME_K = 1900
FLAME_LM = 12          # one candle flame ~ 12 lm (1 candela)


def lathe_into(V, F, FM, mat, profile, center=(0, 0, 0), seg=24, rot=None):
    """profile: (r, z) counter-clockwise (bottom centre -> out -> up -> top centre); r==0 -> pole.
    rot: optional mathutils Matrix (3x3) applied before the offset."""
    c = Vector(center); rings = []
    for r, z in profile:
        if r < 1e-4:
            p = Vector((0, 0, z)); p = rot @ p if rot else p; p += c
            rings.append([len(V)]); V.append((p.x, p.y, p.z))
        else:
            ring = []
            for k in range(seg):
                a = 2 * math.pi * k / seg
                p = Vector((r * math.cos(a), r * math.sin(a), z)); p = rot @ p if rot else p; p += c
                ring.append(len(V)); V.append((p.x, p.y, p.z))
            rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            fs = [(a[0], b[(k + 1) % seg], b[k]) for k in range(seg)]
        elif len(b) == 1:
            fs = [(a[k], a[(k + 1) % seg], b[0]) for k in range(seg)]
        else:
            fs = [(a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]) for k in range(seg)]
        F.extend(fs); FM.extend([mat] * len(fs))


def sphere_profile(r, n=8, z0=0.0):
    return [(0, z0)] + [(r * math.sin(math.pi * k / n), z0 + r - r * math.cos(math.pi * k / n)) for k in range(1, n)] + [(0, z0 + 2 * r)]


def rounded_box(parent, part, size, center, mat, radius=.3, segments=3):
    """size / center / radius in cm. Bevel is baked into the mesh."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0] / 100 + center[0] / 100, v.co.y * size[1] / 100 + center[1] / 100,
                       v.co.z * size[2] / 100 + center[2] / 100))
    r = min(radius, min(size) / 2.05) / 100
    bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=r, segments=segments, affect="EDGES", profile=.5)
    me = bpy.data.meshes.new(part); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(35))
    ob = bpy.data.objects.new(part, me); bpy.context.collection.objects.link(ob)
    attach(ob, parent, part); me.materials.append(create(mat))
    return ob


def strip(V, F, FM, mat, pts, sides, w, t, closed=False):
    """Flat band: centre line pts, unit width direction per point `sides`, width w, thickness t."""
    pts = [Vector(p) for p in pts]; n = len(pts); rings = []
    for i in range(n):
        tg = pts[(i + 1) % n if closed else min(i + 1, n - 1)] - pts[(i - 1) % n if closed else max(i - 1, 0)]
        tg = tg.normalized() if tg.length > 1e-9 else Vector((0, 0, 1))
        s = Vector(sides[i]); s = (s - tg * s.dot(tg)).normalized()
        nr = tg.cross(s).normalized()
        ring = []
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            q = pts[i] + s * (a * w / 2) + nr * (b * t / 2)
            ring.append(len(V)); V.append((q.x, q.y, q.z))
        rings.append(ring)
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for a, b in pairs:
        for k in range(4):
            F.append((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k])); FM.append(mat)
    if not closed:
        F.append(tuple(reversed(rings[0]))); FM.append(mat)
        F.append(tuple(rings[-1])); FM.append(mat)


def bead_ring(V, F, FM, mat, R, z, tube, beads, seg_per_bead=8, minor=8, squash=.85, ridges=0, twist=0.0, vary=0.0):
    """Piped bead / shell border around a cake tier: centre circle radius R at height z.
    ridges > 0 gives a star-tip cross-section (that many grooves), twist turns the grooves along
    each shell (piped shell / rope look) and vary sizes each shell differently (hand piping)."""
    if ridges:
        minor = max(minor, ridges * 4)
    seg = beads * seg_per_bead; rings = []
    for i in range(seg):
        th = 2 * math.pi * i / seg
        u = beads * th / (2 * math.pi)                     # 0..beads along the border
        pulse = .55 + .45 * abs(math.sin(beads * th / 2)) ** .7
        pulse *= 1 + vary * math.sin(int(u) * 2.399 + 1.3)
        rt = tube * pulse
        ring = []
        for k in range(minor):
            a = 2 * math.pi * k / minor
            star = 1 + (.2 * math.cos(ridges * a + twist * 2 * math.pi * (u % 1.0)) if ridges else 0.0)
            rr = R + rt * star * math.cos(a); zz = z + rt * star * squash * math.sin(a)
            ring.append(len(V)); V.append((rr * math.cos(th), rr * math.sin(th), zz))
        rings.append(ring)
    for i in range(seg):
        a, b = rings[i], rings[(i + 1) % seg]
        for k in range(minor):
            F.append((a[k], b[k], b[(k + 1) % minor], a[(k + 1) % minor])); FM.append(mat)


def flame_profile(w, h):
    """Teardrop flame standing on z=0, max width w (cm), height h."""
    pts = [(0, 0), (w * .22, h * .02), (w * .42, h * .12), (w * .5, h * .26), (w * .46, h * .42),
           (w * .34, h * .6), (w * .2, h * .78), (w * .08, h * .92), (0, h)]
    return pts


def wick(V, F, FM, mat, base, h, lean=.12):
    """Short curved wick (cm). Returns the tip position."""
    from interior_engine.catalog.items._decor import add_sweep
    b = Vector(base)
    pts = [b + Vector((lean * h * (k / 4) ** 2, 0, h * k / 4)) for k in range(5)]
    add_sweep(V, F, FM, mat, pts, [.06, .055, .05, .05, .045], 6)
    return pts[-1]


def flame_light(name, pos, glow="flame"):
    return {"name": name, "object": glow, "kind": "point", "position_cm": [round(c, 2) for c in pos],
            "color_temperature_k": FLAME_K, "power_w": 0, "luminous_flux_lm": FLAME_LM, "glow_objects": [glow]}
