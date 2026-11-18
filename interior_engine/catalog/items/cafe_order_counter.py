"""Indoor café order and service counter, staff/customer functional faces.

2026-11-17 repair round 4 (reviewer: blank customer slab, stray POS tile, tacked-on staff shelves):
- customer face (-Y) is three oak panels with vertical reveals over a dark backer, a recessed
  metal reveal band under the stone top and a 6 cm recessed dark kick plate;
- staff face (+Y) is a real three-bay back counter between full-height gables and two dividers:
  drawer stack (cash drawer on top), open middle bay with the stone staff worktop and the
  under-counter shelf housed in the dividers, and a door cabinet; inset fronts with bar pulls;
- the POS is a real terminal (base plate, column, screen housing, display) instead of a tile.
Neighbouring parts overlap by 0.05-0.4 cm so nothing floats and no faces sit back to back.
"""
from interior_engine.catalog.modeling import root, cube, cylinder, line
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic


def _bar(ob, part, x0, x1, z, yf, metal):
    """Horizontal bar pull on a front whose face is at y=yf (staff side, pull towards +Y)."""
    yb = yf + 1.6
    line(ob, part + "_bar", [(x0, yb, z), (x1, yb, z)], 6, metal)
    for i, px in enumerate((x0 + 1.5, x1 - 1.5)):
        line(ob, part + "_post_%d" % i, [(px, yf - .3, z), (px, yb, z)], 4.5, metal)


def _vbar(ob, part, x, z0, z1, yf, metal):
    yb = yf + 1.6
    line(ob, part + "_bar", [(x, yb, z0), (x, yb, z1)], 6, metal)
    for i, pz in enumerate((z0 + 1.5, z1 - 1.5)):
        line(ob, part + "_post_%d" % i, [(x, yf - .3, pz), (x, yb, pz)], 4.5, metal)


