"""A fitted, freestanding slipcover representation for a conventional armchair.

Original geometry: fitted cloth back and seat, two wraparound arms, hanging
front and side skirts, distinct closed seam piping. This is not a generic box.
All dimensional inputs are in centimetres and obey the catalog parameter spec.
"""
from interior_engine.catalog.modeling import root, cube, soft, line
from interior_engine.catalog.registry import number, choice


def armchair(p):
    o = root("upholstery_cover_armchair")
    w, d, h = p["width"], p["depth"], p["height"]
    textile, piping = p["textile"], p["piping"]
    seat_z = h * .44
    arm_z = h * .70
    back_y = d * .36
    # Soft-backed cover follows the profile of an upright armchair rather than
    # hiding a bulky rectangular sofa block inside the textile skin.
    soft(o, "back_upper_fitted_panel", (w * .77, d * .19, h - seat_z),
         (0, back_y, (h + seat_z) / 2), textile, 2.4)
    soft(o, "seat_fitted_cushion", (w * .81, d * .63, h * .075),
         (0, -d * .075, seat_z + h * .022), textile, 2.0)
    for sign, side in ((-1, "left"), (1, "right")):
        x = sign * w * .425
        soft(o, side + "_fitted_arm_cover", (w * .15, d * .74, arm_z - seat_z),
             (x, -d * .035, (seat_z + arm_z) / 2), textile, 2.5)
        cube(o, side + "_outer_fabric_skirt", (w * .105, d * .71, seat_z),
             (sign * w * .448, -d * .055, seat_z / 2), textile, .5)
        line(o, side + "_arm_top_seam",
             [(x, -d * .40, arm_z + .5), (x, d * .34, arm_z + .5)], 1.7, piping)
        line(o, side + "_arm_side_seam",
             [(sign * w * .49, -d * .40, arm_z),
              (sign * w * .49, -d * .40, seat_z)], 1.2, piping)
    cube(o, "fitted_front_valance", (w * .75, 2.3, seat_z - 2.0),
         (0, -d * .405, (seat_z - 2.0) / 2 + 1.0), textile, .5)
    cube(o, "back_continuous_skirt", (w * .76, 2.2, seat_z),
         (0, d * .45, seat_z / 2), textile, .5)
    line(o, "back_top_stitched_edge",
         [(-w * .375, d * .47, h - 2), (w * .375, d * .47, h - 2)],
         1.4, piping)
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
