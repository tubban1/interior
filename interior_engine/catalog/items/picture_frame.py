"""Rectangular wall picture frame with four mitred-looking rails, recessed mat,
separate glazing and back board. This is not a painted plane.
"""
import math,bpy
from interior_engine.catalog.modeling import root,cube,cylinder,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

FRAME=("walnut","oak","dark_wood","brass","metal_dark")
MAT=("linen_oat","wall_paint","gift_cream")
GLAZING=("glass","glass_opal")

def _rail(r,part,pts,y0,y1,material,bevel_mm=1.8):
    """Mitred rail: closed (x,z) outline extruded from y0 to y1 (cm). 45-degree ends meet the
    neighbouring rails in a real mitre joint instead of showing butt-joint end grain."""
    import bmesh
    n=len(pts)
    verts=[(x/100,y0/100,z/100) for x,z in pts]+[(x/100,y1/100,z/100) for x,z in pts]
    faces=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)]
    me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,r,part)
    b=ob.modifiers.new("real_edge_radius","BEVEL");b.width=bevel_mm/1000;b.segments=3
    b.limit_method="ANGLE";b.angle_limit=math.radians(30)
    ob.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
    me.materials.append(create(material))
    return ob


def rect(p):
    # 2026-11-14 form QA r1b (no visible mat / insert, light butt-joint end caps at the corners):
    # rails are now mitred prisms; the mat is a real 4-piece board with a bevel-cut window (wide
    # enough to read) and the original artwork insert sits BEHIND the mat window, recessed 2.5 mm,
    # with a simple original abstract composition (no third-party artwork). Glazing unchanged.
    r=root("picture_frame_rect")
    w=float(p["width"]);h=float(p["height"]);t=float(p["rail_width"])
    frame=p["frame"];mat=p["mat"];glass=p["glazing"]
    # Wall-facing back is +Y. Separate rails preserve real width, no uniform scaling.
    cube(r,"backing_panel",(w-.8,.7,h-.8),(0,1.0,h/2),"dark_wood",bevel_mm=.5)
    ow,oh=w-2*t,h-2*t                      # sight opening inside the rails
    mb=max(2.5,min(ow,oh)*.17)             # mat border width
    aw,ah=ow-2*mb,oh-2*mb                  # mat window
    my,mt=-.55,.2                          # mat board centre y / thickness
    for part,size,ctr in (("mat_board_top",(ow+.6,mt,mb+.3),(0,my,h-t-mb/2+.15)),
                          ("mat_board_bottom",(ow+.6,mt,mb+.3),(0,my,t+mb/2-.15)),
                          ("mat_board_left",(mb,mt,ah+.2),(-(aw+mb)/2,my,h/2)),
                          ("mat_board_right",(mb,mt,ah+.2),((aw+mb)/2,my,h/2))):
        cube(r,part,size,ctr,mat,bevel_mm=.6)  # bevel reads as the cut core line of the window
    # Artwork paper behind the window (recessed), with an original abstract composition.
    ay=my+mt/2+.08
    cube(r,"artwork_insert",(aw+1.0,.1,ah+1.0),(0,ay,h/2),"book_paper",bevel_mm=0)
    fy=ay-.07
    sun=cylinder(r,"artwork_motif_disc",min(aw,ah)*.2,.04,(-aw*.12,fy,h/2+ah*.12),"terracotta",vertices=48,bevel_mm=0)
    sun.rotation_euler[0]=math.pi/2
    cube(r,"artwork_motif_hill",(aw*.78,.04,ah*.28),(aw*.04,fy,h/2-ah*.24),"ceramic_sage",bevel_mm=0)
    cube(r,"artwork_motif_line",(aw*.55,.04,.35),(-aw*.08,fy-.01,h/2-ah*.05),"ceramic_charcoal",bevel_mm=0)
    cube(r,"front_glazing",(ow+.4,.2,oh+.4),(0,-1.05,h/2),glass,bevel_mm=.2)
    y0,y1=-1.6,1.6
    rails={"rail_top":[(-w/2,h),(-w/2+t,h-t),(w/2-t,h-t),(w/2,h)],
           "rail_bottom":[(-w/2,0),(w/2,0),(w/2-t,t),(-w/2+t,t)],
           "rail_left":[(-w/2,0),(-w/2+t,t),(-w/2+t,h-t),(-w/2,h)],
           "rail_right":[(w/2,0),(w/2,h),(w/2-t,h-t),(w/2-t,t)]}
    for part,pts in rails.items():
        _rail(r,part,pts,y0,y1,frame)
    # Hangers stand on the backing (no gap) out to the declared wall plane y=2.65.
    for n,x in (("left",-w*.25),("right",w*.25)):
        cube(r,"wall_hanger_"+n,(2.5,1.35,1.5),(x,1.975,h-6),"metal_dark",bevel_mm=.3)
    set_dynamic(r,component_rules={
        "fixed_parts":["wall_hanger_left","wall_hanger_right"],
        "stretch_zone":["rail_top","rail_bottom","rail_left","rail_right","mat_board_top","mat_board_bottom",
                        "mat_board_left","mat_board_right","artwork_insert","front_glazing"],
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

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_round(params):
    return _group05_create(463, params)
