"""Pair of freestanding L-shaped bookends with real upright plates, foot lips,
triangular stiffener gussets and felt contact pads. Centimetre parametric model.
Not a recolour or resize of an existing catalog form.
"""
import bpy
from interior_engine.catalog.modeling import root, cube, attach, cylinder
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.materials.pbr import create

METAL=("metal_dark","brass","metal_light")
PAD=("fabric_ink","linen_oat","dark_wood")

def _gusset(r,name,pts2,y,thickness,material):
    # Solid triangular stiffener plate: triangle pts2 [(x,z)*3] in the XZ plane, extruded
    # +-thickness/2 in Y. Winding is fixed per face against the centroid so every face points
    # outward for both (mirrored) bookends (2026-11-14 QA: the mirrored set rendered as sticks).
    pts=[(x,y-thickness/2,z) for x,z in pts2]+[(x,y+thickness/2,z) for x,z in pts2]
    faces=[[0,1,2],[3,4,5],[0,1,4,3],[1,2,5,4],[2,0,3,5]]
    cx=sum(q[0] for q in pts)/6;cy=sum(q[1] for q in pts)/6;cz=sum(q[2] for q in pts)/6
    fixed=[]
    for f in faces:
        a,b,c=(pts[i] for i in f[:3])
        u=(b[0]-a[0],b[1]-a[1],b[2]-a[2]);v=(c[0]-a[0],c[1]-a[1],c[2]-a[2])
        n=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
        fc=[sum(pts[i][k] for i in f)/len(f) for k in range(3)]
        if n[0]*(fc[0]-cx)+n[1]*(fc[1]-cy)+n[2]*(fc[2]-cz)<0:f=list(reversed(f))
        fixed.append(tuple(f))
    verts=[tuple(c/100 for c in q) for q in pts]
    mesh=bpy.data.meshes.new(name+"_mesh")
    mesh.from_pydata(verts,[],fixed);mesh.update()
    ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
    attach(ob,r,name);ob.data.materials.append(create(material))
    bv=ob.modifiers.new("real_edge_radius","BEVEL");bv.width=.0008;bv.segments=2

def pair(p):
    r=root("bookend_pair")
    width=float(p["plate_width"]);depth=float(p["foot_depth"])
    height=float(p["height"]);gap=float(p["pair_spacing"])
    thick=float(p["plate_thickness"]);metal=p["body"];felt=p["pads"]
    pad_t=.25
    # 2026-11-14 form QA: the uprights used to face +-Y while the pair was spaced along X, so no
    # book could stand between them. Uprights are now normal to X at x=+-pair_spacing/2 (centres)
    # and each foot runs inward under the books; four felt pads lift the steel off the shelf.
    for side in (-1,1):
        name="left" if side<0 else "right"
        xu=side*gap/2
        inner=xu-side*thick/2            # book-side face of the upright
        outer=xu+side*thick/2
        z0=pad_t
        cube(r,name+"_foot_plate",(depth,width,thick),(outer-side*depth/2,0,z0+thick/2),metal,bevel_mm=.8)
        cube(r,name+"_upright_plate",(thick,width,height-z0),(xu,0,z0+(height-z0)/2),metal,bevel_mm=.8)
        # Folded inside corner bead joining upright and foot.
        cube(r,name+"_corner_fillet",(thick*1.2,width,thick*1.2),(inner-side*thick*.5,0,z0+thick+thick*.5),metal,bevel_mm=.6)
        run=depth*.36;gh=height*.36
        for k,yy in (("a",-width/2+.6),("b",width/2-.6)):
            zb=z0+thick-.05
            _gusset(r,name+"_gusset_"+k,[(inner+side*.05,zb),(inner-side*run,zb),(inner+side*.05,zb+gh)],
                    yy,.55,metal)
        # Round felt pads under the foot corners (visible as a dark line at the shelf).
        for i,(fx,fy) in enumerate(((outer-side*1.6,-width/2+1.6),(outer-side*1.6,width/2-1.6),
                                    (outer-side*(depth-1.6),-width/2+1.6),(outer-side*(depth-1.6),width/2-1.6))):
            cylinder(r,"%s_felt_pad_%d"%(name,i),1.1,pad_t,(fx,fy,pad_t/2),felt,24,.3)
    set_dynamic(r,component_rules={
        "fixed_parts":["left_upright_plate","right_upright_plate"],
        "repeat_modules":["left_foot_plate","right_foot_plate"]+["%s_felt_pad_%d"%(n,i) for n in ("left","right") for i in range(4)],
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

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_single(params):
    return _group05_create(477, params)
