"""Conference-room cable-trough table — bespoke, parametrically generated native Form.

An elongated collaboration table is structurally distinct from the existing home
dining table: split service surface, removable central power channel,
four-legged paired trestle, central below-surface power raceway, and cable
supports. Physical dimensions in centimetres; real materials from PBR registry.
"""
from interior_engine.catalog.modeling import root, cube, cylinder, line
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic, boxes


def cable_trough(p):
    # 2026-11-17 repair round 4 (reviewer: hairline braces and cable drops, open 17 cm trough
    # read as a split table, small uprights/feet, plain frame).
    # - the trough is closed flush by solid wood lids (long centre lid + end lids that bridge the
    #   slab ends) and two recessed metal socket plates, so the top reads as one rectangle;
    # - a real U-section raceway (floor, walls, lid ledges, end caps) runs under the channel and
    #   passes through both trestle top beams; socket boxes stand on the raceway floor;
    # - each trestle is a closed frame: 8x8 cm uprights with cap/base plates, 10x5 cm top beam,
    #   10x4.5 cm floor runner, a 6x6 cm cross rail and turned levelling glides;
    # - four 4x4.5 cm underside stiffeners; one 3.2 cm cable spine per end drops to the floor.
    # 2026-11-17 repair round 5 (reviewer: cable drop poles stood beside the trestle and did not
    # reach the socket boxes; flat grey socket plates; heavy lid seams).
    # - the cable drop is now the trestle's centre post: a 7.2x9 cm column on the floor runner,
    #   through the cross rail, ending inside the raceway floor directly under the socket box
    #   (collar + base plate, dark cable cover on the inboard face); no separate poles;
    # - each power module is a brushed stainless bezel round a matte black face plate with
    #   three ringed sockets (black insert, brass contacts); the socket box reaches the plate;
    # - slab edge radius 4 mm (was 8), lid reveals 1.5 mm (was 3), lids 0.5 mm below the top.
    ob = root("conference_table_cable_trough")
    w, d, h = p["width"], p["depth"], p["height"]
    thick, g, inset = p["top_thickness"], p["channel_width"], p["leg_inset"]
    wood, metal = p["tabletop"], p["frame"]
    z = h - thick / 2
    z0 = h - thick               # slab underside
    clear = (d - g) / 2
    for side, name in ((-1, "presenter"), (1, "participant")):
        cube(ob, name + "_tabletop_slab", (w, clear, thick), (0, side * (d + g) / 4, z), wood, 4, 3)
        cube(ob, name + "_underside_stiffener", (w - 24, 4, 4.55), (0, side * (g / 2 + 10), z0 - 2.225), metal, 1.3)
        cube(ob, name + "_outer_stiffener", (w - 24, 4, 4.55), (0, side * (d / 2 - 14), z0 - 2.225), metal, 1.3)
    # ---- flush channel lids (0.3 cm reveals) and recessed socket plates
    lt = h - .05                 # lid top, a hair below the slab top so the lids read as lids
    lw = g - .3
    cube(ob, "lift_off_middle_power_channel_lid", (w * .6, lw, thick), (0, 0, lt - thick / 2), wood, 1.0)
    # ---- raceway under the channel
    tl = w - 6
    cube(ob, "recessed_channel_floor", (tl, g + 2.4, 1.2), (0, 0, z0 - 8.9), metal, 1.0)
    for side, name in ((-1, "left"), (1, "right")):
        cube(ob, name + "_raceway_wall", (tl, 1.4, 9.6), (0, side * (g / 2 + .5), z0 - 4.7), metal, .8)
        cube(ob, name + "_lid_ledge", (tl, 1.2, .8), (0, side * (g / 2 - .75), lt - thick - .35), metal, .4)
        cube(ob, name + "_raceway_end_cap", (1.2, g + 2.4, 9.6), (side * (tl / 2 - .6), 0, z0 - 4.7), metal, .8)
    for side, name in ((-1, "west"), (1, "east")):
        x = side * w * .35
        cube(ob, name + "_end_lid", (w * .1, lw, thick), (side * w * .45, 0, lt - thick / 2), wood, 1.0)
        pw = w * .1 - .3         # power module length (1.5 mm reveal to the lids either side)
        zt = lt                  # bezel top flush with the lids
        boxes(ob, name + "_recessed_socket_bank",
              [((pw, 1.1, 1.35), (x, ys * (lw / 2 - .55), zt - .675)) for ys in (-1, 1)] +
              [((1.1, lw - 2.0, 1.32), (x + xs * (pw / 2 - .55), 0, zt - .69)) for xs in (-1, 1)],
              "stainless", .8, 2)
        cube(ob, name + "_socket_face_plate", (pw - .2, lw - .2, 1.0), (x, 0, zt - .9), "rubber_black", .5)
        cube(ob, name + "_socket_box", (w * .08, g - 2, h - 1.0 - (z0 - 8.4)), (x, 0, (z0 - 8.4 + h - 1.0) / 2), "metal_dark", .8)
        for j in (-1, 0, 1):
            sx = x + j * w * .03
            cylinder(ob, name + "_socket_ring_" + str(j), 2.0, .5, (sx, 0, zt - .4), "stainless", 40, .1)
            cylinder(ob, name + "_socket_" + str(j), 1.55, .5, (sx, 0, zt - .35), "glass_ceramic_black", 40, .1)
            for k, px in enumerate((-.6, .6)):
                cylinder(ob, name + "_socket_contact_%s_%d" % (j, k), .22, .3, (sx + px, 0, zt - .2), "brass", 12, 0)
    # ---- paired trestles
    for side, name in ((-1, "near"), (1, "far")):
        x = side * (w / 2 - inset)
        ry = d * .4
        cube(ob, name + "_trestle_top_beam", (10, 2 * ry, 5.05), (x, 0, z0 - 2.475), metal, 1.5)
        cube(ob, name + "_trestle_floor_tie", (10, 2 * ry, 4.5), (x, 0, 3.25), metal, 1.5)
        uz0, uz1 = 5.4, z0 - 4.95
        for yside, yname in ((-1, "front"), (1, "rear")):
            y = yside * d * .31
            cube(ob, name + "_" + yname + "_upright", (8, 8, uz1 - uz0), (x, y, (uz0 + uz1) / 2), metal, 2)
            cube(ob, name + "_" + yname + "_cap_plate", (10, 10, 1.0), (x, y, z0 - 5.4), metal, .8)
            cube(ob, name + "_" + yname + "_base_plate", (10, 10, 1.0), (x, y, 5.9), metal, .8)
            fy = yside * (ry - 5)
            cylinder(ob, name + "_" + yname + "_levelling_foot", 3.0, 1.1, (x, fy, .55), "metal_dark", 32, .3)
            cylinder(ob, name + "_" + yname + "_levelling_stem", 1.0, 1.0, (x, fy, 1.3), "metal_dark", 16, .1)
        cube(ob, name + "_cross_rail", (6, 2 * d * .31 - 8 + .4, 6), (x, 0, 24), metal, 1.2)
        # cable drop = the trestle's centre post, directly under the socket box: from the floor
        # runner, through the cross rail, into the raceway floor.
        cz0, cz1 = 5.4, z0 - 9.0
        cube(ob, name + "_cable_drop", (7.2, 9, cz1 - cz0), (x, 0, (cz0 + cz1) / 2), metal, 1.5)
        cube(ob, name + "_cable_drop_collar", (9.5, 12, 1.0), (x, 0, z0 - 9.4), metal, .8)
        cube(ob, name + "_cable_drop_base_plate", (9.5, 12, 1.0), (x, 0, 5.9), metal, .8)
        cube(ob, name + "_cable_drop_cover", (.3, 5, cz1 - cz0 - 10), (x - side * 3.6, 0, (cz0 + cz1) / 2), "rubber_black", .6)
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
            "flush removable wood channel lids, recessed socket plates, a real metal raceway, "
            "closed trestle frames with cross rails, centre cable-drop posts and levelling glides. "
            "Power outlets are illustrative only and are not safety certified.")
    }
    register("conference_table", "cable_trough", cable_trough, p, metadata,
             [{"relation": "floor",
               "description": "Place centrally in an office meeting room; keep "
                              "chair pullback and circulation space clear."}],
             catalog_label_params=["width", "depth", "height", "tabletop"])
