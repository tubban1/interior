"""S0/S1 slot 66 coffee_machine/drip; authored parametric Form with actual functional topology.

2026-11-14 form QA round 2: standalone generator (no longer forwards to the shared batch
builder). The previous build read as stacked sharp white boxes over a grey cylinder with an
unsupported spring coil. Now it is a classic drip coffee maker: a rounded base with a warming
plate, a rounded rear reservoir tower with a water-level window on each side, a rounded brew
head overhanging the front with a hinged lid seam, a display and two buttons on the head front,
a conical swing-out filter basket with a grip tab and drip-stop valve hanging from the head, and
a hollow glass carafe (dark glossy coffee inside, dark collar, lid whose inlet meets the valve,
pour spout and loop handle) on the warming plate directly in front of the tower.
2026-11-17 repair r3: framed smoked-glass water gauges with bright ticks; hollow thick-walled
carafe; coffee no longer uses the festive frosting_cocoa texture.
Front faces -Y. All parts inside the declared bbox. Visual reference only.
"""
import math
from interior_engine.catalog.items import _win_batch_64_73 as base
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder,line,tapered_leg
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items.lamp import lathe


def _disc_y(o,n,r,t,c,mat,verts=32,bev=.6):
    ob=cylinder(o,n,r,t,c,mat,vertices=verts,bevel_mm=bev)
    ob.rotation_euler[0]=math.pi/2
    return ob


