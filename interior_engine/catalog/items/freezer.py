"""S0/S1 slot 72 freezer/chest; authored parametric Form with actual functional topology.

2026-11-14 form QA round 2: the freezer was a sharp box with a slab lid and loose hinge cubes on
the back. Now: a cabinet with 3 cm rounded edges on a recessed dark plinth with four levelling
feet; a dark gasket band between cabinet and lid (visible seal line); a rounded lid with an
integrated handle moulding on its front edge; two two-leaf rear hinges whose leaves are
seated on the lid and on the cabinet back; a recessed front control panel (thermostat dial, two
indicator lights), a key lock, and a compressor vent grille on the lower right side. All inside
the declared bbox; front faces -Y. Visual reference only.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items import _win_batch_64_73 as base
from interior_engine.catalog.registry import number,choice


def _cyl_y(o,n,r,length,c,mat,verts=48,bevel=1.0):
    ob=cylinder(o,n,r,length,c,mat,vertices=verts,bevel_mm=bevel)
    ob.rotation_euler[0]=math.pi/2
    return ob


def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("freezer_chest")
    hinge_d=1.6
    yf=-d/2+.6;yb=d/2-hinge_d                   # cabinet front/back (handle and hinges outside)
    cd=yb-yf;cy=(yf+yb)/2
    foot=1.2;plinth=6.0;lid=6.5;gasket=.8
    zc0=foot+plinth;zg=h-lid;zc1=zg-gasket
    cube(o,"plinth",(w-4,cd-4,plinth+.4),(0,cy,foot+plinth/2),"ceramic_charcoal",bevel_mm=8)
    for sx in (-1,1):
        for sy in (-1,1):
            cylinder(o,"levelling_foot_%d_%d"%(sx,sy),1.8,foot+.3,(sx*(w/2-6),cy+sy*(cd/2-6),(foot+.3)/2),"metal_dark",vertices=24,bevel_mm=1)
    cube(o,"insulated_cabinet",(w,cd,zc1-zc0),(0,cy,(zc0+zc1)/2),m,bevel_mm=30,segments=5)
    cube(o,"lid_gasket",(w-1.6,cd-1.6,gasket+.4),(0,cy,zc1+gasket/2),"rubber_black",bevel_mm=4.5)
    cube(o,"lid",(w,cd,lid),(0,cy,zg+lid/2),m,bevel_mm=25,segments=5)
    # integrated handle moulding along the lid front
    cube(o,"lid_handle_moulding",(w*.55,1.2,2.2),(0,yf,zg+1.6),m,bevel_mm=5)
    # rear hinges: lid leaf + cabinet leaf + barrel, all seated on the back surfaces
    for sx in (-1,1):
        x=sx*w*.30
        cube(o,"hinge_lid_leaf_%d"%sx,(9,hinge_d*.6,lid*.6),(x,yb+hinge_d*.3,zg+lid*.45),"stainless",bevel_mm=2)
        cube(o,"hinge_body_leaf_%d"%sx,(9,hinge_d*.6,7),(x,yb+hinge_d*.3,zc1-3.5),"stainless",bevel_mm=2)
        bar=cylinder(o,"hinge_barrel_%d"%sx,hinge_d*.5,9.4,(x,yb+hinge_d*.5,zc1+gasket/2),"stainless",vertices=24,bevel_mm=1)
        bar.rotation_euler[1]=math.pi/2
    # front control panel (recessed dark plate), dial, indicator lights, lock
    px,pz=w*.36,zc1-8
    cube(o,"control_panel",(13,.4,6),(px,yf-.1,pz),"ceramic_charcoal",bevel_mm=1.5)
    _cyl_y(o,"thermostat_dial",1.8,.9,(px-3,yf-.6,pz),"stainless",48,1.5)
    _cyl_y(o,"indicator_power",.45,.3,(px+2.5,yf-.4,pz+1.2),"leaf_green",16,0)
    _cyl_y(o,"indicator_alarm",.45,.3,(px+2.5,yf-.4,pz-1.2),"terracotta",16,0)
    _cyl_y(o,"key_lock",1.0,.5,(0,yf-.25,zc1-4),"brass",32,1)
    # compressor vent grille on the lower right side
    for i in range(7):
        cube(o,"compressor_vent_slat_%d"%i,(.5,cd*.30,1.0),(w/2-.25,cy+cd*.22,zc0+4+i*2.2),"metal_dark",bevel_mm=.8)
    return base.metadata(o,w,d,h,"top",25,{"hinged_lid":"opens toward rear; not animated","gasket":"continuous seal band",
                                           "compressor":"side vent grille detail only","thermal_function":"not simulated"})


def install(register):
    w,d,h,material=108,64,87,"lacquer_cream"
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Outside physical width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Outside physical depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Outside physical height (cm)"),
        "finish":choice(material,base.FINS,"Approved visible PBR material slot")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"floor","role":"appliances","clearance_cm":{"front":40,"side":10,"behind":15},
        "support_surfaces":[],
        "description":"freezer/chest: distinct physically assembled geometry with individual components and material slots; visual reference only, not functional hardware."}
    register("freezer","chest",generate,params,metadata,
       [{"relation":"floor","description":"Functional clearance and mounting conditions to be checked against actual room and manufacturer."}],
       catalog_label_params=["width","depth","height","finish"])
