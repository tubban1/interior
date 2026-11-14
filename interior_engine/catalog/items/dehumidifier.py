"""S0/S1 slot 68 dehumidifier/ducted; authored parametric Form with actual functional topology.

2026-11-14 form QA round 2: the unit had no duct (only a black half ring on the side) and no
controls. It is now a rounded cabinet on four swivel castors with: a top-front control panel
(display window and four buttons), a recessed top carry handle, a framed front intake grille with
louvres, a removable water tank with a finger-pull recess and level window, a rear filter grille
and a round duct spigot on the upper back (collar, ribbed spigot and a short ribbed flexible duct
stub). All parts sit inside the declared bbox; front faces -Y. Visual reference only.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items import _win_batch_64_73 as base
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic


def _cyl_y(o,n,r,length,c,mat,verts=64,bevel=1.2):
    ob=cylinder(o,n,r,length,c,mat,vertices=verts,bevel_mm=bevel)
    ob.rotation_euler[0]=math.pi/2
    return ob


def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("dehumidifier_ducted")
    cz=6.0                                      # castor height
    duct=min(8.0,d*.22)                         # spigot + duct stub depth behind the cabinet
    yf=-d/2+.6                                  # cabinet front face (front parts .6 proud)
    yb=d/2-duct                                 # cabinet back face
    cd=yb-yf;cy=(yf+yb)/2
    top=h-.4                                    # cabinet top; panel and buttons rise to h
    cube(o,"cabinet_shell",(w,cd,top-cz),(0,cy,cz+(top-cz)/2),m,bevel_mm=35,segments=5)
    # top-front control panel (behind the 3.5 cm front roundover) and recessed carry handle
    py=yf+cd*.30
    cube(o,"control_panel",(w*.70,cd*.24,.3),(0,py,top+.1),"ceramic_charcoal",bevel_mm=1)
    cube(o,"display_window",(w*.18,cd*.12,.2),(-w*.18,py,top+.3),"glass_opal",bevel_mm=.5)
    for i in range(4):
        cylinder(o,"control_button_%d"%i,1.1,.4,(w*.02+i*w*.09,py,top+.2),"lacquer_cream",vertices=32,bevel_mm=1)
    cube(o,"carry_handle_recess",(w*.42,cd*.14,.4),(0,yb-cd*.30,top),"ceramic_charcoal",bevel_mm=1.5)
    # front intake grille: frame + louvres
    gz0,gz1=h*.48,h*.86
    gh=gz1-gz0;gw=w*.76
    for nm,s,c in (("top",(gw,.6,1.4),(0,yf-.3,gz1-.7)),("bottom",(gw,.6,1.4),(0,yf-.3,gz0+.7)),
                   ("left",(1.4,.6,gh),(-gw/2+.7,yf-.3,(gz0+gz1)/2)),("right",(1.4,.6,gh),(gw/2-.7,yf-.3,(gz0+gz1)/2))):
        cube(o,"intake_grille_frame_"+nm,s,c,"metal_dark",bevel_mm=1.5)
    cube(o,"intake_filter_backing",(gw-2.8,.2,gh-2.8),(0,yf-.1,(gz0+gz1)/2),"ceramic_charcoal",bevel_mm=0)
    nl=int((gh-3)/2.2)
    for i in range(nl):
        cube(o,"intake_louvre_%02d"%i,(gw-2.8,.5,1.0),(0,yf-.3,gz0+1.9+i*2.2),"metal_light",bevel_mm=.8)
    # water tank: separate drawer front with seam, finger pull and level window
    tz0,tz1=cz+3,h*.42
    cube(o,"water_tank_front",(w*.80,.6,tz1-tz0),(0,yf-.3,(tz0+tz1)/2),m,bevel_mm=2.2)
    cube(o,"tank_finger_pull",(w*.30,.4,1.6),(0,yf-.4,tz1-3),"ceramic_charcoal",bevel_mm=1.5)
    cube(o,"tank_level_window",(2.2,.3,(tz1-tz0)*.55),(w*.30,yf-.45,(tz0+tz1)/2-1),"glass_opal",bevel_mm=1)
    # rear filter grille
    for i in range(8):
        cube(o,"rear_filter_slat_%d"%i,(w*.60,.5,1.0),(0,yb+.2,h*.20+i*2.2),"metal_dark",bevel_mm=.8)
    # round duct spigot on the upper back: collar, spigot tube, ribbed flexible duct stub
    dr=min(w,h)*.16;dz=h*.70
    _cyl_y(o,"duct_collar",dr+1.6,1.4,(0,yb+.5,dz),"metal_dark")
    _cyl_y(o,"duct_spigot",dr,duct*.45,(0,yb+duct*.225,dz),"metal_light")
    for i in range(4):
        _cyl_y(o,"flex_duct_rib_%d"%i,dr+.5,duct*.11,(0,yb+duct*.50+i*duct*.125,dz),"ceramic_charcoal",64,2.5)
    _cyl_y(o,"flex_duct_core",dr-.1,duct*.55,(0,yb+duct*.70,dz),"ceramic_charcoal",64,1)
    # swivel castors: mounting plate, fork, wheel
    for sx in (-1,1):
        for sy in (-1,1):
            x,y=sx*(w/2-6),cy+sy*(cd/2-6)
            cylinder(o,"castor_plate_%d_%d"%(sx,sy),2.6,.6,(x,y,cz-.3),"metal_dark",vertices=32,bevel_mm=1)
            cube(o,"castor_fork_%d_%d"%(sx,sy),(3.4,3.0,2.4),(x,y,cz-1.8),"metal_dark",bevel_mm=3)
            wh=cylinder(o,"castor_wheel_%d_%d"%(sx,sy),1.8,1.6,(x,y,1.8),"rubber_black",vertices=32,bevel_mm=3)
            wh.rotation_euler[1]=math.pi/2
    return base.metadata(o,w,d,h,None,components={"drain_drawer":"removable water tank","duct_port":"round spigot on upper back with flexible duct stub",
                                                    "controls":"top front panel with display and buttons",
                                                    "material_slots":{"tank":m,"shell":m,"grille":"metal_dark"}})


def install(register):
    w,d,h,material=44,33,72,"lacquer_cream"
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Outside physical width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Outside physical depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Outside physical height (cm)"),
        "finish":choice(material,base.FINS,"Approved visible PBR material slot")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"floor","role":"appliances","clearance_cm":{"front":40,"side":10,"behind":15},
        "support_surfaces":[],
        "description":"dehumidifier/ducted: distinct physically assembled geometry with individual components and material slots; visual reference only, not functional hardware."}
    register("dehumidifier","ducted",generate,params,metadata,
       [{"relation":"floor","description":"Functional clearance and mounting conditions to be checked against actual room and manufacturer."}],
       catalog_label_params=["width","depth","height","finish"])