def generate(params):
    p=params
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("coffee_machine_drip")
    base_h=2.5
    cube(o,"rounded_base",(w,d,base_h),(0,0,base_h/2),m,bevel_mm=8,segments=4)
    # rear reservoir tower (0.3 cm narrower than the head each side so the gauges stay in the bbox)
    td=d*.44
    ty0=d/2-td
    head_z0=h*.81
    tw=w-.6
    cube(o,"reservoir_tower",(tw,td,head_z0-base_h+1.0),(0,ty0+td/2,base_h-.2+(head_z0-base_h+1.0)/2),m,bevel_mm=14,segments=4)
    # 2026-11-17 repair r3 (faint grey strips): each side carries a real water gauge - a dark
    # frame around a recessed smoked-glass window with bright graduation ticks (long every
    # other step, longest at MAX).
    win_h=(head_z0-base_h)*.62
    wy=td*.42; yw=ty0+td*.55; zw=base_h+2.0+win_h/2
    for s in (-1,1):
        side="left" if s<0 else "right"
        xs=s*tw/2
        cube(o,"water_level_window_%s"%side,(.5,wy+.1,win_h+.1),(xs-s*.05,yw,zw),"glass_ceramic_black",bevel_mm=1)
        for e in (-1,1):
            cube(o,"gauge_frame_%s_%s"%(side,"front" if e<0 else "rear"),(.5,.45,win_h+.9),(xs+s*.03,yw+e*(wy/2+.2),zw),"cable_dark",bevel_mm=1)
            cube(o,"gauge_frame_%s_%s"%(side,"bottom" if e<0 else "top"),(.5,wy-.05,.45),(xs+s*.03,yw,zw+e*(win_h/2+.2)),"cable_dark",bevel_mm=1)
        for k in range(6):
            ln=wy*(.62 if k==5 else (.45 if k%2==0 else .26))
            cube(o,"level_mark_%s_%d"%(side[0],k),(.1,ln,.22),(xs+s*.22,yw-wy/2+.35+ln/2,zw-win_h/2+win_h*(.12+.15*k)),"stainless",bevel_mm=0)
    # brew head overhanging the front, lid seam on top
    lid_t=.8
    head_h=h-lid_t-head_z0
    hy0=-d/2+1.0
    cube(o,"brew_head",(w,d/2-hy0,head_h),(0,(hy0+d/2)/2,head_z0+head_h/2),m,bevel_mm=14,segments=4)
    cube(o,"hinged_reservoir_lid",(w-1.6,d-3.0,lid_t+.15),(0,(hy0+d/2)/2,h-.05-(lid_t+.15)/2),m,bevel_mm=6,segments=3)  # top 0.5 mm under the recess strip (no coplanar top)
    cube(o,"lid_finger_recess",(w*.36,1.4,.3),(0,hy0+2.4,h-.15),"cable_dark",bevel_mm=1)
    # front controls on the head
    fz=head_z0+head_h*.5
    cube(o,"display_window",(w*.30,.3,head_h*.42),(-w*.16,hy0-.1,fz),"cable_dark",bevel_mm=1)
    for i,x in enumerate((w*.14,w*.30)):
        _disc_y(o,"control_button_%d"%i,min(1.1,head_h*.18),.5,(x,hy0-.2,fz),"stainless" if i==0 else "fabric_clay")
    # 2026-11-17 repair r3 (carafe stood ahead of the tower, unconnected brew path): the carafe now
    # stands right in front of the tower, centred under the swing filter basket; its lid inlet
    # rises into the basket's drip-stop valve, so head -> basket -> valve -> lid -> carafe is one
    # visibly connected stack.
    rc=min(w*.29,d*.24)
    yc=max(ty0-1.0-rc,-d/2+rc+1.6)
    bk_h=h*.15
    bk_top=min(2*rc+1.0,w*.62)
    tapered_leg(o,"swing_filter_basket",bk_top,bk_top*.48,bk_h,(0,yc,head_z0-bk_h/2+.2),"cable_dark",vertices=40)
    cylinder(o,"filter_basket_rim",bk_top/2+.3,.8,(0,yc,head_z0-.2),"cable_dark",vertices=40,bevel_mm=1)
    cube(o,"filter_swing_grip",(2.4,2.0,1.6),(-bk_top/2-.6,yc-1.0,head_z0-1.0),"cable_dark",bevel_mm=3)
    cylinder(o,"drip_stop_valve",.9,.8,(0,yc,head_z0-bk_h-.2),"metal_dark",vertices=24,bevel_mm=1)
    zv=head_z0-bk_h-.6                       # valve underside
    plate_t=.8
    pz=base_h+plate_t
    cylinder(o,"warming_plate",rc+1.2,plate_t,(0,yc,base_h+plate_t/2),"metal_dark",vertices=48,bevel_mm=1)
    col_h=h*.065; lid_h=h*.025
    zcol1=zv-.2-lid_h                        # collar top: lid + 0.6 cm inlet reach the valve
    bh=zcol1-pz-col_h*.6                     # carafe glass body height
    zcol0=pz+bh*.95
    # hollow glass carafe: 0.3 cm wall, 0.9 cm solid base, shoulder narrowing into the collar
    glass=[(0,pz),(rc-.7,pz),(rc-.15,pz+.25),(rc,pz+.8),(rc,pz+bh*.80),(rc*.94,pz+bh*.93),(rc*.88,pz+bh+.3),
           (rc*.88-.3,pz+bh+.3),(rc*.94-.3,pz+bh*.93),(rc-.3,pz+bh*.80),(rc-.3,pz+1.3),(rc-.8,pz+.9),(0,pz+.9)]
    cg=lathe(o,"carafe_glass",glass,"glass",64)
    cg.location=(0,yc/100,.0002)            # 0.2 mm above the plate: no coplanar contact seen through glass
    # brewed coffee: dark glossy liquid filling the lower 42 % (a separate solid inside the cavity)
    ztop_c=pz+bh*.42
    coffee=[(0,pz+.95),(rc-.85,pz+.95),(rc-.35,pz+1.35),(rc-.35,ztop_c),(0,ztop_c)]
    cf=lathe(o,"coffee",coffee,"glass_ceramic_black",64)
    cf.location=(0,yc/100,.0002)
    rcol=rc*.94+.15
    cylinder(o,"carafe_collar",rcol,zcol1-zcol0,(0,yc,(zcol0+zcol1)/2),"cable_dark",vertices=48,bevel_mm=2)
    cylinder(o,"carafe_lid",rc*.72,lid_h,(0,yc,zcol1-.2+lid_h/2),"cable_dark",vertices=48,bevel_mm=2)
    inlet0=zcol1-.3+lid_h
    cylinder(o,"carafe_lid_inlet",1.4,zv+.1-inlet0,(0,yc,(inlet0+zv+.1)/2),"cable_dark",vertices=32,bevel_mm=1.5)
    cube(o,"carafe_pour_spout",(2.6,2.2,col_h*.7),(-rcol-.4,yc,zcol1-col_h*.35),"cable_dark",bevel_mm=3)
    hx=rc+3.2
    z_hi=zcol1-col_h*.3;z_lo=pz+bh*.50
    line(o,"carafe_handle",[(rcol-.5,yc,z_hi),(hx,yc,z_hi),(hx,yc,z_lo),(rc-.15,yc,z_lo)],6,"cable_dark")
    set_dynamic(o,component_rules={"carafe_removable":True,"water_reservoir_refill":True,"swing_filter":True,
                                   "topology":"drip coffee maker: rear reservoir tower with water gauges, overhanging brew head with swing filter and drip-stop valve, hollow glass carafe (lid inlet under the valve) on warming plate",
                                   "material_slots":{"carafe":"glass","coffee":"glass_ceramic_black","body":m,"trim":"cable_dark"}},support_surfaces=[])
    return o

def install(register):
    w,d,h,material=26,34,37,"lacquer_cream"
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Outside physical width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Outside physical depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Outside physical height (cm)"),
        "finish":choice(material,base.FINS,"Approved visible PBR material slot")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"surface","role":"appliances","clearance_cm":{"front":40,"side":10,"behind":15},
        "support_surfaces":[],
        "description":"coffee_machine/drip: distinct physically assembled geometry with individual components and material slots; visual reference only, not functional hardware."}
    register("coffee_machine","drip",generate,params,metadata,
       [{"relation":"surface","description":"Functional clearance and mounting conditions to be checked against actual room and manufacturer."}],
       catalog_label_params=["width","depth","height","finish"])
