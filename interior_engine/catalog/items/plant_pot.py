"""Round tapered plant pot with actual open cavity and thick rim.
Original manifold mesh: separate exterior/interior wall loops and base, no solid cone.
"""
import math,bpy
from interior_engine.catalog.modeling import root,attach,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.materials.pbr import create

BODY=("terracotta","ceramic_sage","marble_white","stone_light","concrete")
ACCENT=("oak","walnut","brass","dark_wood")
# Use only palette-supported materials; structural drainage rating not implied.

def round_pot(p):
    r=root("plant_pot_round")
    dia=float(p["diameter"]);h=float(p["height"])
    thickness=float(p["wall_thickness"]);taper=float(p["taper_ratio"])
    material=p["body"]; trim=p["trim"]
    ro=dia/2; rb=ro*taper; n=64
    # Exterior lower, exterior upper, interior upper, interior bottom.
    rings=[(rb,1.2),(ro,h-.6),(ro-thickness,h-.6),(rb-thickness*.75,3.2)]
    verts=[]
    for radius,z in rings:
        verts.extend([(radius*math.cos(2*math.pi*i/n)/100,
                       radius*math.sin(2*math.pi*i/n)/100,z/100) for i in range(n)])
    faces=[]
    for k in range(len(rings)-1):
        for i in range(n):
            j=(i+1)%n
            faces.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
    # Actual bottom cap; interior remains visibly open.
    faces.append(tuple(range(3*n,4*n)))
    faces.append(tuple(reversed(tuple(range(n)))))
    mesh=bpy.data.meshes.new("pot_wall_mesh")
    mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new("pot_wall",mesh);bpy.context.collection.objects.link(o)
    attach(o,r,"tapered_open_pot_wall")
    o.data.materials.append(create(material))
    for f in mesh.polygons:f.use_smooth=True
    # Rounded visible mouth and foot ring are separate real components.
    for name,rad,z,wire in (("rolled_mouth",ro-thickness*.5,h-.6,10),
                            ("base_foot_ring",rb-.5,1.1,8)):
        points=[(rad*math.cos(2*math.pi*i/96),rad*math.sin(2*math.pi*i/96),z) for i in range(97)]
        line(r,name,points,wire,trim)
    cylinder(r,"raised_inner_floor",rb-thickness,1.0,(0,0,2.1),material,vertices=64,bevel_mm=.4)
    set_dynamic(r,component_rules={
        "fixed_parts":["raised_inner_floor"],
        "regenerated_parts":["tapered_open_pot_wall","rolled_mouth","base_foot_ring"],
        "material_slots":{"body":"ceramic_or_stone","rim":"wood_or_metal","interior":"body"},
        "anchor_rules":{"floor_contact":[0,0,0],"soil_cavity_center":[0,0,h*.6],
                        "soil_depth_cm":h-4,"drainage_unverified":True}})
    return r

def install(register):
    p={"diameter":number("diameter",34,22,55,"Top outside diameter"),
       "height":number("height",33,22,55,"Pot overall height"),
       "wall_thickness":number("wall_thickness",1.6,1.2,2.8,"Real rim wall thickness"),
       "taper_ratio":{"type":"number","default":.78,"minimum":.7,"maximum":.9,
                      "description":"Bottom radius divided by top radius","unit":"unitless"},
       "body":choice("ceramic_sage",("ceramic_sage","marble_white","stone_light"),"Pot ceramic or stone finish"),
       "trim":choice("brass",ACCENT,"Mouth and base accent")}
    md={"bbox_cm":{"min":[-17,-17,0],"max":[17,17,33],"size":[34,34,33]},
        "mount":"floor","role":"decor","clearance_cm":{"front":15,"side":15,"behind":15},
        "support_surfaces":[],
        "description":"Tapered hollow planter pot with interior wall, rolled mouth and raised inner floor. No live soil, water or drainage claim."}
    register("plant_pot","round",round_pot,p,md,[
        {"relation":"floor","description":"Floor-supported planter; verify moisture protection and surface load separately."},
        {"relation":"near","description":"Provide sufficient daylight and care clearance for the plant, not included in model."}],
        catalog_label_params=["diameter","height","body"])
