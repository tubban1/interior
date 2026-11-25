"""Narrow entry console: elevated display top, lower open shelf and wall-side stabilizer.
This is a console table with two vertical side frames, not a scaled bench."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

WOOD=("oak","walnut","dark_wood")
TOP=("oak","walnut","stone_light","marble_white")
XBAR=2.5  # side crossbar width; leg is 3.5
def narrow(p):
    r=root("console_table_narrow")
    w=float(p["width"]);d=float(p["depth"]);h=float(p["height"])
    frame=p["frame"]; top=p["top_material"]
    # Physical panel thickness remains fixed; span and leg spacing change.
    cube(r,"top_display",(w,d,3.2),(0,0,h-1.6),top,bevel_mm=2)
    x=w/2-3.5;y=d/2-3.2
    for side,sign in (("left",-1),("right",1)):
        for edge,dy in (("front",-y),("back",y)):
            cube(r,"leg_"+side+"_"+edge,(3.5,3.5,h-3.2),(sign*x,dy,(h-3.2)/2),frame,bevel_mm=1.4)
        # task23 rebuild a-04 still showed the black patch: the 3.5 cm crossbar had exactly the leg's
        # width at the leg's x, so where it enters the leg its inner/outer faces were coplanar with the
        # leg faces. 2.5 cm leaves a 0.5 cm shoulder each side (housed tenon look, no shared plane).
        cube(r,"side_crossbar_"+side,(XBAR,d-6,3),(sign*x,0,23),frame,bevel_mm=1.2)
    # An independent narrow shelf gives the console real storage geometry.
    # 2026-11-12 task23 P2 (QA: shelf and side crossbars shared front/back faces at the same
    # height -> black coplanar patches in Cycles): the shelf is housed 0.8 cm into each crossbar
    # and set back 1 cm from its faces; top/bottom stay 0.35 cm inside the crossbar.
    shelf_l=2*(x-XBAR/2+.8)
    cube(r,"lower_display_shelf",(shelf_l,d-8,2.3),(0,0,23),frame,bevel_mm=1.4)
    cube(r,"rear_stiffener",(w-7,2.3,7),(0,y,h-9),frame,bevel_mm=1.1)
    if w>=125:
        cube(r,"central_under_top_stiffener",(3, d-7,4),(0,0,h-6),frame,bevel_mm=1)
    set_dynamic(r,support_surfaces=[
        {"name":"display_top","kind":"shelf","surface_height_cm":h,"size_cm":[w,d],"center_cm":[0,0,h],"max_load_kg":15},
        {"name":"lower_shelf","kind":"shelf","surface_height_cm":24.15,"size_cm":[round(shelf_l,2),d-8],"center_cm":[0,0,24.15],"max_load_kg":10}
    ],component_rules={"fixed_parts":["leg_left_front","leg_left_back","leg_right_front","leg_right_back"],
        "stretch_zone":["top_display","lower_display_shelf","rear_stiffener"],
        "reposition_supports":["leg_left_front","leg_left_back","leg_right_front","leg_right_back"],
        "conditional_extra_support_threshold_cm":125,
        "material_slots":{"top":"stone_or_wood","frame":"wood","lower_shelf":"wood"}})
    return r

def install(register):
    p={"width":number("width",100,70,145,"Console length"),
       "depth":number("depth",32,25,42,"Narrow hallway console depth"),
       "height":number("height",79,72,89,"Top display surface height"),
       "frame":choice("walnut",WOOD,"Wooden frame and shelf"),
       "top_material":choice("oak",TOP,"Display top finish")}
    md={"bbox_cm":{"min":[-50,-16,0],"max":[50,16,79],"size":[100,32,79]},
        "mount":"floor","role":"storage","clearance_cm":{"front":65,"side":15,"behind":5},
        "support_surfaces":[{"name":"display_top","kind":"shelf","surface_height_cm":79,"size_cm":[100,32],"center_cm":[0,0,79],"max_load_kg":15}],
        "description":"Narrow entry console with a real lower shelf, rear stiffener and fixed-thickness frame. Not intended as a seat."}
    register("console_table","narrow",narrow,p,md,[
        {"relation":"against_wall","description":"Back +Y near wall; anchor for anti-tip protection subject to review.","room_functions":["entry","hallway","living"]},
        {"relation":"floor","description":"Free-standing floor legs; keep front walking space clear."}],
        catalog_label_params=["width","depth","top_material"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_drawer(params):
    return _group05_create(466, params)