def order_service(p):
    ob = root("cafe_order_counter_order_service")
    w, d, h = p["width"], p["depth"], p["height"]
    body = p["body"]; top = p["top"]; metal = p["trim"]
    X, Y, T = w / 2, d / 2, 3.0
    zt = h - T                 # underside of the stone top
    xi = X - 3.0               # inner face of the 3 cm gables
    # ---- stone top and full-height gables (sides reach the floor; front flush with cladding)
    cube(ob, "service_counter", (w, d, T), (0, 0, h - T / 2), top, .5)
    for s in (-1, 1):
        cube(ob, "side_panel_" + str(s), (3, d - 1.5, zt + .1), (s * (X - 1.5), .75, (zt + .1) / 2), body, .4)
    # ---- customer face: dark backer, three oak panels with reveals, metal reveal band, kick
    cube(ob, "front_backer", (2 * xi + .4, 1.5, zt + .2 - 8), (0, -Y + 4.25, (8 + zt + .2) / 2), metal, .3)
    span = xi - .4; rv = .8; pw = (2 * span - 2 * rv) / 3
    for i in range(3):
        cx = -span + pw / 2 + i * (pw + rv)
        cube(ob, "front_cladding" if i == 1 else "front_cladding_%d" % i,
             (pw, 2.1, zt - 5 - 10), (cx, -Y + 2.55, (10 + zt - 5) / 2), body, .4)
    cube(ob, "front_reveal_band", (2 * xi + .4, 1.6, 4.8), (0, -Y + 2.9, zt - 2.2), metal, .3)
    cube(ob, "base", (2 * xi + .4, d - 12.5, 9.6), (0, .75, 4.8), metal, .4)
    cube(ob, "customer_kick_plate", (2 * xi + .4, 1.5, 10.2), (0, -Y + 7.25, 5.1), metal, .4)
    dd = d - 6.5 - 1.5 + .1
    cube(ob, "bottom_deck", (2 * xi + .4, dd, 2), (0, -Y + 5 + dd / 2, 10.5), body, .4)
    # ---- staff face: two dividers make three bays (drawers | open | door)
    bw = (2 * xi - 4) / 3; xd = bw / 2 + 1
    zd0 = 11.4
    dy = d - 4.9 + .1
    for s in (-1, 1):
        cube(ob, "bay_divider_" + str(s), (2, dy, zt + .1 - zd0),
             (s * xd, -Y + 4.8 + dy / 2, (zd0 + zt + .1) / 2), body, .4)
    yf = Y - 2.5               # inset front face plane (pulls stay inside the top's footprint)
    fy = yf - .95
    zb = 11.5
    # left bay: cash drawer over two deep drawers
    x0, x1 = -xi + .3, -xd - 1 - .3
    cx = (x0 + x1) / 2; fw = x1 - x0
    zA = zt - 21; zB = (zb + zA) / 2
    for k, (a, b) in enumerate(((zA, zt), (zB, zA), (zb, zB))):
        fz0, fz1 = a + .3, b - .3
        cube(ob, "cash_drawer_front" if k == 0 else "drawer_front_%d" % k,
             (fw, 1.9, fz1 - fz0), (cx, fy, (fz0 + fz1) / 2), body, .4)
        hz = (fz0 + fz1) / 2 if k == 0 else fz1 - 6
        _bar(ob, "drawer_pull_%d" % k, cx - 8, cx + 8, hz, yf, metal)
    # middle bay: oak back, stone staff worktop and oak under-counter shelf housed in the dividers
    sw = 2 * xd - 1.6
    sd = yf + Y - 4.9
    cube(ob, "middle_bay_back", (sw, 1.2, zt - zb), (0, -Y + 5.5, (zb + zt) / 2), body, .3)
    cube(ob, "staff_worktop", (sw, sd, 3), (0, (yf - Y + 4.9) / 2, zt - 29.5), top, .4)
    cube(ob, "under_counter_shelf", (sw, sd, 2.5), (0, (yf - Y + 4.9) / 2, 39.25), body, .4)
    for s in (-1, 1):
        # metal shelf pins visible under each shelf end (fixing detail, bite into the divider)
        for k, zz in enumerate((zt - 31 - .4, 38 - .4)):
            cube(ob, "shelf_support_%d_%d" % (s, k), (1.2, 1.2, .9),
                 (s * (xd - 1.5), yf - 4, zz + .05), metal, .2)
    # right bay: single door with a vertical bar pull at its free (left) edge
    x0, x1 = xd + 1 + .3, xi - .3
    cube(ob, "storage_door", (x1 - x0, 1.9, zt - .3 - (zb + .3)), ((x0 + x1) / 2, fy, (zb + .3 + zt - .3) / 2), body, .4)
    _vbar(ob, "door_pull", x0 + 4, zt - 42, zt - 18, yf, metal)
    # ---- POS terminal on the counter, screen facing the staff side
    px, py = X - 28, 4.0
    cylinder(ob, "pos_riser", 8, 1.2, (px, py, h + .55), metal, 48, .4)
    cylinder(ob, "pos_column", 2, 11.5, (px, py, h + 6.65), metal, 32, .3)
    cube(ob, "pos_platform", (30, 2.4, 20), (px, py, h + 20), metal, .8)
    cube(ob, "pos_display", (27, .6, 17), (px, py + 1.4, h + 20), "display_gloss_black", .2)
    set_dynamic(ob, component_rules={"fixed_parts": ["front_cladding", "side_panel_-1", "side_panel_1"],
        "stretch_zone": ["service_counter", "staff_worktop"],
        "material_slots": {"body": "cabinet_body", "top": "food_service_counter", "trim": "kick_plate"},
        "anchor_rules": {"floor_contact": "base", "customer_face": "negative_y", "staff_face": "positive_y",
                         "food_contact_certified": False}},
        support_surfaces=[{"name": "service_counter", "kind": "counter", "surface_height_cm": h, "size_cm": [w, d],
                           "center_cm": [0, 0, h], "max_load_kg": 10}])
    return ob


def install(register):
    p={"width":number("width",180,120,260,"Overall width cm"),"depth":number("depth",75,65,100,"Overall depth cm"),"height":number("height",100,85,115,"Service counter height cm"),"body":choice("oak",("oak","walnut","lacquer_cream"),"Cabinet body"),"top":choice("stone_light",("stone_light","marble_white","oak"),"Worktop finish"),"trim":choice("metal_dark",("metal_dark","metal_light"),"Metal fittings")}
    m={"bbox_cm":{"min":[-90,-37.5,0],"max":[90,37.5,130],"size":[180,75,130]},"mount":"floor","role":"hospitality","clearance_cm":{"front":100,"behind":100,"left":40,"right":40},"support_surfaces":[],"description":"Indoor café order-service counter with a panelled customer fascia, recessed kick, staff-side drawer stack, open bay with staff worktop and shelf, door cabinet and a POS terminal. Static model, not food-contact certified."}
    register("cafe_order_counter","order_service",order_service,p,m,[{"relation":"floor","description":"Maintain customer queuing space and staff service aisle."}],catalog_label_params=["width","depth","height"])
