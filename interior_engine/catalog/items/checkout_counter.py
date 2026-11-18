"""Retail cashwrap checkout with separate customer counter and staff return.

Every dimension is an editable native parameter. The physical transaction
front, bagging station, cash till, POS screen and lateral staff return
make this distinguishable from a generic home desk or plain rectangular box.
"""
from interior_engine.catalog.modeling import root, cube, cylinder, line
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic, boxes


def _l_top(ob, part, X, Y, xr0, yG, z0, z1, mat, bevel_mm=3.0):
    """One-piece L-shaped worktop (plan: full-width front strip y in [-Y, yG] plus the return
    x in [xr0, X] back to +Y), z0..z1 in cm. Manifold quads only, so there is no butt seam
    between the transaction top and the return top."""
    import bpy
    from interior_engine.catalog.modeling import attach
    from interior_engine.materials.pbr import create
    plan = [(-X, -Y), (xr0, -Y), (X, -Y), (-X, yG), (xr0, yG), (X, yG), (xr0, Y), (X, Y)]
    verts = [(x / 100, y / 100, z0 / 100) for x, y in plan] + [(x / 100, y / 100, z1 / 100) for x, y in plan]
    tops = [(0, 1, 4, 3), (1, 2, 5, 4), (4, 5, 7, 6)]
    faces = [tuple(i + 8 for i in f) for f in tops] + [tuple(reversed(f)) for f in tops]
    loop = [0, 1, 2, 5, 7, 6, 4, 3]
    faces += [(i, j, j + 8, i + 8) for i, j in zip(loop, loop[1:] + loop[:1])]
    me = bpy.data.meshes.new(part); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(part, me); bpy.context.collection.objects.link(o)
    attach(o, ob, part)
    bv = o.modifiers.new("real_edge_radius", "BEVEL"); bv.width = bevel_mm / 1000; bv.segments = 3
    o.modifiers.new("weighted_normals", "WEIGHTED_NORMAL")
    me.materials.append(create(mat))
    return o


def _gable_frame(ob, name, s, X, y0, y1, ztop, mat, front_stile=True):
    """Applied shaker frame on the outer face of a gable (stiles 0.9 cm thick over the 0.8 cm
    set-back gable slab, rails 1.5 mm shy of the stiles), so the end panels are not bare slabs."""
    xs, xr = s * (X - .45), s * (X - .525)
    ya = y0 + 7 if front_stile else y0
    if front_stile:
        cube(ob, name + "_frame_front_stile", (.9, 7, ztop), (xs, y0 + 3.5, ztop / 2), mat, 1.0)
    cube(ob, name + "_frame_rear_stile", (.9, 7, ztop), (xs, y1 - 3.5, ztop / 2), mat, 1.0)
    cube(ob, name + "_frame_top_rail", (.75, y1 - 7 - ya + .2, 7), (xr, (ya + y1 - 7) / 2, ztop - 3.5), mat, 1.0)
    cube(ob, name + "_frame_bottom_rail", (.75, y1 - 7 - ya + .2, 10), (xr, (ya + y1 - 7) / 2, 5), mat, 1.0)


