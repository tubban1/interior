"""S1 slot 75: laundry_cabinet/base, true distinct topology and authorized PBR slots.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to _win_batch_74_83).
Real base cabinet: solid oak worktop flush with the bbox, recessed carcass, two Shaker-profile
overlay doors (stiles/rails proud of a recessed centre panel) with even 3 mm reveals and their
tops level with each other just under the worktop, stand-off brass bar pulls, recessed toe kick.
"""
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.items._casework import set_dynamic

MATS=("oak","walnut","stainless","lacquer_cream","lacquer_sage","metal_dark","metal_light","ceramic_charcoal")

def generate(p):
    w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    o=root("laundry_cabinet_base")
    toe=9.0; recess=6.0; wt=3.0; panel=1.8
    y0=-d/2                      # worktop front edge (= bbox front)
    frame_front=y0+2.6           # door stile/rail front face (worktop overhangs 2.6 cm)
    slab_front=y0+3.3            # recessed door centre panel
    slab_back=y0+4.5
    carc_front=slab_back+.1
    carc_d=d/2-.4-carc_front
    carc_cy=carc_front+carc_d/2
    top_under=h-wt
    # Solid oak worktop: full width and depth, a real 3 cm board with eased 2 mm edges.
    cube(o,"oak_worktop",(w,d,wt),(0,0,h-wt/2),"oak",bevel_mm=2.0)
    # Carcass (sides, bottom, back, top rails) behind the doors.
    ch=top_under-toe
    for s in (-1,1):
        cube(o,"side_panel_%s"%("l" if s<0 else "r"),(panel,carc_d,ch),(s*(w/2-panel/2),carc_cy,toe+ch/2),m,bevel_mm=1.0)
    cube(o,"bottom_panel",(w-2*panel,carc_d,1.8),(0,carc_cy,toe+.9),m,bevel_mm=.5)
    cube(o,"back_panel",(w-2*panel,.8,ch),(0,d/2-.4-.4,toe+ch/2),m,bevel_mm=.3)
    cube(o,"front_top_rail",(w-2*panel,1.8,6),(0,carc_front+.9,top_under-3),m,bevel_mm=.5)
    cube(o,"inside_shelf",(w-2*panel-.4,carc_d-3,1.8),(0,carc_cy+1,toe+ch*.48),"oak",bevel_mm=.5)
    # Recessed toe kick / plinth.
    cube(o,"recessed_plinth",(w-2*panel,d-recess-1.5,toe),(0,y0+recess+(d-recess-1.5)/2,toe/2),"metal_dark",bevel_mm=.5)
    # Two Shaker overlay doors with 3 mm reveals; both tops flush at one line under the worktop.
    rev=.3
    dz0=toe+.3; dz1=top_under-rev; dh=dz1-dz0
    dw=(w-3*rev)/2
    st=6.5   # stile / rail width
    for i,s in enumerate((-1,1)):
        cx=s*(rev/2+dw/2)
        tag="l" if s<0 else "r"
        # recessed centre panel (full door backing)
        cube(o,"door_%s_panel"%tag,(dw,slab_back-slab_front,dh),(cx,(slab_front+slab_back)/2,dz0+dh/2),m,bevel_mm=.8)
        fy=(frame_front+slab_front)/2; ft=slab_front-frame_front+.05
        for sx in (-1,1):
            cube(o,"door_%s_stile_%d"%(tag,sx),(st,ft,dh),(cx+sx*(dw/2-st/2),fy,dz0+dh/2),m,bevel_mm=1.2)
        for name,zc in (("top_rail",dz1-st/2),("bottom_rail",dz0+st/2+.5)):
            rh=st if name=="top_rail" else st+1
            cube(o,"door_%s_%s"%(tag,name),(dw-2*st+.1,ft,rh),(cx,fy,zc),m,bevel_mm=1.2)
        # brass bar pull on the inner stile, on two stand-offs
        px=cx-s*(dw/2-st/2)
        zt,zb=dz0+dh*.80,dz0+dh*.52
        yb=frame_front-2.2
        line(o,"bar_pull_%s"%tag,[(px,yb,zb),(px,yb,zt)],5.0,"brass")
        for k,z in enumerate((zb+1.2,zt-1.2)):
            line(o,"pull_standoff_%s_%d"%(tag,k),[(px,frame_front+.1,z),(px,yb,z)],3.5,"brass")
    set_dynamic(o,support_surfaces=[{"name":"primary","kind":"top","surface_height_cm":round(h,2),
        "size_cm":[round(w,2),round(d,2)],"center_cm":[0,0,round(h,2)],"max_load_kg":60}],
        component_rules={"opening":"two hinged Shaker overlay doors","worktop":"solid oak",
            "toe_kick":"recessed","internal_shelves":1,
            "material_slots":{"carcass_and_doors":m,"worktop":"oak","pulls":"brass","plinth":"metal_dark"}})
    return o

def install(register):
    w,d,h=100,59,86
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Physical front-to-rear depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Physical overall height (cm)"),
        "finish":choice("lacquer_cream",MATS,"Native PBR finish for exterior body")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"floor","role":"laundry_utility","clearance_cm":{"front":42,"side":10,"behind":15},
        "support_surfaces":[],"description":"laundry_cabinet/base: independent physical subassemblies including functional geometry, true part names and assembly constraints. Illustrative only, no operating or safety certification."}
    register("laundry_cabinet","base",generate,params,metadata,
        [{"relation":"floor","description":"Position and clearances must follow installation constraints; decorative model not a safety-certified device."}],
        catalog_label_params=["width","depth","height","finish"])
