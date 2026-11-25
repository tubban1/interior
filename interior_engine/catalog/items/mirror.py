"""Mirrors: `round_wall` (round wall mirror, turned frame or frameless bevelled glass) and
`floor_standing` (tall leaning mirror, arched or rectangular, framed).

Glass uses the shared high-reflectance `mirror` material (metallic 1, roughness 0.02). Frames are
closed profile rings with real depth and 2-3 mm edge radii; the glass is a separate 4 mm sheet
tucked 6-8 mm under the frame lip, on a dark backing board. No random numbers.

round_wall: origin = mirror centre on the wall face; wall = plane y=0, mirror on the -Y side.
floor_standing: origin = floor point under the front bottom edge's centre; the mirror leans back
toward the wall (+Y) by `lean`; its top touches the wall at y = bbox max.
"""
import math
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.lamp import lathe, _round
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items._casework import set_dynamic

FRAMES = ["brass", "oak", "walnut", "metal_dark"]


def _lathe_y(o, part, prof, mat, seg=96):
    """Revolve (r, depth) around the wall normal: depth 0 = wall face, growing toward -Y (the room)."""
    ob = lathe(o, part, prof, mat, seg)
    ob.rotation_euler[0] = math.pi / 2   # local +Z -> world -Y
    if mat == "mirror":
        # Flat reflective faces must keep axial normals: smooth shading blends the centre fan with
        # the rim and bends glTF vertex normals 45-85 deg, so WebGL shows a convex "fisheye" mirror.
        for poly in ob.data.polygons:
            if abs(poly.normal.z) > 0.999:
                poly.use_smooth = False
    return ob


def round_wall(p):
    o = root("mirror_round_wall")
    R = p["diameter"] / 2; fw = p["frame_width"]; fd = p["frame_depth"]; fr = p["frame"]
    if fr == "none":
        # frameless: 5 mm glass with a 15 mm polished bevel, on a 1.5 cm recessed hanging board
        _lathe_y(o, "backing", _round([(0, 0), (R * .82, 0), (R * .82, 1.5), (0, 1.5)], .3), "dark_wood")
        _lathe_y(o, "glass", [(0, 1.5), (R - .05, 1.5), (R, 1.75), (R - 1.5, 2.0), (0, 2.0)], "mirror")
        depth = 2.0
    else:
        ri = R - fw
        prof = _round([(ri, .2), (R - .4, 0), (R, fd * .45), (R - fw * .35, fd), (ri + fw * .15, fd * .92),
                       (ri, fd * .55), (ri, .2)], min(.6, fw * .3), 3)
        _lathe_y(o, "frame", prof, fr)
        _lathe_y(o, "backing", _round([(0, .05), (ri + .4, .05), (ri + .4, .8), (0, .8)], .2), "dark_wood")
        glass_front = fd * .92 - .6  # 6 mm recessed from the frame front lip
        _lathe_y(o, "glass", [(0, glass_front - .4), (ri + .6, glass_front - .4), (ri + .6, glass_front), (0, glass_front)], "mirror")
        depth = fd
    set_dynamic(o, reflective_surface={"shape": "circle", "diameter_cm": round(2 * (R - (0 if fr == "none" else fw)), 2), "normal": [0, -1, 0]},
                wall_projection_cm=round(depth, 2))
    return o