def staff_return(p):
    """2026-11-17 repair round 5 (reviewer: free-standing tall end slab beside a mismatched
    stepped worktop, tiny floating bag hooks, flat sage faces, unresolved steps and seams
    between guest top / riser / return top, open unfinished cubbies).
    One closed carcass. Public side (-Y): reeded fascia between framed gables under a one-piece
    L-shaped guest top (transaction strip + right-hand return, no butt seam). Staff side (+Y):
    ONE continuous staff worktop from the left gable to the return cabinet, backed by a single
    riser that carries the guest top. The left gable steps down behind the guest top to
    worktop height, so no slab stands free. Below the worktop every bay is closed: a bagging
    bay (open bag niche with a hook rail and three hooks over a door), a cash-drawer bay and a
    POS bay (drawer line over inset pairs of doors) and the full-height return cabinet door.
    Neighbouring parts overlap 0.05-0.3 cm so nothing floats and no faces sit back to back."""
    ob = root("checkout_counter_staff_return")
    w, d = p["width"], p["depth"]
    guest_h, staff_h = p["guest_height"], p["staff_height"]
    top_t = p["top_thickness"]
    mat, top, hardware = p["body"], p["top"], p["hardware"]
    X, Y = w / 2, d / 2
    xi = X - 2.7                 # inner face of the gables
    yF = -Y + 2.5                # public fascia front face (guest top overhangs 2.5 cm)
    yB = yF + 2.9                # fascia back face
    yG = -Y + d * .36            # back edge of the guest transaction top
    zG = guest_h - top_t         # underside of guest top / return top
    zS = staff_h - top_t         # underside of staff worktop
    xb = -X + w * .22            # bagging bay divider
    xr0 = X - w * .15            # return panel (left face)
    xc = (xb + xr0) / 2          # centre divider
    # Public side is -Y; checkout operator stands on the +Y side.
    _l_top(ob, "front_guest_countertop", X, Y, xr0, yG, zG, guest_h, top, 3)
    # Gables: 1.9 cm slabs set back 0.8 cm behind an applied frame. Right: full depth, guest
    # height. Left: guest height under the guest top only, then stepped down to the worktop.
    gx, gt = X - .8 - 1.9 / 2, 1.9
    cube(ob, "right_side_carcass", (gt, Y - yF, zG + .1), (gx, (yF + Y) / 2, (zG + .1) / 2), mat, 1.1)
    _gable_frame(ob, "right_side", 1, X, yF, Y, zG + .1, mat)
    cube(ob, "left_side_carcass", (gt, yG - yF, zG + .1), (-gx, (yF + yG) / 2, (zG + .1) / 2), mat, 1.1)
    _gable_frame(ob, "left_side", -1, X, yF, yG, zG + .1, mat)
    zL = staff_h + .3            # low rear part of the left gable (3 mm lip over the worktop)
    cube(ob, "left_side_carcass_rear", (gt, Y - yG + .1, zL), (-gx, (yG - .1 + Y) / 2, zL / 2), mat, 1.1)
    _gable_frame(ob, "left_side_rear", -1, X, yG - .1, Y, zL - .1, mat, False)
    # Public fascia: plain top band with the brass service strip, reeded field below.
    cube(ob, "public_fascia", (2 * xi + .4, 2.9, zG + .05 - 6), (0, yF + 1.45, (6 + zG + .05) / 2), mat, 1.6)
    cube(ob, "counter_led_service_strip", (2 * xi - 8, .9, 1.2), (0, yF - .35, zG - 4.5), "brass", .3)
    pitch = 2.4; nr = max(3, int(2 * (xi - 4) / pitch)); rz0, rz1 = 9.0, zG - 9.0
    boxes(ob, "public_fascia_reeds",
          [((1.9, .9, rz1 - rz0), ((i - (nr - 1) / 2) * pitch, yF - .3, (rz0 + rz1) / 2)) for i in range(nr)],
          mat, 2.8, 3)
    cube(ob, "toe_plinth", (2 * xi + .4, Y - 3.5 + 38, 6.1), (0, (-38 + Y - 3.5) / 2, 3.05), hardware, 1)
    yd0 = yB - .1
    cube(ob, "bottom_deck", (2 * xi + .4, Y - 2.5 - yd0, 2), (0, (yd0 + Y - 2.5) / 2, 7), mat, 1)
    dy = Y - yd0
    for n, xx in (("bagging_divider", xb), ("centre_divider", xc)):
        cube(ob, n, (2, dy, zS + .1 - 7.9), (xx, (yd0 + Y) / 2, (7.9 + zS + .1) / 2), mat, 1)
    cube(ob, "return_side_drop", (2.5, dy, zG + .1 - 7.9), (xr0 + 1.25, (yd0 + Y) / 2, (7.9 + zG + .1) / 2), mat, 1.2)
    # One continuous staff worktop, let 1 mm into the left gable and the return panel.
    wx0, wx1 = -xi - .1, xr0 + .1
    cube(ob, "rear_staff_worktop", (wx1 - wx0, dy, top_t), ((wx0 + wx1) / 2, (yd0 + Y) / 2, staff_h - top_t / 2), top, 3)
    yr = yG - 1                  # riser back face (1 cm inside the back edge of the guest top)
    cube(ob, "guest_top_rear_riser", (xr0 + .2 - wx0, 2, zG + .05 - (staff_h - .1)),
         ((wx0 + xr0 + .2) / 2, yr - 1, (staff_h - .1 + zG + .05) / 2), mat, 1)
    # Inset fronts on the staff face (3 mm reveals), 1.9 cm thick, face at y = yf.
    yf = Y - 1.6

    def door(name, x0, x1, z0, z1, pull_x):
        cube(ob, name, (x1 - x0, 1.9, z1 - z0), ((x0 + x1) / 2, yf - .95, (z0 + z1) / 2), mat, 1)
        L = min(24.0, (z1 - z0) * .45); za, zb = z1 - 6 - L, z1 - 6
        line(ob, name + "_pull_bar", [(pull_x, yf + 1.0, za), (pull_x, yf + 1.0, zb)], 5, hardware)
        for i, pz in enumerate((za + 1.5, zb - 1.5)):
            line(ob, name + "_pull_post_%d" % i, [(pull_x, yf - .3, pz), (pull_x, yf + 1.0, pz)], 4, hardware)

    xr1 = xr0 + 2.5
    door("return_cabinet_door", xr1 + .3, xi - .3, 8.3, zG - .3, xr1 + 4.3)
    # Drawer line under the worktop over the cash and POS bays, doors below a fixed rail.
    zD0 = zS - 12.3
    cube(ob, "drawer_line_rail", (xr0 + .2 - (xb - .2), Y - .2 - yd0, 2), ((xb - .2 + xr0 + .2) / 2, (yd0 + Y - .2) / 2, zD0 - 1), mat, 1)
    for nm, x0, x1 in (("cash_bay", xb + 1.3, xc - 1.3), ("pos_bay", xc + 1.3, xr0 - .3)):
        xm = (x0 + x1) / 2
        door(nm + "_door_left", x0, xm - .15, 8.3, zD0 - 2.3, xm - 4.2)
        door(nm + "_door_right", xm + .15, x1, 8.3, zD0 - 2.3, xm + 4.2)
    cube(ob, "full_width_below_staff_shelf", (xr0 + .2 + xi + .2, Y - 3.6 - yd0, 2.1),
         ((-xi - .2 + xr0 + .2) / 2, (yd0 + Y - 3.6) / 2, staff_h * .35), mat, 1)
    # Sliding register: a steel chassis hung from the worktop underside behind a full-bay fascia.
    cxd = (xb + xc) / 2
    cash_w = min(w * .25, xc - xb - 8)
    cube(ob, "steel_cash_drawer_chassis", (cash_w, 24.2, 12.1), (cxd, Y - 15.4, zS - 5.95), hardware, 1)
    cube(ob, "cash_drawer_handle_fascia", (xc - xb - 2.6, 1.8, 11.7), (cxd, yf - .9, (zD0 + zS) / 2), hardware, .8)
    cube(ob, "cash_drawer_pull", (cash_w * .29, 1.2, 1.6), (cxd, yf + .5, (zD0 + zS) / 2), "brass", .5)
    pcx = (xc + 1.3 + xr0 - .3) / 2; pzc = (zD0 + zS) / 2
    cube(ob, "pos_bay_drawer", (xr0 - .3 - (xc + 1.3), 1.9, 11.7), (pcx, yf - .95, pzc), mat, 1)
    line(ob, "pos_bay_drawer_pull_bar", [(pcx - 9, yf + 1.0, pzc), (pcx + 9, yf + 1.0, pzc)], 5, hardware)
    for i, hx in enumerate((pcx - 7.5, pcx + 7.5)):
        line(ob, "pos_bay_drawer_pull_post_%d" % i, [(hx, yf - .3, pzc), (hx, yf + 1.0, pzc)], 4, hardware)
    # Bagging bay: open bag niche (own floor and back) over a door; hook rail under the worktop.
    zN = 8 + (zS - 8) * .56      # niche floor top
    bx0, bx1 = -xi - .2, xb - .8
    cube(ob, "bagging_transfer_shelf", (bx1 + .2 - bx0, Y - .2 - yd0, 3), ((bx0 + bx1 + .2) / 2, (yd0 + Y - .2) / 2, zN - 1.5), top, 1.0)
    cube(ob, "bagging_niche_back", (bx1 + .2 - bx0, 2, zS + .1 - (zN - .1)), ((bx0 + bx1 + .2) / 2, yr - 1, (zN - .1 + zS + .1) / 2), mat, 1)
    door("bagging_bay_door", -xi + .3, xb - 1.3, 8.3, zN - 3.3, xb - 5.5)
    cbx = (-xi + xb - 1) / 2; bw = xb - 1 + xi
    cube(ob, "bag_hook_rail", (bw * .72, 1.2, 5.0), (cbx, Y - 6, zS + .1 - 2.5), hardware, .5)
    for j in range(3):
        xx = cbx + (j - 1) * bw * .25
        line(ob, "bag_handle_hook_%d" % j,
             [(xx, Y - 6, zS - 2.6), (xx, Y - 4.9, zS - 3.3), (xx, Y - 4.7, zS - 9.5), (xx, Y - 4.2, zS - 11.2),
              (xx, Y - 3.0, zS - 11.8), (xx, Y - 1.8, zS - 11.2), (xx, Y - 1.35, zS - 9.6), (xx, Y - 1.3, zS - 8.2)],
             4.5, "brass")
    # Checkout terminal: foot plate, neck and screen standing on the staff worktop.
    px, py = (xc + 1 + xr0) / 2, 15.0
    screen_w = min(w * .23, 36)
    screen_h = max(10, min(guest_h - staff_h - 4.5, 16))
    cube(ob, "cashier_pos_screen_foot", (screen_w * .54, 12, 1.2), (px, py, staff_h + .55), hardware, .3)
    cylinder(ob, "cashier_pos_screen_neck", 1.8, 5, (px, py, staff_h + 3.5), hardware, 24, .3)
    cube(ob, "cashier_pos_screen", (screen_w, 3, screen_h), (px, py, staff_h + 5.5 + screen_h / 2), "metal_dark", 1.2)
    cube(ob, "cashier_pos_screen_front", (screen_w - 3.0, .6, screen_h - 2.4),
         (px, py + 1.7, staff_h + 5.5 + screen_h / 2), "display_gloss_black", .2)
    set_dynamic(ob,support_surfaces=[
        {"name":"guest_transaction_surface","kind":"work_surface",
         "surface_height_cm":guest_h,
         "size_cm":[round(w,2),round(yG+Y,2)],
         "center_cm":[0,round((-Y+yG)/2,2),guest_h],"max_load_kg":40},
        {"name":"staff_pos_worktop","kind":"work_surface",
         "surface_height_cm":staff_h,
         "size_cm":[round(wx1-wx0,2),round(Y-yr,2)],
         "center_cm":[round((wx0+wx1)/2,2),round((yr+Y)/2,2),staff_h],"max_load_kg":40}],
        component_rules={
         "fixed_parts":["front_guest_countertop","public_fascia","rear_staff_worktop"],
         "material_slots":{"front":"wood_or_lacquer","top":"wood_or_stone","hardware":"metal"},
         "anchor_rules":{"electrical_certification":False,
                         "customer_queue_circulation_required":True},
         "repeat_modules":["bag_handle_hook_0","bag_handle_hook_1","bag_handle_hook_2"]})
    return ob


