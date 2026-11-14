"""S1 ranked new parametric Form 97, distinct mechanism: plant_stand/single.

2026-11-14 form QA r1b (thin rods floating around the legs, terracotta disc inside a separate
chrome ring, placeholder look, bbox 42x42x95 instead of 50x50x102): standalone generator (no
longer forwards to _win_batch_94_100.plant_stand). A finished mid-century oak stand: round
lipped top plate with an apron ring, four splayed round legs socketed into the apron (feet span
the declared width/depth exactly), a round lower shelf the legs pass through, and felt glides.
Every part touches its neighbour; no loose rods. Same params/defaults/ranges/metadata.
"""
import math
from interior_engine.catalog.modeling import root,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

FIN=("jute_rug","wool_rug","oak","walnut","lacquer_sage","metal_dark","stainless","terracotta","lacquer_cream")  # == _win_batch_94_100.FIN


def _ring(o,name,rad,z,tube_mm,mat):
    pts=[(rad*math.cos(2*math.pi*i/96),rad*math.sin(2*math.pi*i/96),z) for i in range(97)]
    return line(o,name,pts,tube_mm,mat)


def generate(p):
    o=root("plant_stand_single");w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    rt=min(w,d)*.34                 # top plate radius
    tt=2.4                          # top plate thickness
    lip=.9                          # lip tube radius (cm)
    top_z1=h-2*lip+.3               # plate top; lip ring crowns it at exactly h
    cylinder(o,"top_plate",rt,tt,(0,0,top_z1-tt/2),m,vertices=64,bevel_mm=2)
    _ring(o,"top_lip",rt-lip*.9,h-lip,lip*10,m)
    apron_r=rt*.62; apron_h=5.0
    apron_z=top_z1-tt-apron_h/2+.2
    cylinder(o,"apron_ring",apron_r,apron_h,(0,0,apron_z),m,vertices=48,bevel_mm=1.5)
    leg_r=1.6                       # leg tube radius (cm)
    glide_h=1.0
    fx,fy=w/2-leg_r-.4,d/2-leg_r-.4  # foot centres at the bbox corners (45 deg)
    tx,ty=apron_r*.62,apron_r*.62   # leg tops buried in the apron ring
    z_top=apron_z+apron_h*.3; z_foot=glide_h+.3
    shelf_z=h*.42                   # high enough that the shelf rim stays inside the w x d bbox
    t=(shelf_z-z_foot)/(z_top-z_foot)
    # Legs pass through the shelf rim: ellipse through the four leg centres at shelf height
    # (a circle when width == depth), so non-square params never push the shelf out of the bbox.
    sa=(fx+(tx-fx)*t)*math.sqrt(2)+leg_r*.4
    sb=(fy+(ty-fy)*t)*math.sqrt(2)+leg_r*.4
    shelf=cylinder(o,"lower_shelf",sa,2.0,(0,0,shelf_z),m,vertices=64,bevel_mm=2)
    shelf.scale[1]=sb/sa
    for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        line(o,"splayed_leg_%d"%j,[(sx*fx,sy*fy,z_foot),(sx*tx,sy*ty,z_top)],leg_r*10,m)
        cylinder(o,"felt_glide_%d"%j,leg_r+.2,glide_h,(sx*fx,sy*fy,glide_h/2),"metal_dark",vertices=24,bevel_mm=.8)
    set_dynamic(o,support_surfaces=[{"name":"main","kind":"pot_support","surface_height_cm":round(top_z1,2),
                "size_cm":[round(2*(rt-2*lip),2)]*2,"center_cm":[0,0,round(top_z1,2)],"max_load_kg":30}],
                component_rules={"pots":1,"construction":"lipped round top on apron ring, four splayed socketed legs, through-leg lower shelf"})
    return o


def install(register):
    w,d,h=50,50,102
    params={
        "width":number("width",w,round(w*.82,1),round(w*1.18,1),"Physical assembled width in cm"),
        "depth":number("depth",d,round(d*.82,1),round(d*1.18,1),"Physical assembled depth in cm"),
        "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Physical assembled height in cm"),
        "finish":choice("oak",FIN,"Existing PBR finish for primary material")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
       "mount":"floor","role":"plants_floral",
       "clearance_cm":{"front":40,"side":10,"behind":10},"support_surfaces":[],
       "description":"plant_stand/single, independent functional geometry with component identities and material slots. No building-code/structural certification."}
    register("plant_stand","single",generate,params,metadata,
        [{"relation":"floor","description":"Observe independent mounting and access requirements; reference-scale asset only."}],
        catalog_label_params=["width","depth","height","finish"])
