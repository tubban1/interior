"""S0/S1 slot 69 detergent_shelf/under_sink; authored parametric Form with actual functional topology.

2026-11-14 form QA round 2: boards had spans resting on nothing, side rails sat at mismatched
heights past the frame and the bbox was 5 cm short of the declared depth. Now: four corner posts
at the full declared footprint, and per tier a closed metal rail frame (front, rear, two sides)
whose top is exactly the board seat. Lower tier: one full oak board. Upper tier: U-shaped top
around the drainpipe -- two full-depth side boards plus a front bridge board -- with two inner
support rails under the board edges, so every board edge rests on a rail. Low rear and side
guard rails sit on the posts at one common height. Bottles stand on the boards. Deterministic.
"""
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items import _win_batch_64_73 as base
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items.lamp import lathe,_round
from interior_engine.catalog.items._casework import set_dynamic


def _bottle(o,n,x,y,z,r,hgt,body,cap):
    prof=_round([(0,0),(r,0),(r,hgt*.68),(r*.45,hgt*.84),(r*.45,hgt*.90),(0,hgt*.90)],.5)
    b=lathe(o,n,prof,body,40);b.location=(x/100,y/100,z/100)
    c=lathe(o,n+"_cap",_round([(0,hgt*.89),(r*.52,hgt*.89),(r*.52,hgt),(0,hgt)],.2),cap,32)
    c.location=(x/100,y/100,z/100)


def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("detergent_shelf_under_sink")
    ps=3.0                                   # post section
    xp,yp=w/2-ps/2,d/2-ps/2
    rh,rt=2.5,2.0                            # rail height, rail thickness
    bt=1.8                                   # board thickness
    for sx in (-1,1):
        for sy in (-1,1):
            cube(o,"post_%d_%d"%(sx,sy),(ps,ps,h-1),(sx*xp,sy*yp,1+(h-1)/2),m,bevel_mm=2)
            cylinder(o,"leveling_foot_%d_%d"%(sx,sy),1.3,1.0,(sx*xp,sy*yp,.5),"rubber_black",vertices=24,bevel_mm=1)
    tiers=(12.0,h-bt-4.0)                    # rail top heights (board seat)
    ix=w*.17                                 # half width of the drainpipe gap (upper tier)
    gap_front=d*.42                          # depth of the front bridge board
    for k,zt in enumerate(tiers):
        zc=zt-rh/2
        for sy in (-1,1):
            cube(o,"rail_%s_%d"%("rear" if sy>0 else "front",k),(w-2*ps,rt,rh),(0,sy*(yp-ps/2+rt/2),zc),m,bevel_mm=1.5)
        for sx in (-1,1):
            cube(o,"rail_side_%d_%d"%(k,sx),(rt,d-2*ps,rh),(sx*(xp-ps/2+rt/2),0,zc),m,bevel_mm=1.5)
        bz=zt+bt/2
        inner_w=w-2*ps                       # boards sit between the posts on the rail tops
        inner_d=d-2*ps
        if k==0:
            cube(o,"lower_board",(inner_w,inner_d,bt),(0,0,bz),"oak",bevel_mm=2)
        else:
            sw=inner_w/2-ix
            for sx in (-1,1):
                xc=sx*(ix+sw/2)
                cube(o,"top_board_side_%d"%sx,(sw,inner_d,bt),(xc,0,bz),"oak",bevel_mm=2)
                # inner support rail straddling the side-board / bridge joint, front rail to rear rail
                cube(o,"inner_support_rail_%d"%sx,(rt,inner_d,rh),(sx*ix,0,zc),m,bevel_mm=1.5)
            cube(o,"top_board_front_bridge",(2*ix,gap_front,bt),(0,-inner_d/2+gap_front/2,bz),"oak",bevel_mm=2)
            # cross rail under the bridge's rear edge, between the two inner support rails
            cube(o,"bridge_support_rail",(2*ix,rt,rh),(0,-inner_d/2+gap_front-rt/2,zc),m,bevel_mm=1.5)
    # guard rails at one common height on the posts (rear + both sides), lower tier
    gz=tiers[0]+bt+6.0
    cube(o,"guard_rear",(w-2*ps,1.2,1.2),(0,yp,gz),m,bevel_mm=1)
    for sx in (-1,1):
        cube(o,"guard_side_%d"%sx,(1.2,d-2*ps,1.2),(sx*xp,0,gz),m,bevel_mm=1)
    # bottles on the boards
    z0=tiers[0]+bt
    for j in range(4):
        x=-w*.33+j*w*.22
        _bottle(o,"detergent_bottle_%d"%j,x,-d*.08+(j%2)*d*.12,z0,3.6+(j%2)*.6,18+(j%3)*2,"ceramic_sage","lacquer_cream")
    return base.metadata(o,w,d,h,"shelf",20,{"drainpipe_clearance":"U-shaped upper tier: open rear centre gap between side boards",
                                             "board_support":"every board edge rests on a rail",
                                             "adjustable_cabinet_fit":True})


def install(register):
    w,d,h,material=75,43,59,"metal_dark"
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Outside physical width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Outside physical depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Outside physical height (cm)"),
        "finish":choice(material,base.FINS,"Approved visible PBR material slot")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"floor","role":"laundry_utility","clearance_cm":{"front":40,"side":10,"behind":15},
        "support_surfaces":[],
        "description":"detergent_shelf/under_sink: distinct physically assembled geometry with individual components and material slots; visual reference only, not functional hardware."}
    register("detergent_shelf","under_sink",generate,params,metadata,
       [{"relation":"floor","description":"Functional clearance and mounting conditions to be checked against actual room and manufacturer."}],
       catalog_label_params=["width","depth","height","finish"])