# ---------------------------------------------------------------- floor standing
def _outline(w, h, arch, n_arc=24):
    """Closed (x, z) outline, bottom at z=0, counter-clockwise seen from the front (-Y).
    Fixed point count per segment so an inset outline matches vertex-for-vertex."""
    pts = [(-w / 2, 0.0), (w / 2, 0.0)]
    if arch:
        r = w / 2; zc = h - r
        pts.append((w / 2, zc))
        for k in range(1, n_arc):
            a = math.pi * k / n_arc
            pts.append((r * math.cos(a), zc + r * math.sin(a)))
        pts.append((-w / 2, zc))
    else:
        rc = 1.2  # tiny corner radius, sampled with the same count as the arch
        for cx, cz, a0 in ((w / 2 - rc, h - rc, 0), (-w / 2 + rc, h - rc, 90)):
            for k in range(n_arc // 2):
                a = math.radians(a0 + 90 * k / (n_arc // 2 - 1))
                pts.append((cx + rc * math.cos(a), cz + rc * math.sin(a)))
    return pts


def _ring(outer, inner, y_front, y_back):
    """Frame ring between two matching outlines, depth from y_front (room side) to y_back."""
    n = len(outer); V = []; F = []
    loops = [(outer, y_back), (outer, y_front), (inner, y_front), (inner, y_back)]
    for pts, y in loops:
        V += [(x, y, z) for x, z in pts]
    for L in range(4):
        a, b = L * n, ((L + 1) % 4) * n
        for i in range(n):
            j = (i + 1) % n
            F.append((a + i, a + j, b + j, b + i))
    return V, F


def _sheet(pts, y0, y1):
    n = len(pts)
    V = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
    F = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    F += [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    return V, F


def _tilt(V, lean, z_lift=0.0):
    """Rotate about the x axis through the bottom front edge so the top moves toward +Y."""
    c, s = math.cos(lean), math.sin(lean)
    return [(x, y * c + z * s, -y * s + z * c + z_lift) for x, y, z in V]


def floor_standing(p):
    o = root("mirror_floor_standing")
    w, h, fw, fd, fr = p["width"], p["height"], p["frame_width"], p["frame_depth"], p["frame"]
    arch = p["shape"] == "arch"; lean = math.radians(p["lean"])
    outer = _outline(w, h, arch)
    inner = [(x, z + fw) for x, z in _outline(w - 2 * fw, h - 2 * fw, arch)]
    tuck = [(x, z + fw - .7) for x, z in _outline(w - 2 * fw + 1.4, h - 2 * fw + 1.4, arch)]
    # front of the frame at y=0, back at y=fd; glass 4 mm, 6 mm behind front
    lift = fd * math.sin(lean) + 1.0  # back bottom edge clears the floor after tilting; 1 cm felt pads
    V, F = _ring(outer, inner, 0.0, fd)
    mesh_object(o, "frame", _tilt(V, lean, lift), F, [fr], smooth=False, bevel_mm=3)
    V, F = _sheet(tuck, 0.6, 1.0)
    mesh_object(o, "glass", _tilt(V, lean, lift), F, ["mirror"], smooth=False)
    V, F = _sheet(tuck, 1.0, min(fd, 2.4))
    mesh_object(o, "backing", _tilt(V, lean, lift), F, ["dark_wood"], smooth=False, bevel_mm=1)
    # two felt-capped stop blocks under the bottom rail so the lean does not slide
    for s in (-1, 1):
        V, F = _sheet([(s * (w / 2 - fw / 2) - 2, 0), (s * (w / 2 - fw / 2) + 2, 0), (s * (w / 2 - fw / 2) + 2, 1.0), (s * (w / 2 - fw / 2) - 2, 1.0)], 0.3, fd - .3)
        mesh_object(o, "foot_pad_%d" % ((s + 1) // 2), _tilt([(x, y, z - 1.0) for x, y, z in V], lean, lift), F, ["wool_rug_charcoal"], smooth=False, bevel_mm=1)
    set_dynamic(o, reflective_surface={"shape": "arch" if arch else "rect", "width_cm": round(w - 2 * fw, 2),
                                       "height_cm": round(h - 2 * fw, 2), "lean_deg": p["lean"]},
                wall_contact_y_cm=round(h * math.sin(lean) + fd * math.cos(lean), 2))
    return o


def install(register):
    rw = {"diameter": number("diameter", 70, 35, 120, "Outside diameter"),
          "frame": choice("brass", FRAMES + ["none"], "Turned frame material, or frameless bevelled glass"),
          "frame_width": number("frame_width", 2.5, 1.0, 8.0, "Visible frame width (ignored when frameless)"),
          "frame_depth": number("frame_depth", 2.8, 1.8, 5.0, "Projection of the frame from the wall")}
    register("mirror", "round_wall", round_wall, rw,
             {"bbox_cm": {"min": [-35, -2.8, -35], "max": [35, 0, 35], "size": [70, 2.8, 70]}, "mount": "wall",
              "clearance_cm": {"front": 40}, "support_surfaces": [], "role": "decor",
              "mount_height_cm": {"centre_above_floor": 155, "above_furniture_gap": [15, 30]},
              "description": "Round wall mirror with a turned brass / wood / dark-metal frame or frameless bevelled glass. Origin = centre on the wall face; mirror on -Y."},
             [{"relation": "above", "description": "Centred above a sideboard, console, dresser or wash basin, bottom 15-30 cm above its top; width 50-75 % of the furniture width", "room_functions": ["living", "bedroom", "dining", "multi_use", "entry"]},
              {"relation": "wall", "description": "On a solid wall; centre about 155 cm above the floor when hung alone; do not face the bed head directly; reflect a window or lamp to add light"}],
             catalog_label_params=["diameter", "frame", "frame_width"])
    fs = {"width": number("width", 60, 40, 100, "Overall frame width"),
          "height": number("height", 170, 140, 210, "Overall frame height (along the frame)"),
          "shape": choice("arch", ["arch", "rect"], "Arched (semicircular) top or rectangle"),
          "frame": choice("oak", FRAMES, "Frame material"),
          "frame_width": number("frame_width", 4.0, 2.0, 8.0, "Visible frame width"),
          "frame_depth": number("frame_depth", 3.0, 2.0, 5.0, "Frame depth"),
          "lean": {"type": "number", "default": 6, "minimum": 3, "maximum": 10, "description": "Lean back against the wall from vertical", "unit": "degrees"}}
    register("mirror", "floor_standing", floor_standing, fs,
             {"bbox_cm": {"min": [-30, 0, 0], "max": [30, 21, 170], "size": [60, 21, 170]}, "mount": "floor",
              "clearance_cm": {"front": 120}, "support_surfaces": [], "role": "decor",
              "description": "Tall leaning floor mirror (arched or rectangular frame) with felt foot pads. Origin = floor point under the front bottom edge; top leans toward +Y (wall)."},
             [{"relation": "wall", "description": "Back (+Y) leaning on a free wall section, top touching the wall (wall_contact_y_cm); 120 cm free in front to see a full figure", "room_functions": ["bedroom", "entry", "multi_use", "living"]},
              {"relation": "beside", "description": "Beside the wardrobe or in a dressing corner; not behind a door swing or in a walking line"}],
             catalog_label_params=["width", "height", "shape", "frame"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_arched(params):
    return _group05_create(462, params)
