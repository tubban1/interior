"""Armchairs: `lounge` (fully upholstered club-style chair) and `wood_frame` (solid-wood frame with
loose seat / back cushions). Back on +Y, front faces -Y, centred on x=0, feet on z=0. Inputs in cm.

Soft parts use modeling.soft() (deep 5-segment roundover); the seat cushions carry self-coloured
piping along the front edge so the upholstery reads as sewn panels, not blocks. Wood parts are
turned rods / boards with 2-4 mm edge radii. No random numbers: output is deterministic.
"""
import math
from interior_engine.catalog.modeling import root, soft, tapered_leg, cube, cylinder
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.lamp import rod
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._soft import puffed

FABRICS = ["sofa_fabric", "linen", "linen_oat", "fabric_clay", "fabric_ochre", "fabric_ink", "velvet_rust"]
WOODS = ["oak", "walnut", "dark_wood"]


def piping(o, part, x0, x1, y, z, fabric):
    rod(o, part, (x0, y, z), (x1, y, z), .45, .45, fabric, 12, .3)


def _seat_surface(w, d, sh):
    return {"name": "seat", "kind": "seat", "max_load_kg": 120, "surface_height_cm": round(sh, 2),
            "size_cm": [round(w, 2), round(d, 2)], "center_cm": [0, 0, round(sh, 2)]}


# ---------------------------------------------------------------- lounge
def lounge(p):
    o = root("armchair_lounge")
    w, d, sh, bh, fab, wood = p["width"], p["depth"], p["seat_height"], p["back_height"], p["fabric"], p["legs"]
    leg_h = p["leg_height"]
    arm_w = p["arm_width"]
    arm_top = sh + 19
    for i, x in enumerate((-w / 2 + 7, w / 2 - 7)):
        for j, y in enumerate((-d / 2 + 7, d / 2 - 7)):
            tapered_leg(o, "leg_%d_%d" % (i, j), 4.6, 3.0, leg_h, (x, y, leg_h / 2), wood, 16)
            # Turned detail: a bead collar just under the frame and a smaller bead near the foot,
            # both sitting on (half embedded in) the tapered spindle so the leg reads as lathe-turned.
            cylinder(o, "leg_collar_%d_%d" % (i, j), 2.55, 1.3, (x, y, leg_h - 1.6), wood, 24, .5)
            cylinder(o, "leg_bead_%d_%d" % (i, j), 1.95, .9, (x, y, leg_h * .22), wood, 24, .4)
    body_top = sh - 12
    soft(o, "base_frame", (w - 3, d - 3, body_top - leg_h), (0, 0, (leg_h + body_top) / 2), fab, 4)
    for s, name in ((-1, "arm_left"), (1, "arm_right")):
        soft(o, name, (arm_w, d - 2, arm_top - leg_h), (s * (w / 2 - arm_w / 2), 0, (leg_h + arm_top) / 2), fab, min(7, arm_w / 2.2))
    # outer back shell, tilted ~7 deg towards the wall
    back = soft(o, "back_shell", (w - 2 * arm_w + 6, 15, bh - leg_h), (0, d / 2 - 8.5, (leg_h + bh) / 2), fab, 6)
    back.rotation_euler[0] = -math.radians(5)
    inner = w - 2 * arm_w
    seat_d = d - 24
    # Box cushion with self-fabric welts sewn all round its top/bottom seams (2026-11-11: the
    # former straight front piping rods read as loose sticks in front of the curved cushion).
    puffed(o, "seat_cushion", (inner - 1, seat_d, 12.5), (0, -d / 2 + seat_d / 2 + .5, body_top + 6.0), fab, .085, 4,
           welts=(7, 21))
    # 2026-11-14 form QA: puffed() writes vertices in item space, so rotating the object pivoted
    # the cushion about the floor origin and swung it ~12 cm back through the outer back shell.
    # Build it around its own origin, then place and tilt it about its centre (as in wood_frame),
    # and keep it slightly thinner so its rear face stays inside the shell at the 12 deg rake.
    bc_h = bh - sh - 3
    bc = puffed(o, "back_cushion", (inner - 2, 13, bc_h), (0, 0, 0), fab, .05, 8,
                welts=(7, 21), welt_r=.38)
    bc.location = (0, (d / 2 - 20) / 100, (sh + (bh - sh) / 2 - 2) / 100)
    bc.rotation_euler[0] = -math.radians(12)
    set_dynamic(o, support_surfaces=[_seat_surface(inner, seat_d, sh)],
                arm_height_cm=round(arm_top, 2))
    return o


