"""S0/S1 slot 70 dryer/front_load; authored parametric Form with actual functional topology.

2026-11-14 form QA round 2: the body was a sharp plain box with a knob-and-slot control strip and
a side vent. Now: a cabinet with 2.5 cm rounded edges standing on a recessed dark kick plinth
with four levelling feet; a separate worktop lid with a visible seam; a control fascia with a
condensate-tank drawer (handle slot), a display window, a programme dial and a row of buttons;
a round door (chrome ring, glass, bezel, hinge block, handle) in front of a recessed stainless
drum; and the exhaust as a round collar on the rear panel with a rear vent grille. All inside the
declared bbox; front faces -Y. Visual reference only.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items import _win_batch_64_73 as base
from interior_engine.catalog.registry import number,choice


def _cyl_y(o,n,r,length,c,mat,verts=64,bevel=1.2):
    ob=cylinder(o,n,r,length,c,mat,vertices=verts,bevel_mm=bevel)
    ob.rotation_euler[0]=math.pi/2
    return ob


def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("dryer_front_load")
    door_d=4.0                                 # door assembly depth in front of the cabinet
    rear_d=2.5                                 # exhaust collar depth behind the cabinet
    yf=-d/2+door_d;yb=d/2-rear_d
    cd=yb-yf;cy=(yf+yb)/2
    foot=1.5;kick=9.0;lid=2.0
    zc0=foot+kick;zc1=h-lid
    # recessed kick plinth and levelling feet
    cube(o,"kick_plinth",(w-3,cd-4,kick+.5),(0,cy+1.5,foot+kick/2),"ceramic_charcoal",bevel_mm=6)
    for sx in (-1,1):
        for sy in (-1,1):
            cylinder(o,"levelling_foot_%d_%d"%(sx,sy),1.8,foot+.3,(sx*(w/2-5),cy+sy*(cd/2-5),(foot+.3)/2),"metal_dark",vertices=24,bevel_mm=1)
    # cabinet with rounded edges, separate worktop lid (visible seam)
    cube(o,"cabinet",(w,cd,zc1-zc0),(0,cy,(zc0+zc1)/2),m,bevel_mm=25,segments=5)
    cube(o,"worktop_lid",(w-.4,cd-.4,lid+.05),(0,cy,zc1-.05+(lid+.05)/2),m,bevel_mm=8,segments=4)
    # control fascia: tank drawer, display, dial, buttons
    fz0=h*.80;fz1=zc1-2.6
    fzc=(fz0+fz1)/2;fh=fz1-fz0
    cube(o,"control_fascia",(w-6,.6,fh),(0,yf-.3,fzc),"metal_light",bevel_mm=4)
    cube(o,"tank_drawer_front",(w*.30,.5,fh-2),(-w*.30,yf-.75,fzc),m,bevel_mm=4)
    cube(o,"tank_drawer_handle_slot",(w*.16,.3,1.2),(-w*.30,yf-1.1,fzc-fh*.18),"ceramic_charcoal",bevel_mm=2)
    cube(o,"display_window",(w*.16,.4,fh*.42),(w*.02,yf-.8,fzc+fh*.08),"ceramic_charcoal",bevel_mm=2)
    _cyl_y(o,"programme_dial",min(3.2,fh*.33),1.8,(w*.28,yf-1.2,fzc),"stainless",48,2)
    _cyl_y(o,"dial_pointer",.35,.4,(w*.28,yf-2.2,fzc+min(3.2,fh*.33)*.6),"ceramic_charcoal",12,0)
    for i in range(4):
        _cyl_y(o,"control_button_%d"%i,.8,.7,(-w*.07+i*w*.06,yf-.85,fzc-fh*.26),"lacquer_cream",24,1.5)
    # recessed stainless drum opening and round door
    rad=min(w*.36,(fz0-zc0)*.40)
    dz=zc0+(fz0-zc0)*.48
    _cyl_y(o,"drum_opening_recess",rad*.92,.4,(0,yf-.1,dz),"ceramic_charcoal",96,1)
    _cyl_y(o,"drum_back",rad*.80,.3,(0,yf-.25,dz),"stainless",96,1)
    for i in range(3):
        a=i*2*math.pi/3
        rb=cube(o,"drum_baffle_%d"%i,(rad*.30,.4,1.4),(math.cos(a)*rad*.55,yf-.5,dz+math.sin(a)*rad*.55),"stainless",bevel_mm=2)
        rb.rotation_euler[1]=-a
    _cyl_y(o,"door_ring",rad,1.6,(0,yf-1.1,dz),"stainless",96,4)
    _cyl_y(o,"door_bezel",rad*.84,1.0,(0,yf-2.3,dz),"metal_dark",96,3)
    _cyl_y(o,"door_glass",rad*.72,.8,(0,yf-3.0,dz),"glass_clear",96,3)
    cube(o,"door_hinge_block",(3.0,2.2,rad*.55),(-rad-.9,yf-1.1,dz),"metal_dark",bevel_mm=4)
    cube(o,"door_handle",(2.4,2.0,rad*.45),(rad*.80,yf-door_d+1.0,dz),"stainless",bevel_mm=5)
    # rear panel: exhaust collar and vent grille (exhaust exits at the back, not the side)
    er=min(5.5,w*.09)
    _cyl_y(o,"exhaust_collar",er,rear_d,(w*.28,yb+rear_d/2,zc0+er+4),"metal_light",48,2)
    _cyl_y(o,"exhaust_bore",er*.72,.3,(w*.28,yb+rear_d+.05-.3,zc0+er+4),"ceramic_charcoal",48,0)
    for i in range(6):
        cube(o,"rear_vent_slat_%d"%i,(w*.34,.5,1.0),(-w*.18,yb+.2,h*.55+i*2.2),"metal_dark",bevel_mm=.8)
    return base.metadata(o,w,d,h,None,components={"door_hinged":"left","drum_opening":"front","exhaust":"rear collar",
                                                    "controls":"tank drawer, display, dial, buttons",
                                                    "material_slots":{"window":"glass_clear","drum":"stainless","case":m}})


def install(register):
    w,d,h,material=60,63,85,"lacquer_cream"
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Outside physical width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Outside physical depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Outside physical height (cm)"),
        "finish":choice(material,base.FINS,"Approved visible PBR material slot")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"floor","role":"appliances","clearance_cm":{"front":40,"side":10,"behind":15},
        "support_surfaces":[],
        "description":"dryer/front_load: distinct physically assembled geometry with individual components and material slots; visual reference only, not functional hardware."}
    register("dryer","front_load",generate,params,metadata,
       [{"relation":"floor","description":"Functional clearance and mounting conditions to be checked against actual room and manufacturer."}],
       catalog_label_params=["width","depth","height","finish"])
