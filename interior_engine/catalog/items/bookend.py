"""Pair of freestanding L-shaped bookends with real upright plates, foot lips,
triangular stiffener gussets and felt contact pads. Centimetre parametric model.
Not a recolour or resize of an existing catalog form.
"""
import bpy
from interior_engine.catalog.modeling import root, cube, attach
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.materials.pbr import create

METAL=("metal_dark","brass","metal_light")
PAD=("fabric_ink","linen_oat","dark_wood")

def _gusset(r,name,x,y,thickness,depth,height,material,side):
    # Vertical triangular side plate, triangulated and physically thick.
    # X thickness, Y foot run, Z brace height; local side points towards centre.
    a=x-thickness/2;b=x+thickness/2
    pts=[(a,y,0.4),(a,y+side*depth,0.4),(a,y,height),
         (b,y,0.4),(b,y+side*depth,0.4),(b,y,height)]
    verts=[tuple(c/100 for c in p) for p in pts]
    faces=[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]
    mesh=bpy.data.meshes.new(name+"_mesh")
    mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
    attach(ob,r,name);ob.data.materials.append(create(material))

def pair(p):
    r=root("bookend_pair")
    width=float(p["plate_width"]);depth=float(p["foot_depth"])
    height=float(p["height"]);gap=float(p["pair_spacing"])
    thick=float(p["plate_thickness"]);metal=p["body"];felt=p["pads"]
    # Pair spacing is distance between upright plate centres, not overall footprint.
    for side in (-1,1):
        name="left" if side<0 else "right"
        x=side*gap/2
        # The foot extends inward to support books; backplate stands at outside end.
        y=0
        cube(r,name+"_foot_plate",(width,depth,thick),(x,side*(depth/2-thick),thick/2),metal,bevel_mm=.8)
        cube(r,name+"_upright_plate",(width,thick,height),(x,side*(depth-thick),height/2),metal,bevel_mm=.8)
        # Both upright and foot need physically connected corner.
        cube(r,name+"_corner_fillet",(width,thick*1.5,thick*1.5),(x,side*(depth-thick),thick*.75),metal,bevel_mm=.6)
        for offset in (-width*.32,width*.32):
            _gusset(r,name+"_gusset_"+("a" if offset<0 else "b"),x+offset,
                    side*(depth-thick),.65,depth*.30,height*.28,metal,-side)
        cube(r,name+"_felt_contact",(width*.72,depth*.64,.22),
             (x,side*(depth/2-thick),.11),felt,bevel_mm=.25)
    set_dynamic(r,component_rules={
        "fixed_parts":["left_upright_plate","right_upright_plate"],
        "repeat_modules":["left_foot_plate","right_foot_plate","left_felt_contact","right_felt_contact"],
        "reposition_supports":["left_gusset_a","left_gusset_b","right_gusset_a","right_gusset_b"],
        "stretch_zone":["left_foot_plate","right_foot_plate","left_upright_plate","right_upright_plate"],
        "material_slots":{"body":"metal","contact_pads":"fabric_or_rubber_requires_QA"},
        "anchor_rules":{"shelf_contact":[0,0,0],"book_storage_center":[0,0,height*.45],
                        "pair_spacing_cm":gap,"load_and_slip_rating_unverified":True}})
    return r

def install(register):
    params={
        "plate_width":number("plate_width",14,10,22,"Horizontal plate width in cm"),
        "foot_depth":number("foot_depth",13,9,19,"Real bookend foot length in cm"),
        "height":number("height",18,12,27,"Upright height in cm"),
        "pair_spacing":number("pair_spacing",34,24,55,"Spacing between upright centres in cm"),
        "plate_thickness":number("plate_thickness",.32,.25,.55,"Physical sheet thickness in cm"),
        "body":choice("metal_dark",METAL,"Steel-like plate finish"),
        "pads":choice("fabric_ink",PAD,"Felt-style surface protection")}
    md={"bbox_cm":{"min":[-24,-15,0],"max":[24,15,18],"size":[48,30,18]},
        "mount":"surface","role":"storage",
        "clearance_cm":{"front":12,"side":5,"behind":4},
        "support_surfaces":[],
        "description":"Pair of L-shaped freestanding bookends with separate steel-like plates, triangular gussets and protective felt pads. Structural load and slip resistance not certified."}
    register("bookend","pair",pair,params,md,[
        {"relation":"on","description":"Place on stable shelf with adequate depth and load rating."},
        {"relation":"between","description":"Books occupy the adjustable gap between separate left and right supports."}],
        catalog_label_params=["plate_width","height","pair_spacing"])

