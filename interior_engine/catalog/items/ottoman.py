"""A genuinely new furniture family: upholstered round ottoman.

Parametric, component-aware source (cm externally):
- fixed-width furniture feet and a rigid subframe retain realistic section sizes
- changing diameter repositions legs; fabric upholstery changes without new family/form
- a continuous cushion circumference is regenerated, never stretched from a pre-baked GLB
- named components form a basis for later browser part-anchor/mat-slot mapping
No dimension variant constitutes a new model.
"""
import math
from interior_engine.catalog.modeling import root, cylinder, cube, tapered_leg, line
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic

FABRICS=("linen_oat","sofa_fabric","linen","fabric_clay","fabric_ink","velvet_rust")
LEG_MATS=("oak","walnut","dark_wood","brass")

def round_ottoman(p):
    o=root("ottoman_round")
    d=float(p["diameter"]); h=float(p["height"]); leg_h=float(p["leg_height"]); fab=p["fabric"]; wood=p["legs"]
    # Real-world cushion loft, keeping its outer diameter exact and fixed furniture hardware sizes.
    cushion_h=min(14.0,max(9.0, d*.17))
    plinth_top=h-cushion_h
    if plinth_top<leg_h+3:
        # Form contract restricts leg height independently; layout remains physically valid.
        raise ValueError("ottoman clearance: height insufficient for leg height and cushion")
    frame_h=plinth_top-leg_h
    # 2026-11-14 form QA r1b: the drum is upholstered (wrapped in the seat fabric, not a bare
    # wood-grain shell); a recessed dark-wood base plate under it carries the legs, which now
    # stand well inside the drum footprint and visibly screw into that plate.
    base_t=1.8
    cylinder(o,"frame_substructure",d/2-.8,frame_h-base_t+.2,(0,0,leg_h+base_t+(frame_h-base_t+.2)/2-.2),fab,vertices=80,bevel_mm=10)
    cylinder(o,"base_plate",d/2-4.0,base_t,(0,0,leg_h+base_t/2),"dark_wood",vertices=64,bevel_mm=3)
    # Upholstered cushion is a separated component. Only its valid diameter & loft are regenerated.
    cylinder(o,"upholstery_cushion",d/2,cushion_h,(0,0,plinth_top+cushion_h/2),fab,vertices=80,bevel_mm=18)
    # Piping: a 1 cm cord sewn into the seam groove between cushion and drum, and one along the
    # top edge of the drum skirt; local geometry, not a painted line.
    for name,r,z,rad in (("upper_piping",d/2-.45,h-1.9,4.5),("lower_piping",d/2-.9,plinth_top+.05,5.0)):
        points=[(r*math.cos(2*math.pi*k/96),r*math.sin(2*math.pi*k/96),z) for k in range(97)]
        line(o,name,points,rad,fab)
    rl=(d/2-4.0)*.72
    for i,a in enumerate((45,135,225,315)):
        x,y=rl*math.cos(math.radians(a)),rl*math.sin(math.radians(a))
        tapered_leg(o,"leg_%d"%i,4.2,3.1,leg_h,(x,y,leg_h/2),wood,vertices=24)
        # Fixed-size mounting plate (screwed to the base plate) and floor contact pad.
        cylinder(o,"leg_mount_plate_%d"%i,3.0,.5,(x,y,leg_h-.25),"metal_dark",vertices=24,bevel_mm=.5)
        cylinder(o,"foot_pad_%d"%i,1.65,.45,(x,y,.225),"dark_wood",vertices=20,bevel_mm=.4)
    # Provenance-friendly semantic information for a future Three.js component assembler.
    set_dynamic(o,support_surfaces=[{"name":"seat","kind":"seat",
              "surface_height_cm":round(h,2),"size_cm":[round(d-6,2),round(d-6,2)],
              "center_cm":[0,0,round(h,2)],"max_load_kg":100}],
         component_rules={"fixed_parts":["leg_0","leg_1","leg_2","leg_3"],
             "regenerated_parts":["upholstery_cushion","upper_piping","lower_piping"],
             "reposition_supports":["leg_0","leg_1","leg_2","leg_3"],
             "material_slots":{"upholstery":"fabric","legs":"wood_or_metal","drum":"fabric","base_plate":"wood"}})
    return o

def install(register):
    dims={"bbox_cm":{"min":[-30,-30,0],"max":[30,30,42],"size":[60,60,42]},
          "mount":"floor","clearance_cm":{"front":40,"side":25,"behind":10},
          "support_surfaces":[{"name":"seat","kind":"seat","surface_height_cm":42,
                               "size_cm":[54,54],"center_cm":[0,0,42],"max_load_kg":100}],
          "role":"seating","description":"Round upholstered ottoman with fixed-scale legs, separate cushion, piping and repositioning support anchors."}
    params={"diameter":number("diameter",60,45,95,"Overall external diameter"),
            "height":number("height",42,36,52,"Top of cushion above floor"),
            "leg_height":number("leg_height",13,8,16,"Visible leg height (fixed hardware module)"),
            "fabric":choice("linen_oat",FABRICS,"Upholstery material selector, colorway is separate surface contract"),
            "legs":choice("walnut",LEG_MATS,"Support leg material")}
    register("ottoman","round",round_ottoman,params,dims,
        [{"relation":"floor","description":"Four feet on level floor with front space to use seat."},
         {"relation":"beside","description":"Can be positioned beside sofa or armchair, leave passage clearance."}],
        catalog_label_params=["diameter","height","fabric"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_square(params):
    return _group05_create(354, params)
