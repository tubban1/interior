"""Windows S1 #91 garden_storage_box/small, physically distinct assembly; all geometry in cm.

2026-11-14 form QA round 2 (standalone generator, no longer forwards to _win_batch_84_93):
the box read as a flat sharp-edged lacquer block with an appliance-like rear vent and loose
hinge pins. It is now a painted tongue-and-groove timber deck box: four corner posts, five
horizontal boards per face with visible shadow gaps, two floor skids, a framed plank lid with a
skirt that overlaps the body, one central front lid pull, and two real barrel hinges on the back
(leaf on the body board, leaf on the lid skirt, knuckle between). The rear vent is removed.
Front faces -Y. All parts stay inside the declared bbox.
"""
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items import _win_batch_84_93 as base
import math


def _b(o,n,s,c,m,bev=1.2):
    return cube(o,n,s,c,m,bevel_mm=bev)


def generate(p):
    o=root("garden_storage_box_small");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    lid_t=3.0;skirt=4.5
    ov=1.5                          # lid planks overhang the skirt (finger space for the pull)
    bw,bd=w-5.0,d-5.0               # body footprint; skirt (1 cm) wraps it, planks overhang 1.5 cm
    z0=3.0                          # skids under the body
    zt=h-lid_t                      # top of body boards / underside of lid planks
    post=5.0
    # floor skids and floor
    for side,y in (("front",-bd/2+6),("back",bd/2-6)):
        _b(o,"floor_skid_"+side,(bw-4,6.0,z0),(0,y,z0/2),m,1)
    _b(o,"floor_panel",(bw-2,bd-2,2.0),(0,0,z0+1.0),m,.8)
    # corner posts
    for sx in (-1,1):
        for sy in (-1,1):
            _b(o,"corner_post_%d_%d"%(sx,sy),(post,post,zt-z0),(sx*(bw/2-post/2),sy*(bd/2-post/2),(z0+zt)/2),m,2)
    # five horizontal boards per face between the posts, shadow gap 0.7 cm
    nb=5;gap=.7
    bh=(zt-z0-gap*(nb-1))/nb
    for k in range(nb):
        zc=z0+bh/2+k*(bh+gap)
        for side,y in (("front",-bd/2+1.0),("back",bd/2-1.0)):
            _b(o,"%s_board_%d"%(side,k),(bw-2*post+1.0,2.0,bh),(0,y,zc),m,1.5)
        for side,x in (("left",-bw/2+1.0),("right",bw/2-1.0)):
            _b(o,"%s_board_%d"%(side,k),(2.0,bd-2*post+1.0,bh),(x,0,zc),m,1.5)
    # dark backing strips seen through the shadow gaps (touch the boards' inner faces)
    for side,y in (("front",-bd/2+2.4),("back",bd/2-2.4)):
        _b(o,"%s_backing"%side,(bw-2*post+1.0,.8,zt-z0-1.0),(0,y,(z0+zt)/2),"ceramic_charcoal",0)
    for side,x in (("left",-bw/2+2.4),("right",bw/2-2.4)):
        _b(o,"%s_backing"%side,(.8,bd-2*post+1.0,zt-z0-1.0),(x,0,(z0+zt)/2),"ceramic_charcoal",0)
    # lid: four planks along the width with small gaps, over a skirt frame that wraps the body top
    npk=4;pg=.5
    pd=(d-pg*(npk-1))/npk
    for k in range(npk):
        y=-d/2+pd/2+k*(pd+pg)
        _b(o,"lid_plank_%d"%k,(w,pd,lid_t),(0,y,h-lid_t/2),m,2.5)
    sz=zt-skirt/2
    for side,y in (("front",-d/2+ov+.5),("back",d/2-ov-.5)):
        _b(o,"lid_skirt_"+side,(w-2*ov,1.0,skirt),(0,y,sz),m,1)
    for side,x in (("left",-w/2+ov+.5),("right",w/2-ov-.5)):
        _b(o,"lid_skirt_"+side,(1.0,d-2*ov-2.0,skirt),(x,0,sz),m,1)
    for side,x in (("left",-w*.30),("right",w*.30)):
        _b(o,"lid_cleat_"+side,(6.0,bd-6.0,1.2),(x,0,zt-.6),m,.6)
    # central front lid pull: backplate on the skirt, two standoffs, grip under the plank overhang
    yf=-d/2+ov                      # skirt front face
    _b(o,"lid_pull_backplate",(16.0,.4,2.6),(0,yf-.2,sz),"metal_dark",.6)
    for side,x in (("left",-6.0),("right",6.0)):
        _b(o,"lid_pull_standoff_"+side,(1.2,.7,1.2),(x,yf-.75,sz),"metal_dark",.3)
    _b(o,"lid_pull_grip",(14.0,.6,1.2),(0,yf-1.2,sz),"metal_dark",.4)
    # two barrel hinges on the back: leaf on the body boards, knuckle, leaf on the lid skirt
    sb=zt-skirt                     # skirt bottom edge
    yb=bd/2                         # body back face
    for side,x in (("left",-w*.30),("right",w*.30)):
        _b(o,"hinge_body_leaf_"+side,(7.0,.3,5.0),(x,yb+.15,sb-2.5),"stainless",.3)
        k=cylinder(o,"hinge_knuckle_"+side,.5,7.0,(x,yb+.5,sb),"stainless",vertices=24,bevel_mm=.5)
        k.rotation_euler[1]=math.pi/2
        _b(o,"hinge_lid_leaf_"+side,(7.0,.3,skirt-.5),(x,d/2-ov+.15,sb+(skirt-.5)/2),"stainless",.3)
    return base.meta(o,w,d,h,"top",45,{"lid":"hinged plank lid with skirt and front pull","walls":"five boards per face between corner posts",
        "interior":"hollow storage with separate floor on skids","hinges":"two barrel hinges on the back"})


def install(register):
    w,d,h=104,54,61
    params={
        "width":number("width",w,round(w*.82,1),round(w*1.18,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.82,1),round(d*1.18,1),"Physical overall depth (cm)"),
        "height":number("height",h,round(h*.85,1),round(h*1.15,1),"Physical overall height (cm)"),
        "finish":choice("lacquer_sage",base.FIN,"Outdoor frame or body native PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
      "mount":"floor","role":"outdoor_garden",
      "clearance_cm":{"front":40,"side":15,"behind":8},"support_surfaces":[],
      "description":"garden_storage_box/small, real assembled structural parts with functional shape and explicit physical constraints. Reference asset not safety/load certified."}
    register("garden_storage_box","small",generate,params,metadata,[{"relation":"floor",
      "description":"Verify real support, anchoring and clearance independently; this is visual outdoor reference only."}],
      catalog_label_params=["width","depth","height","finish"])
