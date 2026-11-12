"""Entry bench with a real open shoe rack and configurable 1-3-seat structure.

Distinct from a stool: long seating plank, distributed rack slats, fixed-section
legs, width-driven centre supports after 130 cm, and an actual shoe support shelf.
All dimensions in cm, all geometry emitted in Blender metres. Surface slots are
identified by stable part names for future Three.js assembly.
"""
from interior_engine.catalog.modeling import root,cube,soft,tapered_leg
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

WOODS=("oak","walnut","dark_wood")
TOP_MATS=("oak","walnut","linen_oat","fabric_clay","sofa_fabric")

def entry(p):
    r=root("bench_entry")
    w=float(p["width"]);d=float(p["depth"]);h=float(p["height"])
    wood=p["frame"];top=p["seat_material"]
    seat_t=5.5 if top not in WOODS else 4
    under=h-seat_t
    # Seat slab respects width/depth while hardware thickness stays fixed.
    if top in WOODS:
        cube(r,"seat_panel",(w,d,seat_t),(0,0,h-seat_t/2),top,bevel_mm=6)
    else:
        soft(r,"seat_cushion",(w,d,seat_t),(0,0,h-seat_t/2),top,round_cm=2.3)
    lx=w/2-5.7;ly=d/2-5
    leg_top=under-2.5
    for i,x in enumerate((-lx,lx)):
        for j,y in enumerate((-ly,ly)):
            tapered_leg(r,"leg_%d_%d"%(i,j),4.5,3.0,leg_top,(x,y,leg_top/2),wood,vertices=12)
    # Lower shoe shelf: plank slats with physical gaps in depth. This is a new
    # functional structure, not a simple scale variant of a stool.
    rack_z=15
    rack_y=d/2-8
    # 2026-11-12 task23 P2 (QA: shoe_slat_01/02 floated ~4.8 cm from any part): two side
    # stretchers run front-to-back between each pair of legs (tenoned into the legs) and every
    # slat rests on them with 1.3 cm end bearing.
    for s,side in ((-1,"left"),(1,"right")):
        cube(r,"shoe_rack_stretcher_"+side,(2.6,2*ly,3.0),(s*lx,0,rack_z-.9-1.5),wood,bevel_mm=1.0)
    for j in range(4):
        y=-rack_y+(2*rack_y*j/3)
        cube(r,"shoe_slat_%02d"%j,(2*lx,3.2,1.8),(0,y,rack_z),wood,bevel_mm=1.3)
    # Keep fixed-thickness structural rails underneath the wide top.
    for s,side in ((-1,"left"),(1,"right")):
        cube(r,"front_rail_"+side,(w/2-4,2.6,6),(s*(w/4-1),-ly,under-3),wood,bevel_mm=1.3)
        cube(r,"rear_rail_"+side,(w/2-4,2.6,6),(s*(w/4-1),ly,under-3),wood,bevel_mm=1.3)
    if w>=130:
        # Extra centre supports appear only above the tested span threshold.
        for j,y in enumerate((-ly,ly)):
            tapered_leg(r,"center_support_%d"%j,4.0,3.0,leg_top,(0,y,leg_top/2),wood,vertices=12)
    set_dynamic(r,support_surfaces=[
         {"name":"seat","kind":"seat","surface_height_cm":h,
          "size_cm":[w-6,d-4],"center_cm":[0,0,h],"max_load_kg":180},
         {"name":"shoe_rack","kind":"shelf","surface_height_cm":rack_z+1,
          "size_cm":[w-13,d-12],"center_cm":[0,0,rack_z+1],"max_load_kg":15}
    ],component_rules={
         "fixed_parts":["leg_0_0","leg_0_1","leg_1_0","leg_1_1"],
         "stretch_zone":["seat_panel","seat_cushion","shoe_slat_00","shoe_slat_01","shoe_slat_02","shoe_slat_03"],
         "reposition_supports":["leg_0_0","leg_0_1","leg_1_0","leg_1_1"],
         "conditional_extra_support_threshold_cm":130,
         "material_slots":{"seat":"wood_or_fabric","frame":"wood","shoe_rack":"wood"}
    })
    return r

def install(register):
    p={"width":number("width",112,90,160,"Overall entry bench length"),
       "depth":number("depth",40,33,49,"Seat and rack depth"),
       "height":number("height",45,40,50,"Seat top above floor"),
       "frame":choice("walnut",WOODS,"Fixed-width wood support and shoe-rack material"),
       "seat_material":choice("oak",TOP_MATS,"Seat wood or independently upholstered fabric")}
    md={"bbox_cm":{"min":[-56,-20,0],"max":[56,20,45],"size":[112,40,45]},
        "mount":"floor","role":"seating","clearance_cm":{"front":55,"side":15,"behind":7},
        "support_surfaces":[{"name":"seat","kind":"seat","surface_height_cm":45,
                             "size_cm":[106,36],"center_cm":[0,0,45],"max_load_kg":180}],
        "description":"Entry bench with actual open shoe rack, long seat, wood legs and conditional centre supports."}
    register("bench","entry",entry,p,md,
        [{"relation":"against_wall","description":"Bench back on +Y; keep front shoe/seat use zone clear.",
          "room_functions":["hallway","entry","multi_use"]},
         {"relation":"floor","description":"Independent floor supports with access to lower shoe storage."}],
         catalog_label_params=["width","height","seat_material"])
