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
    # Bent uprights move out slightly from a narrower base to the opening.
    profile=((2.0,radius-1.8),(height*.45,radius-1.2),(height-1.2,radius-.8))
    def rib_radius(z):
        for (z0,r0),(z1,r1) in zip(profile,profile[1:]):
            if z<=z1:return r0+(r1-r0)*max(0.0,(z-z0)/(z1-z0))
        return profile[-1][1]
    RIB_MM,STRAND_MM=5.8,4.5
    for j in range(n):
        theta=2*math.pi*j/n
        c,s=math.cos(theta),math.sin(theta)
        points=[(rr*c,rr*s,z) for z,rr in profile]
        line(r,"woven_upright_%02d"%j,points,RIB_MM,material)
    count=max(3,int((height-5)/spacing))
    # 2026-11-12 task23 P2 (QA: sin(n*theta) is zero at every upright, so each course ran straight
    # through the ribs): over-under weave. At upright j a course passes outside (+1) or inside (-1)
    # by rib radius + strand radius (+0.2 mm clearance), sign (-1)^(j+k) so neighbouring courses
    # alternate; between uprights it eases with a half-cosine. Odd rib counts get one "skip" where
    # two adjacent uprights see the same side (as in ring-woven baskets); it rotates per course.
    amp=(RIB_MM+STRAND_MM)/10+.02
    seg=12
    for k in range(count):
        z=3.5+k*spacing
        rad=rib_radius(z)
        points=[]
        for i in range(n*seg+1):
            j,u=divmod(i,seg);u/=seg
            s0=-1 if (j+k)%n%2 else 1
            s1=-1 if (j+1+k)%n%2 else 1
            e=(1-math.cos(math.pi*u))/2
            rho=rad+amp*(s0*(1-e)+s1*e)
            theta=2*math.pi*i/(n*seg)
            points.append((rho*math.cos(theta),rho*math.sin(theta),z))
        line(r,"weave_course_%02d"%k,points,STRAND_MM,material)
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
