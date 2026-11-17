"""Freestanding double-sided office stationery island with open cubbies."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

def multi_cubby(p):
    ob=root("office_supply_island_multi_cubby")
    w,d,h=p["width"],p["depth"],p["height"]
    shell=p["shell"]; edge=p["edge"]
    t=2.4; z0=9; top=h-3
    cube(ob,"plinth",(w-8,d-8,z0),(0,0,z0/2),edge,.6)
    cube(ob,"bottom_deck",(w,d,t),(0,0,z0+t/2),shell,.4)
    cube(ob,"top_counter",(w,d,3),(0,0,h-1.5),edge,.6)
    for side in (-1,1):
        cube(ob,("left" if side<0 else "right")+"_side",(t,d,top-z0),(side*(w/2-t/2),0,(top+z0)/2),shell,.4)
    # A structural spine separates two independently accessible storage faces.
    cube(ob,"center_spine",(w-2*t,t,top-z0),(0,0,(top+z0)/2),shell,.4)
    n=int(p["columns"])
    for j in range(1,n):
        x=-w/2+j*w/n
        for side in (-1,1):
            y=side*(d/4+t/4)
            cube(ob,f"divider_{j}_{side}",(t,d/2-t,top-z0-t),(x,y,(top+z0)/2),shell,.25)
    for row in range(1,int(p["rows"])):
        z=z0+(top-z0)*row/int(p["rows"])
        for side in (-1,1):
            cube(ob,f"shelf_{row}_{side}",(w-2*t,d/2-t,t),(0,side*(d/4+t/4),z),shell,.35)
    # Individual low label rails make the compartments legible.
    for side in (-1,1):
        for j in range(n):
            x=-w/2+(j+.5)*w/n
            cube(ob,f"label_{side}_{j}",(w/n*.56,0.7,1.4),(x,side*(d/2-.35),h-5),edge,.2)
    set_dynamic(ob,component_rules={"fixed_parts":["center_spine","plinth"],"stretch_zone":["top_counter","bottom_deck","center_spine"],"material_slots":{"shell":"cabinet_body","edge":"counter_and_labels"},"anchor_rules":{"floor_contact":"plinth","double_access":True,"load_rating":"not_certified"}},support_surfaces=[{"name":"top_counter","kind":"storage","surface_height_cm":h,"size_cm":[w,d],"center_cm":[0,0,h],"max_load_kg":10}])
    return ob

def install(register):
    p={"width":number("width",140,100,200,"Overall width cm"),"depth":number("depth",70,55,95,"Overall depth cm"),"height":number("height",110,85,145,"Overall height cm"),"columns":{"type":"integer","default":3,"minimum":2,"maximum":5,"unit":"count","description":"Cubby columns on each face"},"rows":{"type":"integer","default":3,"minimum":2,"maximum":4,"unit":"count","description":"Cubby rows on each face"},"shell":choice("oak",("oak","walnut","lacquer_cream"),"Cabinet finish"),"edge":choice("metal_dark",("metal_dark","metal_light"),"Counter and label trim")}
    m={"bbox_cm":{"min":[-70,-35,0],"max":[70,35,110],"size":[140,70,110]},"mount":"floor","role":"office","clearance_cm":{"front":90,"behind":90,"left":50,"right":50},"support_surfaces":[],"description":"Freestanding double-sided open stationery storage island, with cubby dividers, shelves, counter and label strips; static furniture, not load-certified."}
    register("office_supply_island","multi_cubby",multi_cubby,p,m,[{"relation":"floor","description":"Leave access aisles on both open faces."}],catalog_label_params=["width","depth","height","columns","rows"])
