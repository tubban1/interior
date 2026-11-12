"""Round open storage basket with individually woven hoop courses and upright ribs.
True open cavity and bottom panel, not a recolored cylinder or scaled pot.
"""
import math
from interior_engine.catalog.modeling import root,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

WEAVE=("oak","walnut","linen_oat","gift_kraft")
RIM=("walnut","oak","dark_wood")

def round_basket(p):
    r=root("storage_basket_round")
    diameter=float(p["diameter"]); height=float(p["height"])
    n=int(p["rib_count"]); spacing=float(p["weave_pitch"])
    material=p["weave"];rim=p["rim"]
    radius=diameter/2
    # Physical open top. Bottom is a thin closed disk, not a solid cylinder.
    cylinder(r,"bottom_disk",radius-1.3,1.7,(0,0,.85),rim,vertices=64,bevel_mm=1.2)
    cylinder(r,"lower_reinforcement",radius-.8,2.2,(0,0,2.0),rim,vertices=64,bevel_mm=1.1)
    for j in range(n):
        theta=2*math.pi*j/n
        c,s=math.cos(theta),math.sin(theta)
        # Bent uprights move out slightly from a narrower base to the opening.
        points=[((radius-1.8)*c,(radius-1.8)*s,2.0),
                ((radius-1.2)*c,(radius-1.2)*s,height*.45),
                ((radius-.8)*c,(radius-.8)*s,height-1.2)]
        line(r,"woven_upright_%02d"%j,points,5.8,material)
    count=max(3,int((height-5)/spacing))
    for k in range(count):
        z=3.5+k*spacing
        t=(z-2)/max(1,height-2)
        rad=(radius-1.8)+(1.0*t)
        points=[]
        # Interleaved sine-wave radial weave is real geometry, not a texture.
        for i in range(145):
            theta=2*math.pi*i/144
            alternating=.27*math.sin(n*theta + (k%2)*math.pi)
            rho=rad+alternating
            points.append((rho*math.cos(theta),rho*math.sin(theta),z))
        line(r,"weave_course_%02d"%k,points,4.5,material)
    # Two concentric mouth cords make the upper rim legible.
    for k,z in enumerate((height-1.6,height-.8)):
        pts=[((radius-.65)*math.cos(2*math.pi*i/96),
              (radius-.65)*math.sin(2*math.pi*i/96),z) for i in range(97)]
        line(r,"upper_rim_%d"%k,pts,10,rim)
    set_dynamic(r,support_surfaces=[{"name":"bottom","kind":"shelf","surface_height_cm":2.1,
               "size_cm":[diameter-4,diameter-4],"center_cm":[0,0,2.1],
               "max_load_kg":4}],component_rules={
       "fixed_parts":["bottom_disk","lower_reinforcement"],
       "repeat_modules":["woven_upright_%02d"%j for j in range(n)],
       "regenerated_parts":["weave_course_%02d"%k for k in range(count)],
       "material_slots":{"woven_body":"wood_or_fabric","rim":"wood","base":"wood"},
       "anchor_rules":{"floor_contact":[0,0,0],"mouth_center":[0,0,height],
                       "opening_diameter_cm":diameter-1.3}})
    return r

def install(register):
    p={"diameter":number("diameter",36,27,50,"Outer basket mouth diameter"),
       "height":number("height",30,22,43,"Open storage basket height"),
       "rib_count":{"type":"integer","default":20,"minimum":16,"maximum":28,
                    "description":"Actual individually modeled radial basket uprights","unit":"count"},
       "weave_pitch":number("weave_pitch",2.8,2.2,3.8,"Vertical woven hoop course pitch"),
       "weave":choice("oak",WEAVE,"Original generated weave strand surface"),
       "rim":choice("walnut",RIM,"Upper mouth and bottom reinforcement")}
    md={"bbox_cm":{"min":[-18,-18,0],"max":[18,18,30],"size":[36,36,30]},
        "mount":"floor","role":"storage",
        "clearance_cm":{"front":15,"side":10,"behind":10},
        "support_surfaces":[{"name":"bottom","kind":"shelf","surface_height_cm":2.1,
            "size_cm":[32,32],"center_cm":[0,0,2.1],"max_load_kg":4}],
        "description":"Open cylindrical woven storage basket with separate base, radial ribs and regenerated interleaved horizontal strands; not a solid planter."}
    register("storage_basket","round",round_basket,p,md,[
      {"relation":"floor","description":"Keep open basket on stable level floor; accessible mouth."},
      {"relation":"inside","description":"May sit within a shelf bay if opening and front reach clear."}],
      catalog_label_params=["diameter","height","weave"])
