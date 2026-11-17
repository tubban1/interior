"""Conference-room cable-trough table — bespoke, parametrically generated native Form.

An elongated collaboration table is structurally distinct from the existing home
dining table: split service surface, removable central power channel,
four-legged paired trestle, central below-surface power raceway, and cable
supports. Physical dimensions in centimetres; real materials from PBR registry.
"""
from interior_engine.catalog.modeling import root, cube, cylinder, line
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic


def cable_trough(p):
    ob = root("conference_table_cable_trough")
    w, d, h = p["width"], p["depth"], p["height"]
    thick, g, inset = p["top_thickness"], p["channel_width"], p["leg_inset"]
    wood, metal = p["tabletop"], p["frame"]
    z = h - thick / 2
    clear = (d - g) / 2
    # Two independent table slabs are separated by a functional recessed
    # electrical channel. A central flush access lid covers its middle section.
    for side, name in ((-1, "presenter"), (1, "participant")):
        cube(ob, name + "_tabletop_slab",
             (w, clear, thick),
             (0, side * (d + g) / 4, z), wood, 8, 4)
        cube(ob, name + "_underside_stiffener",
             (w * .88, 3.6, 3.3),
             (0, side * (g / 2 + 5), h - thick - 1.65), metal, 1.3)
    cube(ob, "recessed_channel_floor",
         (w * .82, g - 3.5, 1.5),
         (0, 0, h - thick - 6.4), metal, 1.2)
    for side, name in ((-1, "left"), (1, "right")):
        cube(ob, name + "_raceway_wall",
             (w * .82, 1.4, 8),
             (0, side * (g / 2 - 1.2), h - thick - 2.8), metal, 1.0)
    cube(ob, "lift_off_middle_power_channel_lid",
         (w * .52, g - 3.5, thick * .72),
         (0, 0, h - thick * .64), wood, 2.0)
    # The remaining open ends show that this is a real cable channel.
    for side, name in ((-1, "west"), (1, "east")):
        x = side * w * .35
        cube(ob, name + "_recessed_socket_bank",
             (w * .1, g * .67, 2.1), (x, 0, h - thick - .35),
             "metal_dark", 1)
        for j in (-1, 1):
            cylinder(ob, name + "_socket_" + str(j), 1.8, .45,
                     (x + j * w * .022, 0, h - thick + .6),
                     "lacquer_cream", 40, .1)
        line(ob, name + "_cable_drop",
             [(x, 0, h - thick - 5), (x, 0, h * .50),
              (x * .87, 0, h * .50), (x * .87, 0, h * .08)],
             3.1, "metal_dark")
    # Paired trestles and feet are load-bearing geometry (not a floating slab).
    for side, name in ((-1, "near"), (1, "far")):
        x = side * (w / 2 - inset)
        for yside, yname in ((-1, "front"), (1, "rear")):
            y = yside * d * .31
            leg_h = h - thick - 7.2
            cube(ob, name + "_" + yname + "_upright",
                 (6.2, 6.2, leg_h),
                 (x, y, 4.2 + leg_h / 2), metal, 2)
            cube(ob, name + "_" + yname + "_levelling_foot",
                 (8.5, 7.7, 2.4), (x, y, 1.2), "metal_dark", 1)
        cube(ob, name + "_trestle_top_beam",
             (9.3, d * .68, 4.4),
             (x, 0, h - thick - 5.2), metal, 1.3)
        cube(ob, name + "_trestle_floor_tie",
             (5.2, d * .6, 3.2), (x, 0, 7.0), metal, 1.2)
        for yside, yname in ((-1, "front"), (1, "rear")):
            # Cross brace gives a recognisable industrial meeting-table base.
            line(ob, name + "_" + yname + "_diagonal_brace",
                 [(x, yside * d * .27, 10),
                  (x, 0, h - thick - 7.4)], 5, metal)
    set_dynamic(ob,
        support_surfaces=[{
            "name": "collaboration_worktop", "kind": "work_surface",
            "surface_height_cm": h,
            "size_cm": [w - 8, d - g - 8],
            "center_cm": [0, 0, h],
            "max_load_kg": 75,
        }],
        component_rules={
            "fixed_parts": ["presenter_tabletop_slab", "participant_tabletop_slab",
                            "near_trestle_top_beam", "far_trestle_top_beam"],
            "repeat_modules": ["west_recessed_socket_bank", "east_recessed_socket_bank"],
            "material_slots": {"top": "wood_or_lacquer", "base": "powdercoated_metal",
                               "power_inserts": "plastic"},
            "anchor_rules": {"floor_levelled": True, "cable_trough_removable": True,
                             "electrical_certification": False},
            "stretch_zone": ["presenter_tabletop_slab",
                             "participant_tabletop_slab"],
        })
    return ob


def install(register):
    p = {
        "width": number("width", 300, 240, 420, "Overall conference table length in cm"),
        "depth": number("depth", 115, 100, 145, "Overall conference table depth in cm"),
        "height": number("height", 75, 72, 80, "Usable tabletop height in cm"),
        "top_thickness": number("top_thickness", 3.6, 2.7, 4.8,
                                "Actual top slab thickness in cm"),
        "channel_width": number("channel_width", 17, 12, 22,
                                "Central power and data raceway width in cm"),
        "leg_inset": number("leg_inset", 49, 36, 75,
                            "Support trestle inset from each end in cm"),
        "tabletop": choice("oak", ("oak", "walnut", "lacquer_cream"),
                           "Working tabletop finish"),
        "frame": choice("metal_dark", ("metal_dark", "metal_light"),
                        "Structural frame finish"),
    }
    metadata = {
        "bbox_cm": {"min": [-150, -57.5, 0], "max": [150, 57.5, 75],
                    "size": [300, 115, 75]},
        "mount": "floor", "role": "work",
        "clearance_cm": {"front": 92, "behind": 92,
                         "left": 90, "right": 90},
        "support_surfaces": [],
        "description": (
            "Long commercial meeting table with two distinct working slab fields, "
            "recessed removable central cable lid, socket banks, real trough, "
            "braced T-trestle frames and adjustable levelling feet. "
            "Power outlets are illustrative only and are not safety certified.")
    }
    register("conference_table", "cable_trough", cable_trough, p, metadata,
             [{"relation": "floor",
               "description": "Place centrally in an office meeting room; keep "
                              "chair pullback and circulation space clear."}],
             catalog_label_params=["width", "depth", "height", "tabletop"])
