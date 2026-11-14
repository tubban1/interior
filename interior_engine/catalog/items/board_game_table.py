"""S1 ranked new parametric Form 100, distinct mechanism: board_game_table/rect.

Form QA round 2 (2026-11-14): standalone generator (previously forwarded to
_win_batch_94_100.board_game_table). The raised rim is now four cleanly butt-jointed
rails (front/rear run full width, sides fit exactly between them), the recessed well is
lined with a deeper sage woven felt on a support panel, cup holders sit in the four rim
corners (flush, not over the well), aprons meet the rim underside and nothing exceeds
the declared height.
"""
import math
import bpy
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._casework import set_dynamic

# Same choices as the former shared builder (_win_batch_94_100.FIN); kept identical.
FIN=("jute_rug","wool_rug","oak","walnut","lacquer_sage","metal_dark","stainless","terracotta","lacquer_cream")

def _hoop(o,n,r,th,pos,mat):
    bpy.ops.mesh.primitive_torus_add(major_segments=56,minor_segments=12,major_radius=r/100,minor_radius=th/100,
                                     location=tuple(v/100 for v in pos))
    ob=attach(bpy.context.object,o,n);ob.data.materials.append(create(mat))
    return ob

def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("board_game_table_rect")
    rim=m if m in ("oak","walnut","lacquer_sage","lacquer_cream","metal_dark","stainless") else "oak"
    legs="walnut" if rim!="walnut" else "oak"
    rw=10.0;rh=6.0                           # rim rail width and height
    # ---- Rim: butt-jointed rails, top exactly at h ----
    for side,sy in (("front",-1),("rear",1)):
        cube(o,"rim_rail_"+side,(w,rw,rh),(0,sy*(d/2-rw/2),h-rh/2),rim,bevel_mm=3)
        # Card / chip channel routed into the rail top (dark inlay, flush).
        cube(o,"card_channel_"+side,(w*.52,2.4,.5),(0,sy*(d/2-rw/2+1.6),h-.22),"ceramic_charcoal",bevel_mm=.3)
    for side,sx in (("left",-1),("right",1)):
        cube(o,"rim_rail_"+side,(rw,d-2*rw,rh),(sx*(w/2-rw/2),0,h-rh/2),rim,bevel_mm=3)
    # ---- Recessed playing well: support panel + sage felt, 4 cm below the rim top ----
    iw,idp=w-2*rw,d-2*rw
    felt_top=h-4.0
    cube(o,"well_support_panel",(iw+.4,idp+.4,1.6),(0,0,felt_top-.6-.8),"oak" if rim!="oak" else "walnut",bevel_mm=.5)
    cube(o,"felt_playfield",(iw+.2,idp+.2,.6),(0,0,felt_top-.3),"sofa_fabric",bevel_mm=1.5)
    # ---- Cup holders in the four rim corners, recessed flush with brass rims ----
    for sx in (-1,1):
        for sy in (-1,1):
            x=sx*(w/2-rw/2);y=sy*(d/2-rw/2)
            cylinder(o,"cup_holder_%s_%s"%(sx,sy),3.5,.6,(x,y,h-.25),"ceramic_charcoal",vertices=40,bevel_mm=.4)
            _hoop(o,"cup_holder_rim_%s_%s"%(sx,sy),3.7,.3,(x,y,h-.25),"brass")
    # ---- Legs and aprons (aprons meet the rim underside) ----
    lg=6.0;lx=w/2-rw+lg/2-.5;ly=d/2-rw+lg/2-.5
    zt=h-rh                                   # underside of the rim
    for sx in (-1,1):
        for sy in (-1,1):
            cube(o,"table_leg_%s_%s"%(sx,sy),(lg,lg,zt),(sx*lx,sy*ly,zt/2),legs,bevel_mm=3)
    ap=10.0
    for side,sy in (("front",-1),("rear",1)):
        cube(o,"apron_"+side,(2*lx-lg,2.4,ap),(0,sy*(ly+lg/2-1.2),zt-ap/2),legs,bevel_mm=1.5)
    for side,sx in (("left",-1),("right",1)):
        cube(o,"apron_"+side,(2.4,2*ly-lg,ap),(sx*(lx+lg/2-1.2),0,zt-ap/2),legs,bevel_mm=1.5)
    set_dynamic(o,support_surfaces=[{"name":"main","kind":"game","surface_height_cm":round(felt_top,2),
        "size_cm":[round(iw,2),round(idp,2)],"center_cm":[0,0,round(felt_top,2)],"max_load_kg":45}],
        component_rules={"playfield":"inset sage woven felt 4 cm below the butt-jointed rim",
                         "cup_holders":4,"card_channels":2,"not_ordinary_table":True,
                         "material_slots":{"rim":rim,"felt":"sofa_fabric","base":legs}})
    return o

def install(register):
    w,d,h=119,93,77
    params={
        "width":number("width",w,round(w*.82,1),round(w*1.18,1),"Physical assembled width in cm"),
        "depth":number("depth",d,round(d*.82,1),round(d*1.18,1),"Physical assembled depth in cm"),
        "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Physical assembled height in cm"),
        "finish":choice("oak",FIN,"Existing PBR finish for primary material")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
       "mount":"floor","role":"accessories",
       "clearance_cm":{"front":40,"side":10,"behind":10},"support_surfaces":[],
       "description":"board_game_table/rect, independent functional geometry with component identities and material slots. No building-code/structural certification."}
    register("board_game_table","rect",generate,params,metadata,
        [{"relation":"floor","description":"Observe independent mounting and access requirements; reference-scale asset only."}],
        catalog_label_params=["width","depth","height","finish"])
