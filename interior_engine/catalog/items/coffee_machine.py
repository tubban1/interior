"""S0/S1 slot 66 coffee_machine/drip; authored parametric Form with actual functional topology.

2026-11-14 form QA round 2: standalone generator (no longer forwards to the shared batch
builder). The previous build read as stacked sharp white boxes over a grey cylinder with an
unsupported spring coil. Now it is a classic drip coffee maker: a rounded base with a warming
plate, a rounded rear reservoir tower with a water-level window on each side, a rounded brew
head overhanging the front with a hinged lid seam, a display and two buttons on the head front,
a conical swing-out filter basket with a grip tab hanging from the head, and a glass carafe
(coffee inside, dark collar, lid, pour spout and loop handle) standing on the warming plate.
Front faces -Y. All parts inside the declared bbox. Visual reference only.
"""
import math
from interior_engine.catalog.items import _win_batch_64_73 as base
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder,line,tapered_leg
from interior_engine.catalog.items._casework import set_dynamic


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
    # rear reservoir tower
    td=d*.36
    ty0=d/2-td
    head_z0=h*.81
    cube(o,"reservoir_tower",(w,td,head_z0-base_h+1.0),(0,ty0+td/2,base_h-.2+(head_z0-base_h+1.0)/2),m,bevel_mm=14,segments=4)
    win_h=(head_z0-base_h)*.62
    for s in (-1,1):
        cube(o,"water_level_window_%s"%("left" if s<0 else "right"),(.3,td*.42,win_h),(s*(w/2-.15),ty0+td*.55,base_h+2.0+win_h/2),"glass_opal",bevel_mm=1)
        for k in range(3):
            cube(o,"level_mark_%s_%d"%("l" if s<0 else "r",k),(.32,td*.18,.25),(s*(w/2-.16),ty0+td*.55,base_h+2.0+win_h*(.3+.25*k)),"cable_dark",bevel_mm=0)
    # brew head overhanging the front, lid seam on top
    lid_t=.8
    head_h=h-lid_t-head_z0
    hy0=-d/2+1.0
    cube(o,"brew_head",(w,d/2-hy0,head_h),(0,(hy0+d/2)/2,head_z0+head_h/2),m,bevel_mm=14,segments=4)
    cube(o,"hinged_reservoir_lid",(w-1.6,d-3.0,lid_t+.2),(0,(hy0+d/2)/2,h-(lid_t+.2)/2),m,bevel_mm=6,segments=3)
    cube(o,"lid_finger_recess",(w*.36,1.4,.3),(0,hy0+2.4,h-.15),"cable_dark",bevel_mm=1)
    # front controls on the head
    fz=head_z0+head_h*.5
    cube(o,"display_window",(w*.30,.3,head_h*.42),(-w*.16,hy0-.1,fz),"cable_dark",bevel_mm=1)
    for i,x in enumerate((w*.14,w*.30)):
        _disc_y(o,"control_button_%d"%i,min(1.1,head_h*.18),.5,(x,hy0-.2,fz),"stainless" if i==0 else "fabric_clay")
    # carafe on the warming plate
    rc=min(w*.29,d*.24)
    yc=-d/2+rc+1.6
    plate_t=.8
    pz=base_h+plate_t
    cylinder(o,"warming_plate",rc+1.2,plate_t,(0,yc,base_h+plate_t/2),"metal_dark",vertices=48,bevel_mm=1)
    body_h=h*.38
    cylinder(o,"carafe_glass",rc,body_h,(0,yc,pz+body_h/2),"glass",vertices=48,bevel_mm=3)
    cylinder(o,"coffee",rc-.35,body_h*.42,(0,yc,pz+.3+body_h*.21),"frosting_cocoa",vertices=48,bevel_mm=1)
    col_h=h*.065
    cylinder(o,"carafe_collar",rc*.86,col_h,(0,yc,pz+body_h+col_h/2-.2),"cable_dark",vertices=48,bevel_mm=2)
    lid_h=h*.025
    cylinder(o,"carafe_lid",rc*.70,lid_h,(0,yc,pz+body_h+col_h-.2+lid_h/2),"cable_dark",vertices=48,bevel_mm=2)
    cz_top=pz+body_h+col_h-.2
    cube(o,"carafe_pour_spout",(2.6,2.2,col_h*.8),(-rc*.86-.6,yc,cz_top-col_h*.4),"cable_dark",bevel_mm=3)
    hx=rc+3.0
    z_hi=cz_top-col_h*.5;z_lo=pz+body_h*.30
    line(o,"carafe_handle",[(rc*.80,yc,z_hi),(hx,yc,z_hi),(hx,yc,z_lo),(rc-.2,yc,z_lo)],6,"cable_dark")
    # conical filter basket hanging from the head, above the carafe
    bk_h=h*.15
    bk_top=min(2*rc+1.5,w*.66)
    tapered_leg(o,"swing_filter_basket",bk_top,bk_top*.48,bk_h,(0,yc,head_z0-bk_h/2+.2),"cable_dark",vertices=40)
    cylinder(o,"filter_basket_rim",bk_top/2+.3,.8,(0,yc,head_z0-.2),"cable_dark",vertices=40,bevel_mm=1)
    cube(o,"filter_swing_grip",(2.4,2.0,1.6),(-bk_top/2-.6,yc-1.0,head_z0-1.0),"cable_dark",bevel_mm=3)
    cylinder(o,"drip_stop_valve",.9,.8,(0,yc,head_z0-bk_h-.2),"metal_dark",vertices=24,bevel_mm=1)
    set_dynamic(o,component_rules={"carafe_removable":True,"water_reservoir_refill":True,"swing_filter":True,
                                   "topology":"drip coffee maker: rear reservoir tower, overhanging brew head with swing filter, glass carafe on warming plate",
                                   "material_slots":{"carafe":"glass","body":m,"trim":"cable_dark"}},support_surfaces=[])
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
