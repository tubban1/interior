"""S1 ranked new parametric Form 96, distinct mechanism: outdoor_storage/box.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to _win_batch_94_100).
Slatted garden deck box: four square corner posts, horizontal tongue-and-groove cladding
boards on all four sides (dark liner shows in the grooves), a top rim band and a lid whose
outline is exactly flush with the body (no overhang, no separate rim gap) with its own slat
grooves and framed edge; rear hinge knuckles, rubber side grip plates, front hasp, and two
low sled runners under a solid floor.
"""
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._casework import set_dynamic

FIN=("jute_rug","wool_rug","oak","walnut","lacquer_sage","metal_dark","stainless","terracotta","lacquer_cream")

def generate(p):
    w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    o=root("outdoor_storage_box")
    run=4.0; floor_t=3.0; lid_t=5.0; post=5.0; bt=2.2; rim=4.0
    hb=h-lid_t                    # top of the body = underside of the lid
    for s in (-1,1):
        cube(o,"sled_runner_%s"%("f" if s<0 else "b"),(w-8,5,run),(0,s*(d/2-8),run/2),"metal_dark",bevel_mm=1.5)
    cube(o,"floor_panel",(w-1,d-1,floor_t),(0,0,run+floor_t/2),m,bevel_mm=1.5)
    z0=run+floor_t
    # Dark inner liner (visible only through the board grooves).
    cube(o,"inner_liner",(w-2*bt-.4,d-2*bt-.4,hb-z0-rim),(0,0,z0+(hb-z0-rim)/2),"metal_dark",bevel_mm=.5)
    # Corner posts.
    for sx in (-1,1):
        for sy in (-1,1):
            cube(o,"corner_post_%d_%d"%(sx,sy),(post,post,hb-run),(sx*(w/2-post/2),sy*(d/2-post/2),run+(hb-run)/2),m,bevel_mm=3)
    # Cladding boards between posts, under the top rim band.
    zc0,zc1=z0,hb-rim
    nb=max(3,int(round((zc1-zc0)/10.0)));pitch=(zc1-zc0)/nb;groove=.8
    for k in range(nb):
        zc=zc0+pitch*(k+.5)
        bh=pitch-groove
        for s in (-1,1):
            cube(o,"board_%s_%02d"%("front" if s<0 else "rear",k),(w-2*post+.2,bt,bh),(0,s*(d/2-bt/2),zc),m,bevel_mm=3)
            cube(o,"board_%s_%02d"%("left" if s<0 else "right",k),(bt,d-2*post+.2,bh),(s*(w/2-bt/2),0,zc),m,bevel_mm=3)
    # Top rim band (continuous, flush with posts) on which the lid rests directly.
    for s in (-1,1):
        cube(o,"rim_%s"%("front" if s<0 else "rear"),(w-2*post+.2,bt+.4,rim),(0,s*(d/2-(bt+.4)/2),hb-rim/2),m,bevel_mm=2)
        cube(o,"rim_%s"%("left" if s<0 else "right"),(bt+.4,d-2*post+.2,rim),(s*(w/2-(bt+.4)/2),0,hb-rim/2),m,bevel_mm=2)
    # Lid: exactly the body outline, framed edge + slatted top with shallow grooves.
    core_t=lid_t-1.0
    cube(o,"lid_core",(w,d,core_t),(0,0,hb+core_t/2),m,bevel_mm=3)
    fw=6.0
    cube(o,"lid_frame_front",(w,fw,1.0),(0,-d/2+fw/2,h-.5),m,bevel_mm=2.5)
    cube(o,"lid_frame_rear",(w,fw,1.0),(0,d/2-fw/2,h-.5),m,bevel_mm=2.5)
    cube(o,"lid_frame_left",(fw,d-2*fw+.1,1.0),(-w/2+fw/2,0,h-.5),m,bevel_mm=2.5)
    cube(o,"lid_frame_right",(fw,d-2*fw+.1,1.0),(w/2-fw/2,0,h-.5),m,bevel_mm=2.5)
    ns=max(3,int(round((d-2*fw)/11.0)));sp=(d-2*fw)/ns
    for k in range(ns):
        y=-d/2+fw+sp*(k+.5)
        cube(o,"lid_slat_%02d"%k,(w-2*fw-.8,sp-.7,1.0),(0,y,h-.5),m,bevel_mm=2.5)
    # Hardware: rear hinge knuckles, front hasp, recessed side grips.
    for k,x in enumerate((-w*.3,w*.3)):
        hg=cylinder(o,"rear_hinge_%d"%k,1.0,12.0,(x,d/2-.2,hb),"metal_dark",vertices=24,bevel_mm=.4)
        hg.rotation_euler[1]=1.5707963
    cube(o,"front_hasp_lid",(4.0,.6,5.0),(0,-d/2-.2,hb+1.2),"metal_dark",bevel_mm=1.0)
    cube(o,"front_hasp_staple",(2.2,.8,2.4),(0,-d/2-.3,hb-2.6),"metal_dark",bevel_mm=.8)
    for s in (-1,1):
        cube(o,"side_grip_%s"%("l" if s<0 else "r"),(.6,14.0,3.0),(s*(w/2+.05),0,hb-rim-6.0),"rubber_black",bevel_mm=1.0)
    set_dynamic(o,support_surfaces=[],component_rules={"topology":"slatted deck box: corner posts, clad walls, flush hinged slatted lid",
        "hinged":True,"material_slots":{"body_and_lid":m,"hardware":"metal_dark"}})
    return o

def install(register):
    w,d,h=138,72,78
    params={
        "width":number("width",w,round(w*.82,1),round(w*1.18,1),"Physical assembled width in cm"),
        "depth":number("depth",d,round(d*.82,1),round(d*1.18,1),"Physical assembled depth in cm"),
        "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Physical assembled height in cm"),
        "finish":choice("lacquer_sage",FIN,"Existing PBR finish for primary material")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
       "mount":"floor","role":"outdoor_garden",
       "clearance_cm":{"front":40,"side":10,"behind":10},"support_surfaces":[],
       "description":"outdoor_storage/box, independent functional geometry with component identities and material slots. No building-code/structural certification."}
    register("outdoor_storage","box",generate,params,metadata,
        [{"relation":"floor","description":"Observe independent mounting and access requirements; reference-scale asset only."}],
        catalog_label_params=["width","depth","height","finish"])
