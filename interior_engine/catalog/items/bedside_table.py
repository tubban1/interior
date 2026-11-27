"""Single-drawer bedside table with a real open lower niche, drawer box, rear wall,
recessed finger pull and four separate legs. Original deterministic casework in cm.
Drawer is a static closed representation, not a verified animated slide mechanism.
"""
from interior_engine.catalog.modeling import root, cube
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic

WOODS=("oak","walnut","dark_wood","lacquer_cream","lacquer_sage")
ACCENTS=("brass","metal_dark","metal_light")

def drawer(p):
    r=root("bedside_table_drawer")
    w=float(p["width"]);d=float(p["depth"]);h=float(p["height"])
    leg=float(p["leg_height"]);drawer_h=float(p["drawer_height"])
    wood=p["body"];accent=p["hardware"]
    panel=1.8; back=.9; top=2.4
    base_z=leg
    top_z=h-top
    interior_h=top_z-base_z-panel
    if drawer_h>interior_h-10:
        raise ValueError("Drawer cannot leave adequate open niche clearance")
    # Separate load-bearing carcass, not a solid box with painted drawer.
    cube(r,"top_board",(w,d,top),(0,0,h-top/2),wood,bevel_mm=2)
    for s,label in ((-1,"left"),(1,"right")):
        cube(r,"side_"+label,(panel,d,top_z-base_z),(s*(w-panel)/2,0,(top_z+base_z)/2),wood,bevel_mm=1.5)
    cube(r,"bottom_board",(w-2*panel,d-back,panel),(0,-back/2,base_z+panel/2),wood,bevel_mm=1.2)
    cube(r,"back_panel",(w-2*panel,back,top_z-base_z),(0,(d-back)/2,(top_z+base_z)/2),wood,bevel_mm=.8)
    drawer_bottom=top_z-drawer_h
    cube(r,"drawer_separator",(w-2*panel,d-back,panel),(0,-back/2,drawer_bottom),wood,bevel_mm=.9)
    # A physical, inset closed drawer box: distinct bottom, side and rear pieces.
    drawer_depth=d-5.5
    drawer_width=w-2*panel-1.1
    inner_h=drawer_h-2.0
    cy=-1.3
    cube(r,"drawer_box_bottom",(drawer_width,drawer_depth,1.1),(0,cy,drawer_bottom+1.1),wood,bevel_mm=.6)
    for s,label in ((-1,"left"),(1,"right")):
        cube(r,"drawer_box_side_"+label,(1.1,drawer_depth,inner_h-1.1),
             (s*(drawer_width-1.1)/2,cy,drawer_bottom+1.1+(inner_h-1.1)/2),wood,bevel_mm=.6)
    cube(r,"drawer_box_rear",(drawer_width-2.2,1.1,inner_h-1.1),
         (0,cy+drawer_depth/2-.55,drawer_bottom+1.1+(inner_h-1.1)/2),wood,bevel_mm=.6)
    # 2026-11-14 form QA: the front used to sit 1.25 cm proud with a 0.8 cm gap under the top,
    # reading as an ajar drawer. It is now truly inset: its face is flush with the carcass front
    # (y=-d/2), with an even 2 mm reveal to the top board, the sides and the separator.
    front_t=1.6
    front_y=-d/2+front_t/2
    front_z0=drawer_bottom+panel/2+.2; front_z1=top_z-.2
    cube(r,"drawer_inset_front",(w-2*panel-.4,front_t,front_z1-front_z0),
         (0,front_y,(front_z0+front_z1)/2),wood,bevel_mm=1.0)
    # Real horizontal pull, not a black decal. Brass/dark bar on two standoffs from the face.
    pull_z=drawer_bottom+drawer_h*.52
    pull_y=-d/2-1.6
    cube(r,"drawer_pull_bar",(min(w*.35,18),1.1,.9),(0,pull_y,pull_z),accent,bevel_mm=.8)
    for s,label in ((-1,"left"),(1,"right")):
        cube(r,"pull_mount_"+label,(.8,1.5,.8),(s*min(w*.14,7),-d/2-.75,pull_z),accent,bevel_mm=.3)
    # Actual visible lower niche. Independent four tapered-looking rectangular legs.
    for s,label in ((-1,"left"),(1,"right")):
        for t,edge in ((-1,"front"),(1,"rear")):
            cube(r,"leg_"+label+"_"+edge,(3.5,3.5,leg),
                 (s*(w/2-3.1),t*(d/2-3.1),leg/2),wood,bevel_mm=1.1)
    set_dynamic(r,support_surfaces=[
        {"name":"top","kind":"shelf","surface_height_cm":h,
         "size_cm":[w,d],"center_cm":[0,0,h],"max_load_kg":8},
        {"name":"lower_niche","kind":"shelf","surface_height_cm":base_z+panel,
         "size_cm":[w-2*panel,d-back],"center_cm":[0,-back/2,base_z+panel],
         "max_load_kg":5}],
      component_rules={
        "fixed_parts":["drawer_inset_front","drawer_box_bottom","drawer_box_rear","back_panel"],
        "stretch_zone":["top_board","bottom_board","drawer_separator","drawer_box_bottom"],
        "reposition_supports":["leg_left_front","leg_left_rear","leg_right_front","leg_right_rear"],
        "material_slots":{"casework":"wood_or_lacquer","drawer":"wood_or_lacquer","pull":"metal"},
        "anchor_rules":{"floor_contact":[0,0,0],"top_center":[0,0,h],
                        "drawer_pull":[0,pull_y,pull_z],
                        "open_niche":[0,-d/2,base_z+panel],
                        "drawer_travel_verified":False,
                        "wall_anchor_engineering_verified":False}})
    return r

def install(register):
    p={
      "width":number("width",48,38,65,"Overall bedside case width in cm"),
      "depth":number("depth",38,32,48,"Overall depth in cm"),
      "height":number("height",56,46,68,"Top surface height in cm"),
      "leg_height":number("leg_height",13,9,18,"Under-case leg height in cm"),
      "drawer_height":number("drawer_height",17,12,22,"Single upper drawer face height in cm"),
      "body":choice("oak",WOODS,"Carcass, legs and drawer finish"),
      "hardware":choice("brass",ACCENTS,"Drawer pull and mounts")}
    md={"bbox_cm":{"min":[-24,-20.7,0],"max":[24,19,56],"size":[48,39.7,56]},
        "mount":"floor","role":"bedside_storage",
        "clearance_cm":{"front":55,"side":10,"behind":5},
        "support_surfaces":[{"name":"top","kind":"shelf","surface_height_cm":56,
                            "size_cm":[48,38],"center_cm":[0,0,56],"max_load_kg":8}],
        "description":"Compact nightstand with actual single inset drawer, independent drawer box, open lower niche and four legs. Drawer static, no load or anti-tip certification."}
    register("bedside_table","drawer",drawer,p,md,[
      {"relation":"beside","description":"Beside bed, top close to mattress height; keep drawer-front reach clear.","room_functions":["bedroom","multi_use"]},
      {"relation":"floor","description":"All four legs contact the floor; check anti-tip and drawer loading separately."}],
      catalog_label_params=["width","height","drawer_height"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_open(params):
    return _group05_create(464, params)