def install(register):
    params={
        "width": number("width",220,160,310,"Full customer counter frontage cm"),
        "depth": number("depth",93,75,120,"Full counter front-to-back depth cm"),
        "guest_height": number("guest_height",110,98,115,
                              "Customer-facing counter height cm"),
        "staff_height": number("staff_height",88,77,95,
                              "Staff transaction work surface height cm"),
        "top_thickness": number("top_thickness",3.0,2.2,4.8,
                                "All solid customer worktop thickness cm"),
        "body":choice("lacquer_sage",
                      ("lacquer_sage","lacquer_cream","walnut"),"Front fascia material"),
        "top":choice("oak",("oak","walnut","lacquer_cream"),"Transaction worktop finish"),
        "hardware":choice("metal_dark",("metal_dark","metal_light"),
                          "Functional metal hardware"),
    }
    metadata={
        "bbox_cm":{"min":[-110,-46.5,0],"max":[110,46.5,110],"size":[220,93,110]},
        "mount":"floor","role":"work",
        "clearance_cm":{"front":120,"behind":110,"left":65,"right":65},
        "support_surfaces":[],
        "description":"Retail checkout carcass with a one-piece L-shaped guest top on a rear riser, reeded public fascia, framed gables, continuous lower staff worktop, enclosed return cabinet, cash drawer and doored storage bays, POS screen, bagging niche with a bag hook rail and recessed plinth."}
    register("checkout_counter","staff_return",staff_return,params,metadata,
      [{"relation":"floor","description":
        "Staff remains at rear, public queue in front. Electrical and accessible service heights require local compliance verification."}],
      catalog_label_params=["width","depth","guest_height","staff_height","body"])
