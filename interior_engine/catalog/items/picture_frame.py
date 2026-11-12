"""Rectangular wall picture frame with four mitred-looking rails, recessed mat,
separate glazing and back board. This is not a painted plane.
"""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

FRAME=("walnut","oak","dark_wood","brass","metal_dark")
MAT=("linen_oat","wall_paint","gift_cream")
GLAZING=("glass","glass_opal")

def rect(p):
    r=root("picture_frame_rect")
    w=float(p["width"]);h=float(p["height"]);t=float(p["rail_width"])
    frame=p["frame"];mat=p["mat"];glass=p["glazing"]
    # Wall-facing back is +Y. Separate rails preserve real width, no uniform scaling.
    cube(r,"backing_panel",(w-.8,.7,h-.8),(0,1.0,h/2),"dark_wood",bevel_mm=.5)
    cube(r,"mat_board",(w-2*t,.18,h-2*t),(0,-.55,h/2),mat,bevel_mm=.4)
    cube(r,"artwork_insert",(w-2*t-5,.10,h-2*t-5),(0,-.72,h/2),"wall_paint",bevel_mm=.1)
    cube(r,"front_glazing",(w-2*t,.2,h-2*t),(0,-1.05,h/2),glass,bevel_mm=.2)
    for side,sgn in (("left",-1),("right",1)):
        cube(r,"rail_"+side,(t,3.2,h),(sgn*(w-t)/2,0,h/2),frame,bevel_mm=1.8)
    for edge,z in (("bottom",t/2),("top",h-t/2)):
        cube(r,"rail_"+edge,(w-2*t,3.2,t),(0,0,z),frame,bevel_mm=1.8)
    cube(r,"wall_hanger_left",(2.5,1.1,1.5),(-w*.25,2.1,h-6),"metal_dark",bevel_mm=.3)
    cube(r,"wall_hanger_right",(2.5,1.1,1.5),(w*.25,2.1,h-6),"metal_dark",bevel_mm=.3)
    set_dynamic(r,component_rules={
        "fixed_parts":["wall_hanger_left","wall_hanger_right"],
        "stretch_zone":["rail_top","rail_bottom","rail_left","rail_right","mat_board","artwork_insert","front_glazing"],
        "reposition_supports":["wall_hanger_left","wall_hanger_right"],
        "material_slots":{"frame":"wood_or_metal","mat":"fabric_or_paper","glazing":"glass","artwork":"paper"},
        "anchor_rules":{"wall_back":[0,2.65,h/2],"display_center":[0,-1.2,h/2],
                        "hanging_height_requires_room_solver":True}})
    return r

def install(register):
    p={"width":number("width",42,28,75,"Outer horizontal frame dimension"),
       "height":number("height",55,35,90,"Outer vertical frame dimension"),
       "rail_width":number("rail_width",4,2.8,6.0,"Real physical rail face width"),
       "frame":choice("walnut",FRAME,"Independent frame rail finish"),
       "mat":choice("linen_oat",MAT,"Mat board material"),
       "glazing":choice("glass",GLAZING,"Independent transparent front glazing")}
    md={"bbox_cm":{"min":[-21,-1.6,0],"max":[21,2.65,55],"size":[42,4.25,55]},
        "mount":"wall","role":"decor",
        "clearance_cm":{"front":8,"side":5,"behind":0},
        "support_surfaces":[],
        "description":"Wall-mounted picture frame with real separate rails, mat, insert, transparent glazing, back and two hangers. No external artwork/rights assumed."}
    register("picture_frame","rect",rect,p,md,[
        {"relation":"on_wall","description":"Wall anchors and safe height depend on scene solver and fixing assessment."},
        {"relation":"above","description":"Hang above console or sideboard with clearance from furniture."}],
        catalog_label_params=["width","height","frame"])
