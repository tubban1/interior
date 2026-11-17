"""Indoor café order and service counter, staff/customer functional faces."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

def order_service(p):
    ob=root("cafe_order_counter_order_service")
    w,d,h=p["width"],p["depth"],p["height"]
    body=p["body"]; top=p["top"]; metal=p["trim"]
    cube(ob,"base",(w-8,d-8,8),(0,0,4),body,.5)
    cube(ob,"front_cladding",(w,3,h-8),(0,-d/2+1.5,(h+8)/2),body,.4)
    for s in (-1,1):
        cube(ob,"side_panel_"+str(s),(3,d-4,h-8),(s*(w/2-1.5),1,(h+8)/2),body,.4)
    cube(ob,"service_counter",(w,d,3),(0,0,h-1.5),top,.5)
    cube(ob,"staff_worktop",(w-10,26,2.5),(0,d/2-14,h-17),top,.4)
    cube(ob,"under_counter_shelf",(w-12,28,2),(0,d/2-17,37),body,.4)
    for s in (-1,1):
        cube(ob,"shelf_support_"+str(s),(2,28,32),(s*(w/2-8),d/2-17,22),metal,.4)
    cube(ob,"customer_kick_plate",(w-12,1.5,8),(0,-d/2+2,12),metal,.4)
    # A raised POS platform is distinct from the lower staff prep surface.
    cube(ob,"pos_riser",(32,25,7),(w/2-24,0,h+3.5),metal,.5)
    cube(ob,"pos_platform",(34,27,2),(w/2-24,0,h+8),top,.4)
    set_dynamic(ob,component_rules={"fixed_parts":["front_cladding","side_panel_-1","side_panel_1"],"stretch_zone":["service_counter","staff_worktop"],"material_slots":{"body":"cabinet_body","top":"food_service_counter","trim":"kick_plate"},"anchor_rules":{"floor_contact":"base","customer_face":"negative_y","staff_face":"positive_y","food_contact_certified":False}},support_surfaces=[{"name":"service_counter","kind":"counter","surface_height_cm":h,"size_cm":[w,d],"center_cm":[0,0,h],"max_load_kg":10}])
    return ob

def install(register):
    p={"width":number("width",180,120,260,"Overall width cm"),"depth":number("depth",75,65,100,"Overall depth cm"),"height":number("height",100,85,115,"Service counter height cm"),"body":choice("oak",("oak","walnut","lacquer_cream"),"Cabinet body"),"top":choice("stone_light",("stone_light","marble_white","oak"),"Worktop finish"),"trim":choice("metal_dark",("metal_dark","metal_light"),"Metal fittings")}
    m={"bbox_cm":{"min":[-90,-37.5,0],"max":[90,37.5,109],"size":[180,75,109]},"mount":"floor","role":"hospitality","clearance_cm":{"front":100,"behind":100,"left":40,"right":40},"support_surfaces":[],"description":"Indoor café order-service counter with separate customer fascia, staff worktop, POS riser, storage shelf and kick plate. Static model, not food-contact certified."}
    register("cafe_order_counter","order_service",order_service,p,m,[{"relation":"floor","description":"Maintain customer queuing space and staff service aisle."}],catalog_label_params=["width","depth","height"])
