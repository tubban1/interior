"""Original five-drawer tall chest with individually constructed drawer boxes and safety warnings.
Static closed drawers; no anti-tip/load-bearing certification.
"""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

WOODS=("oak","walnut","dark_wood","lacquer_cream","lacquer_sage")
METALS=("brass","metal_dark","metal_light")

def tall(p):
    r=root("chest_of_drawers_tall")
    w=float(p["width"]);d=float(p["depth"]);h=float(p["height"])
    n=int(p["drawer_count"]);toe=float(p["toe_kick_height"]);body=p["body"];hardware=p["hardware"]
    side=1.8;top=2.4;back=.9;gap=.42
    inner_top=h-top-1.8
    usable=inner_top-toe-1.4
    pitch=usable/n
    if pitch<13 or w<45 or d<32:raise ValueError("Unsafe chest/drawer proportions")
    # Profiled top: overhangs the drawer fronts (no exposed slot above the
    # top drawer), rounded thumbnail edge plus a stepped sub-moulding.
    over=2.2;mould=1.2
    cube(r,"top_panel",(w,d+over,top),(0,-over/2,h-top/2),body,bevel_mm=6)
    cube(r,"top_moulding",(w-1.2,d+1.0,mould),(0,-.5,h-top-mould/2+.05),body,bevel_mm=4)
    # Wooden front rail closes the carcass between the moulding and top drawer.
    cube(r,"top_front_rail",(w-2*side,2,1.9),(0,-d/2+1,h-top-.95),body,bevel_mm=.5)
    for sign,lab in ((-1,"left"),(1,"right")):
        cube(r,"carcass_"+lab,(side,d,h-toe-top),(sign*(w-side)/2,0,(h+toe-top)/2),body,bevel_mm=3)
        # Rounded front edge-banding stile profiles the side panel edge.
        cube(r,"side_stile_"+lab,(side,1.4,h-toe-top-mould),
             (sign*(w-side)/2,-d/2-.2,(h+toe-top-mould)/2),body,bevel_mm=5)
    cube(r,"back_panel",(w-2*side,back,h-toe-top),(0,(d-back)/2,(h+toe-top)/2),body,bevel_mm=.6)
    cube(r,"bottom_panel",(w-2*side,d-back,1.8),(0,-back/2,toe+1),body,bevel_mm=.8)
    cube(r,"recessed_toe_kick",(w-8,1.7,toe),(0,-d/2+5,toe/2),body,bevel_mm=.7)
    cube(r,"toe_rear_support",(w-8,1.7,toe),(0,d/2-5,toe/2),body,bevel_mm=.7)
    for i in range(n):
        lo=toe+1.8+i*pitch
        face_h=pitch-gap
        front_y=-d/2-.4
        cube(r,f"drawer_{i+1}_face",(w-2*side-.7,1.65,face_h),(0,front_y,lo+pitch/2),body,bevel_mm=1.3)
        boxw=w-2*side-2.2;boxd=d-7;boxh=max(6,face_h-2.8)
        cy=-.2;z=lo+1.2
        cube(r,f"drawer_{i+1}_floor",(boxw,boxd,1),(0,cy,z),body,bevel_mm=.4)
        for s,side_name in ((-1,"left"),(1,"right")):
            cube(r,f"drawer_{i+1}_{side_name}_wall",(1,boxd,boxh),
                 (s*(boxw-1)/2,cy,z+boxh/2),body,bevel_mm=.35)
        cube(r,f"drawer_{i+1}_rear_wall",(boxw-2,1,boxh),(0,cy+boxd/2-.5,z+boxh/2),body,bevel_mm=.35)
        pull_z=lo+pitch/2
        cube(r,f"drawer_{i+1}_handle",(min(22,w*.33),1.1,.9),(0,front_y-1.4,pull_z),hardware,bevel_mm=.7)
        for s,label in ((-1,"left"),(1,"right")):
            cube(r,f"drawer_{i+1}_handle_mount_{label}",(.8,1.4,.8),
                 (s*min(8,w*.12),front_y-.9,pull_z),hardware,bevel_mm=.25)
        if i<n-1:
            cube(r,f"carcass_rail_{i+1}",(w-2*side,2,1.8),(0,-d/2+3,lo+pitch),body,bevel_mm=.5)
    set_dynamic(r,support_surfaces=[{"name":"top","kind":"shelf","surface_height_cm":h,
         "size_cm":[w,d],"center_cm":[0,0,h],"max_load_kg":5}],
         component_rules={"fixed_parts":["top_panel","top_moulding","top_front_rail","back_panel","bottom_panel","recessed_toe_kick"],
         "repeat_modules":[f"drawer_{i+1}_face" for i in range(n)],
         "stretch_zone":["top_panel","bottom_panel","back_panel"],
         "reposition_supports":[f"carcass_rail_{i+1}" for i in range(n-1)],
         "material_slots":{"casework":"wood_or_lacquer","handles":"metal"},
         "anchor_rules":{"floor_contact":[0,0,0],"top_center":[0,0,h],
             "drawer_travel_verified":False,"wall_anchor_engineering_verified":False,
             "anti_tip_required":True}})
    return r

def install(register):
    params={"width":number("width",78,55,110,"Tall chest width cm"),
      "depth":number("depth",44,36,55,"Carcass depth cm"),
      "height":number("height",115,90,150,"Overall tall chest height cm"),
      "drawer_count":{"type":"integer","default":5,"minimum":4,"maximum":6,
                      "description":"Number of real stacked drawer boxes","unit":"unitless"},
      "toe_kick_height":number("toe_kick_height",8,5,12,"Recessed plinth height cm"),
      "body":choice("oak",WOODS,"Carcass and drawer material"),
      "hardware":choice("brass",METALS,"Independent metal handles")}
    md={"bbox_cm":{"min":[-39,-24,0],"max":[39,22,115],"size":[78,46,115]},
      "mount":"floor","role":"vertical_drawer_storage",
      "clearance_cm":{"front":75,"side":15,"behind":5},
      "support_surfaces":[{"name":"top","kind":"shelf","surface_height_cm":115,
         "size_cm":[78,44],"center_cm":[0,0,115],"max_load_kg":5}],
      "description":"Original tall 5-drawer cabinet, distinct drawer boxes and front panels; static drawers. Tall cabinet must be wall-anchored and assessed for anti-tip safety. Not certified."}
    register("chest_of_drawers","tall",tall,params,md,[
      {"relation":"against_wall","description":"Wall attachment and anti-tip inspection required; reserve drawer-front travel space.",
       "room_functions":["bedroom","multi_use","hallway"]},
      {"relation":"floor","description":"Full recessed plinth contacts floor; not approved for child climbing.",
       "room_functions":["bedroom","multi_use"]}],
      catalog_label_params=["width","height","drawer_count"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_wide(params):
    return _group05_create(345, params)