# ---------------------------------------------------------------- wood frame
def wood_frame(p):
    o = root("armchair_wood_frame")
    w, d, sh, bh, fab, wood = p["width"], p["depth"], p["seat_height"], p["back_height"], p["fabric"], p["wood"]
    arm_z = sh + 20
    xf = w / 2 - 3.5
    yf, yb0 = -d / 2 + 5, d / 2 - 10
    lean = math.radians(p["recline"])
    # front legs rise to carry the arms; rear legs are one straight raked member to the back top
    yb1 = yb0 + (bh - 2) * math.tan(lean)
    for s, side in ((-1, "left"), (1, "right")):
        x = s * xf
        rod(o, "front_leg_" + side, (x, yf, 0), (x, yf, arm_z - 1.2), 1.6, 2.1, wood, 20, .4)
        # Rear upright is interrupted at the underside/top of the arm instead of piercing it.
        foot_z = 1.9 * math.sin(lean)  # inclined turned foot surface reaches z=0
        rear_y = lambda z: yb0 + (yb1 - yb0) * ((z - foot_z) / (bh - foot_z))
        under, over = arm_z - 1.3, arm_z + 1.3
        rod(o, "rear_leg_lower_" + side, (x, yb0, foot_z), (x, rear_y(under - .5), under - .5), 1.7, 1.9, wood, 20, .4)
        rod(o, "rear_leg_upper_" + side, (x, rear_y(over + .5), over + .5), (x, yb1, bh), 1.7, 1.9, wood, 20, .4)
        # Continuous arm top carries the upper post; the rear pole is split at its faces.
        # The arm extends beneath the post instead of letting the upper post float.
        arm_front, arm_back = yf - 2.0, rear_y(over) + 1.85
        cube(o, "armrest_" + side, (6.5, arm_back - arm_front, 2.6),
             (x, (arm_front + arm_back) / 2, arm_z), wood, 4, 3)
        # arm support from rear leg into the armrest
        ya = yb0 + (arm_z - 1.3) * math.tan(lean)
        rod(o, "side_rail_" + side, (x, yf, sh - 12), (x, yb0 + (sh - 12) * math.tan(lean), sh - 12), 1.3, 1.3, wood, 16, .3)
        rod(o, "stretcher_" + side, (x, yf, 13), (x, yb0 + 13 * math.tan(lean), 13), 1.0, 1.0, wood, 16, .3)
    # front and back seat rails (rectangular, rounded) and two back rails along the rake
    cube(o, "front_rail", (2 * xf - 2, 2.4, 7), (0, yf, sh - 12.5), wood, 3, 3)
    cube(o, "back_seat_rail", (2 * xf - 2, 2.4, 7), (0, yb0 + (sh - 12) * math.tan(lean), sh - 12.5), wood, 3, 3)
    for k, z in enumerate((sh + 14, bh - 6)):
        r = cube(o, "back_rail_%d" % k, (2 * xf - 2, 2.2, 8 if k else 5), (0, yb0 + z * math.tan(lean), z), wood, 3, 3)
        r.rotation_euler[0] = -lean
    # webbing deck under the cushion
    cube(o, "seat_deck", (2 * xf - 3, (yb0 - yf) - 2, 1.2), (0, (yf + yb0) / 2, sh - 9.6), "jute_rug", 1.5, 2)
    puffed(o, "seat_cushion", (2 * xf - 4.5, yb0 - yf + 1, 9), (0, (yf + yb0) / 2 - 1, sh - 4.5), fab, .06, 9,
           welts=(7, 21), welt_r=.36)
    zc = sh + (bh - sh) / 2 + 1
    # Loose back cushion: filled, gently domed and welted like the seat (was a rounded box).
    # Built around its own origin, then placed, so the rake rotates it about its centre.
    bc = puffed(o, "back_cushion", (2 * xf - 6, 10, bh - sh - 8), (0, 0, 0), fab, .04, 11,
                welts=(7, 21), welt_r=.34)
    bc.location = (0, (yb0 + zc * math.tan(lean) - 6.5) / 100, zc / 100)
    bc.rotation_euler[0] = -lean
    set_dynamic(o, support_surfaces=[_seat_surface(2 * xf - 5, yb0 - yf, sh)],
                arm_height_cm=round(arm_z + 1.3, 2))
    return o


def install(register):
    def meta(w, d, h, desc):
        return {"bbox_cm": {"min": [-w / 2, -d / 2, 0], "max": [w / 2, d / 2, h], "size": [w, d, h]},
                "mount": "floor", "clearance_cm": {"front": 60, "side": 10, "behind": 5},
                "support_surfaces": [_seat_surface(w - 30, d - 30, 42)], "role": "seating", "description": desc}
    rules = [
        {"relation": "facing", "description": "Angled 15-30 deg toward the sofa or coffee table in a conversation group, 45-90 cm from the coffee table edge; or in a reading corner beside a floor lamp", "room_functions": ["living", "bedroom", "multi_use", "attic_study"]},
        {"relation": "floor", "description": "All feet on the floor; keep 60 cm free in front of the seat"}]
    lp = {"width": number("width", 82, 68, 100, "Overall width incl. arms"),
          "depth": number("depth", 84, 74, 98, "Overall depth"),
          "seat_height": number("seat_height", 42, 38, 47, "Top of the seat cushion"),
          "back_height": number("back_height", 80, 70, 100, "Top of the back shell"),
          "arm_width": number("arm_width", 14, 9, 20, "Width of each padded arm"),
          "leg_height": number("leg_height", 13, 6, 20, "Visible turned leg height"),
          "fabric": choice("sofa_fabric", FABRICS, "Upholstery"),
          "legs": choice("walnut", WOODS, "Leg wood")}
    register("armchair", "lounge", lounge, lp,
             meta(82, 84, 80, "Fully upholstered lounge armchair: padded arms, tilted back shell, loose seat and back cushions with piping, turned wood legs. Back on +Y."),
             rules, catalog_label_params=["width", "depth", "back_height", "fabric"])
    wp = {"width": number("width", 70, 60, 84, "Overall width (outside of the armrests)"),
          "depth": number("depth", 78, 68, 90, "Overall depth"),
          "seat_height": number("seat_height", 41, 37, 46, "Top of the seat cushion"),
          "back_height": number("back_height", 80, 70, 95, "Top of the raked back legs"),
          "recline": {"type": "number", "default": 10, "minimum": 4, "maximum": 18, "description": "Back rake from vertical", "unit": "degrees"},
          "wood": choice("oak", WOODS, "Frame wood"),
          "fabric": choice("linen_oat", FABRICS, "Cushion fabric")}
    register("armchair", "wood_frame", wood_frame, wp,
             meta(70, 78, 80, "Solid-wood frame armchair (turned legs, board armrests, raked back) with loose seat and back cushions. Back on +Y."),
             rules, catalog_label_params=["width", "back_height", "wood", "fabric"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_recliner(params):
    return _group05_create(350, params)
