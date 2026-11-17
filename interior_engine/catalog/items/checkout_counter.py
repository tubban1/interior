"""Retail cashwrap checkout with separate customer counter and staff return.

Every dimension is an editable native parameter. The physical transaction
front, bagging station, cash till, POS screen and lateral staff return
make this distinguishable from a generic home desk or plain rectangular box.
"""
from interior_engine.catalog.modeling import root, cube, cylinder, line
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic


def staff_return(p):
    """2026-11-17 repair round 4 (reviewer: loose return drop panel, hovering return top on a
    post, detached fascia, floating drawer/screen/bagging shelf, invisible glass).
    One closed carcass: two full-height gables, a public fascia between them, a dark recessed
    plinth and a bottom deck. Behind the fascia the staff worktop sits on two bay dividers and a
    return panel; a rear riser carries the high guest top on the worktop. The right-hand L return
    is a guest-height top over an enclosed return cabinet (door on the staff face). The bagging
    station is a stepped-down shelf in the left bay with bag hooks; the cash drawer hangs under
    the worktop and the POS screen stands on it. No clear glass (screen face is gloss display).
    Neighbouring parts overlap 0.05-0.2 cm so nothing floats and no faces sit back to back."""
    ob = root("checkout_counter_staff_return")
    w, d = p["width"], p["depth"]
    guest_h, staff_h = p["guest_height"], p["staff_height"]
    top_t = p["top_thickness"]
    mat, top, hardware = p["body"], p["top"], p["hardware"]
    X, Y = w / 2, d / 2
    xi = X - 2.7                 # inner face of the 2.7 cm gables
    yF = -Y + 2.5                # public fascia front face (guest top overhangs 2.5 cm)
    yB = yF + 2.9                # fascia back face
    yG = -Y + d * .36            # back edge of the guest transaction top
    zG = guest_h - top_t         # underside of guest top / return top
    zS = staff_h - top_t         # underside of staff worktop
    # Public side is -Y; checkout operator stands on the +Y side.
    cube(ob, "front_guest_countertop", (w, yG + Y, top_t), (0, (-Y + yG) / 2, guest_h - top_t / 2), top, 3)
    for s, n in ((-1, "left"), (1, "right")):
        cube(ob, n + "_side_carcass", (2.7, Y - yF, zG + .1), (s * (X - 1.35), (yF + Y) / 2, (zG + .1) / 2), mat, 1.1)
    cube(ob, "public_fascia", (2 * xi + .4, 2.9, zG + .05 - 6), (0, yF + 1.45, (6 + zG + .05) / 2), mat, 1.6)
    cube(ob, "counter_led_service_strip", (2 * xi - 24, .9, 1.2), (0, yF - .35, guest_h * .62), "brass", .3)
    cube(ob, "toe_plinth", (2 * xi + .4, Y - 3.5 + 38, 6.1), (0, (-38 + Y - 3.5) / 2, 3.05), hardware, 1)
    yd0 = yB - .1
    cube(ob, "bottom_deck", (2 * xi + .4, Y - 2.5 - yd0, 2), (0, (yd0 + Y - 2.5) / 2, 7), mat, 1)
    # bays: bagging (left) | cash drawer | POS, then the enclosed L-return cabinet on the right
    xb = -X + w * .22            # bagging bay divider
    xr0 = X - w * .15            # return panel (left face)
    xc = (xb + xr0) / 2          # centre divider
    dy = Y - yd0
    for n, xx in (("bagging_divider", xb), ("centre_divider", xc)):
        cube(ob, n, (2, dy, zS + .1 - 7.9), (xx, (yd0 + Y) / 2, (7.9 + zS + .1) / 2), mat, 1)
    cube(ob, "return_side_drop", (2.5, dy, zG + .1 - 7.9), (xr0 + 1.25, (yd0 + Y) / 2, (7.9 + zG + .1) / 2), mat, 1.2)
    cube(ob, "rear_staff_worktop", (xr0 + .1 - (xb - 1), dy, top_t),
         ((xb - 1 + xr0 + .1) / 2, (yd0 + Y) / 2, staff_h - top_t / 2), top, 3)
    zb1 = staff_h - 9            # bagging shelf top (stepped 9 cm below the worktop)
    cube(ob, "bagging_transfer_shelf", (xb + xi + .2, dy, 3), ((-xi - .2 + xb) / 2, (yd0 + Y) / 2, zb1 - 1.5), top, 1.0)
    yr = yG - 1                  # rear riser back face (under the guest top's back edge)
    cube(ob, "guest_top_rear_riser", (xr0 + .2 - (xb - 1), 2, zG + .05 - (staff_h - .1)),
         ((xb - 1 + xr0 + .2) / 2, yr - 1, (staff_h - .1 + zG + .05) / 2), mat, 1)
    cube(ob, "bagging_rear_riser", (xb - .8 + xi + .2, 2, zG + .05 - (zb1 - .1)),
         ((-xi - .2 + xb - .8) / 2, yr - 1, (zb1 - .1 + zG + .05) / 2), mat, 1)
    cube(ob, "raised_right_customer_service_return", (X - xr0, Y - yG, top_t),
         ((xr0 + X) / 2, (yG + Y) / 2, guest_h - top_t / 2), top, 2.4)
    xr1 = xr0 + 2.5
    yf = Y - 1.6                 # inset staff-face front plane
    cube(ob, "return_cabinet_door", (xi - .3 - (xr1 + .3), 1.9, zG - .3 - 8.3),
         ((xr1 + .3 + xi - .3) / 2, yf - .95, (8.3 + zG - .3) / 2), mat, 1)
    dx = xr1 + 4
    line(ob, "return_door_pull_bar", [(dx, yf + 1.0, zG - 32), (dx, yf + 1.0, zG - 8)], 5, hardware)
    for i, pz in enumerate((zG - 30.5, zG - 9.5)):
        line(ob, "return_door_pull_post_%d" % i, [(dx, yf - .3, pz), (dx, yf + 1.0, pz)], 4, hardware)
    cube(ob, "full_width_below_staff_shelf", (xr0 + .2 + xi + .2, Y - 3 - yd0, 2.1),
         ((-xi - .2 + xr0 + .2) / 2, (yd0 + Y - 3) / 2, staff_h * .35), mat, 1)
    # Sliding register: a steel chassis hung from the worktop underside with its own fascia/pull.
    cxd = (xb + xc) / 2
    cash_w = min(w * .25, xc - xb - 8)
    cube(ob, "steel_cash_drawer_chassis", (cash_w, 24.2, 12.1), (cxd, Y - 15.4, zS - 5.95), hardware, 1)
    cube(ob, "cash_drawer_handle_fascia", (cash_w, 1.8, 11.6), (cxd, Y - 2.5, zS - 6), hardware, .8)
    cube(ob, "cash_drawer_pull", (cash_w * .29, 1.2, 1.6), (cxd, Y - 1.0, zS - 6), "brass", .5)
    # Checkout terminal: foot plate, neck and screen standing on the staff worktop.
    px, py = (xc + 1 + xr0) / 2, 15.0
    screen_w = min(w * .23, 36)
    screen_h = max(10, min(guest_h - staff_h - 4.5, 16))
    cube(ob, "cashier_pos_screen_foot", (screen_w * .54, 12, 1.2), (px, py, staff_h + .55), hardware, .3)
    cylinder(ob, "cashier_pos_screen_neck", 1.8, 5, (px, py, staff_h + 3.5), hardware, 24, .3)
    cube(ob, "cashier_pos_screen", (screen_w, 3, screen_h), (px, py, staff_h + 5.5 + screen_h / 2), "metal_dark", 1.2)
    cube(ob, "cashier_pos_screen_front", (screen_w - 3.0, .6, screen_h - 2.4),
         (px, py + 1.7, staff_h + 5.5 + screen_h / 2), "display_gloss_black", .2)
    # Bag hooks hang from the bagging shelf's staff edge.
    for j, xx in enumerate((-xi + 10, xb - 10)):
        line(ob, "bag_handle_hook_%d" % j,
             [(xx, Y - 2, zb1 - 1.5), (xx, Y - 2, zb1 - 9), (xx, Y - .9, zb1 - 10.5), (xx, Y - .7, zb1 - 8.5)],
             2.5, hardware)
    set_dynamic(ob,support_surfaces=[
        {"name":"guest_transaction_surface","kind":"work_surface",
         "surface_height_cm":guest_h,
         "size_cm":[round(w,2),round(yG+Y,2)],
         "center_cm":[0,round((-Y+yG)/2,2),guest_h],"max_load_kg":40},
        {"name":"staff_pos_worktop","kind":"work_surface",
         "surface_height_cm":staff_h,
         "size_cm":[round(xr0+.1-(xb-1),2),round(Y-yr,2)],
         "center_cm":[round((xb-1+xr0+.1)/2,2),round((yr+Y)/2,2),staff_h],"max_load_kg":40}],
        component_rules={
         "fixed_parts":["front_guest_countertop","public_fascia",
                         "rear_staff_worktop","raised_right_customer_service_return"],
         "material_slots":{"front":"wood_or_lacquer","top":"wood_or_stone","hardware":"metal"},
         "anchor_rules":{"electrical_certification":False,
                         "customer_queue_circulation_required":True},
         "repeat_modules":["bag_handle_hook_0","bag_handle_hook_1"]})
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
        "description":"Retail checkout carcass with high guest transaction top on a rear riser, lower staff worktop, guest-height L return over an enclosed return cabinet, hung cash drawer, POS screen, stepped bagging shelf with bag hooks and recessed plinth."}
    register("checkout_counter","staff_return",staff_return,params,metadata,
      [{"relation":"floor","description":
        "Staff remains at rear, public queue in front. Electrical and accessible service heights require local compliance verification."}],
      catalog_label_params=["width","depth","guest_height","staff_height","body"])
