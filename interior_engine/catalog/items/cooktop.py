"""S0/S1 slot 67 cooktop/electric; authored parametric Form with actual functional topology.

2026-11-14 form QA round 2: standalone generator (no longer forwards to the shared batch
builder). The previous build rendered as a light grey slab with thin metal ring outlines and
white dashes. Now: an under-counter housing in the requested finish, a thin perimeter trim
frame in the same finish, and a black glass-ceramic top panel (existing dark, low-texture
`cable_dark` PBR slot) with four printed cooking zones (matte darker disc, fine light outline,
inner ring on the two larger dual zones) and a front-centre touch-control strip (power key,
four zone keys with indicator dots, a slider bar and a clay residual-heat dot). Every printed
element is flush on the glass and inside the declared bbox. Visual reference only.
"""
from interior_engine.catalog.items import _win_batch_64_73 as base
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._casework import set_dynamic

GLASS="cable_dark"


def generate(params):
    p=params
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("cooktop_electric")
    top=h-.12                          # glass top surface; printed graphics rise to <= h
    gt=.7
    trim=.9
    hz1=top-gt                         # housing top
    cube(o,"built_in_housing",(w-4.0,d-4.0,hz1+.1),(0,0,(hz1+.1)/2),m,bevel_mm=3)
    for s in (-1,1):
        cube(o,"trim_frame_%s"%("front" if s<0 else "back"),(w,trim,gt+.06),(0,s*(d/2-trim/2),top-(gt-.06)/2),m,bevel_mm=1.5)
        cube(o,"trim_frame_%s"%("left" if s<0 else "right"),(trim,d-2*trim+.2,gt+.06),(s*(w/2-trim/2),0,top-(gt-.06)/2),m,bevel_mm=1.5)
    cube(o,"glass_ceramic_top",(w-2*trim+.1,d-2*trim+.1,gt),(0,0,top-gt/2),GLASS,bevel_mm=1.5)
    # printed cooking zones (front faces -Y; controls along the front)
    zones=((-w*.24,d*.23,9.5,True),(w*.24,d*.23,8.0,False),(-w*.24,-d*.17,7.0,False),(w*.24,-d*.17,10.5,True))
    for i,(x,y,rad,dual) in enumerate(zones):
        rad=min(rad,w*.19,d*.19)
        cylinder(o,"zone_field_%d"%i,rad,.04,(x,y,top+.02),"vinyl_charcoal",vertices=64,bevel_mm=0)
        base.torus(o,"zone_outline_%d"%i,rad,.05,(x,y,top+.02),"metal_light")
        if dual:
            base.torus(o,"zone_inner_ring_%d"%i,rad*.62,.04,(x,y,top+.02),"metal_light")
        else:
            cylinder(o,"zone_centre_mark_%d"%i,rad*.12,.04,(x,y,top+.03),"metal_light",vertices=24,bevel_mm=0)
    # touch-control strip
    cy=-d/2+trim+2.8
    sw=min(w*.62,w-2*trim-4.0)
    cube(o,"touch_control_strip",(sw,3.6,.04),(0,cy,top+.02),"vinyl_charcoal",bevel_mm=0)
    base.torus(o,"power_key_ring",.75,.06,(-sw/2+2.2,cy,top+.05),"metal_light")
    cube(o,"power_key_stem",(.12,.55,.04),(-sw/2+2.2,cy+.35,top+.06),"metal_light",bevel_mm=0)
    for i in range(4):
        x=-sw/2+5.6+i*2.4
        base.torus(o,"zone_key_%d"%i,.55,.05,(x,cy,top+.05),"metal_light")
        cylinder(o,"zone_key_dot_%d"%i,.16,.04,(x,cy+1.25,top+.06),"metal_light",vertices=16,bevel_mm=0)
    sx0=-sw/2+5.6+4*2.4
    sl=sw/2-2.6-sx0
    if sl>2.0:
        cube(o,"power_slider_bar",(sl,.35,.04),(sx0+sl/2,cy,top+.06),"metal_light",bevel_mm=0)
        for k in range(5):
            cylinder(o,"slider_step_%d"%k,.12,.04,(sx0+sl*(k+.5)/5,cy+.9,top+.06),"metal_light",vertices=12,bevel_mm=0)
    cylinder(o,"residual_heat_dot",.28,.04,(sw/2-1.2,cy,top+.06),"fabric_clay",vertices=16,bevel_mm=0)
    set_dynamic(o,component_rules={"installation":"countertop_cutout_required","cooking_zones":4,"heat_not_simulated":True,
                                   "topology":"black glass-ceramic hob with trim frame, printed zones and front touch-control strip",
                                   "material_slots":{"glass_top":GLASS,"housing_and_trim":m}},support_surfaces=[])
    return o

def install(register):
    w,d,h,material=61,53,5,"ceramic_charcoal"
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Outside physical width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Outside physical depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Outside physical height (cm)"),
        "finish":choice(material,base.FINS,"Approved visible PBR material slot")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"surface","role":"appliances","clearance_cm":{"front":40,"side":10,"behind":15},
        "support_surfaces":[],
        "description":"cooktop/electric: distinct physically assembled geometry with individual components and material slots; visual reference only, not functional hardware."}
    register("cooktop","electric",generate,params,metadata,
       [{"relation":"surface","description":"Functional clearance and mounting conditions to be checked against actual room and manufacturer."}],
       catalog_label_params=["width","depth","height","finish"])
