"""Retail cashwrap checkout with separate customer counter and staff return.

Every dimension is an editable native parameter. The physical transaction
front, bagging station, cash till, POS screen and lateral staff return
make this distinguishable from a generic home desk or plain rectangular box.
"""
from interior_engine.catalog.modeling import root, cube, soft, line
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic


def staff_return(p):
    ob = root("checkout_counter_staff_return")
    w, d = p["width"], p["depth"]
    guest_h, staff_h = p["guest_height"], p["staff_height"]
    top_t = p["top_thickness"]
    mat, top, hardware = p["body"], p["top"], p["hardware"]
    # Public side is -Y; checkout operator stands on the +Y side.
    cube(ob,"front_guest_countertop",
         (w, d*.36, top_t), (0, -d*.32, guest_h-top_t/2), top, 3)
    cube(ob,"rear_staff_worktop",
         (w*.90, d*.43, top_t),
         (-w*.025, d*.245, staff_h-top_t/2), top, 3)
    cube(ob,"public_fascia",
         (w*.98, 2.9, guest_h-top_t-5),
         (0, -d*.485, (guest_h-top_t-5)/2+3), mat, 1.6)
    for s,n in ((-1,"left"),(1,"right")):
        cube(ob,n+"_side_carcass",
             (2.7,d*.80,staff_h-top_t-5),
             (s*(w/2-1.35),0,(staff_h-top_t-5)/2+4),
             mat,1.1)
        cube(ob,n+"_toe_plinth",(11,d*.72,5.8),
             (s*(w/2-10),d*.09,2.9),hardware,1)
    cube(ob,"full_width_below_staff_shelf",
         (w*.87,d*.34,2.1),(0,d*.16,staff_h*.35),mat,1)
    # Offset worktop return creates a true L-shaped staff circulation/handling area.
    return_x=w*.35
    cube(ob,"raised_right_customer_service_return",
         (w*.21,d*.35,top_t),
         (return_x,d*.295,guest_h-top_t/2),top,2.4)
    cube(ob,"return_side_drop",
         (w*.17,2.0,guest_h*.63),
         (return_x,d*.47,guest_h*.315),mat,1.2)
    # Sliding register is represented by a distinct physical tray and fascia,
    # not a printed decal on the counter.
    cash_w=w*.25
    cube(ob,"steel_cash_drawer_chassis",
         (cash_w,d*.24,12),(-w*.25,d*.19,staff_h-12),hardware,1)
    cube(ob,"cash_drawer_handle_fascia",
         (cash_w-4,1.6,6),
         (-w*.25,d*.07,staff_h-10),hardware,.8)
    cube(ob,"cash_drawer_pull",
         (cash_w*.29,2.4,1.6),
         (-w*.25,d*.045,staff_h-10), "brass",.5)
    # Checkout terminal is an actual separate monitor with grounded stand.
    screen_w=min(w*.23,36)
    # Counter heights vary independently. A compact terminal may project above
    # the visitor ledge; its physical screen must never have negative height.
    screen_h=max(10,min(guest_h-staff_h-4,15))
    cube(ob,"cashier_pos_screen",
         (screen_w,2.6,screen_h),
         (w*.24,d*.23,staff_h+screen_h/2+1.0),
         "metal_dark",1.2)
    cube(ob,"cashier_pos_screen_front",
         (screen_w-3.0,.5,max(4,screen_h-2.4)),
         (w*.24,d*.23-1.6,staff_h+screen_h/2+1.0),
         "glass",.5)
    cube(ob,"cashier_pos_screen_foot",
         (screen_w*.54,9,1.0),
         (w*.24,d*.25,staff_h+.5),hardware,.3)
    # Shopper bagging ledge remains independent and visibly stepped.
    cube(ob,"bagging_transfer_shelf",
         (w*.24,d*.24,2.5),
         (-w*.35,-d*.31,staff_h-4),
         mat,1.0)
    for j in range(2):
        xx=-w*.43+j*w*.13
        line(ob,"bag_handle_hook_%d"%j,
             [(xx,-d*.47,staff_h*.77),
              (xx,-d*.49,staff_h*.71),
              (xx+3,-d*.49,staff_h*.71)],
             2.2,hardware)
    cube(ob,"counter_led_service_strip",
         (w*.75,1.1,1.0),(0,-d*.5,guest_h*.65),
         "lacquer_cream",.3)
    set_dynamic(ob,support_surfaces=[
        {"name":"guest_transaction_surface","kind":"work_surface",
         "surface_height_cm":guest_h,
         "size_cm":[w-8,d*.36-6],
         "center_cm":[0,-d*.32,guest_h],"max_load_kg":40},
        {"name":"staff_pos_worktop","kind":"work_surface",
         "surface_height_cm":staff_h,
         "size_cm":[w*.86,d*.40],
         "center_cm":[-w*.025,d*.245,staff_h],"max_load_kg":40}],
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
        "description":"Retail checkout with stepped guest and staff countertops, L return, sliding cash drawer, POS screen, independent bagging area and customer queue circulation."}
    register("checkout_counter","staff_return",staff_return,params,metadata,
      [{"relation":"floor","description":
        "Staff remains at rear, public queue in front. Electrical and accessible service heights require local compliance verification."}],
      catalog_label_params=["width","depth","guest_height","staff_height","body"])
