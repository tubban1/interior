"""Slot 63: removable-basket air fryer, distinct chassis and pull-out cooking drawer."""
import math
from interior_engine.catalog.modeling import root,cube,line,cylinder
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

def _rrect(a, b, rc, per_corner=8, per_side=3):
    """Rounded rectangle (half sizes a, b, corner radius rc) CCW from +Z, fixed vertex count."""
    rc = max(.3, min(rc, a - .2, b - .2)); out = []
    cs = ((a - rc, b - rc, 0), (-(a - rc), b - rc, .5), (-(a - rc), -(b - rc), 1), (a - rc, -(b - rc), 1.5))
    for cx, cy, q in cs:
        for i in range(per_corner + 1):
            t = math.pi * (q + .5 * i / per_corner)
            out.append((cx + rc * math.cos(t), cy + rc * math.sin(t)))
        # straight run to the next corner (exclusive of both ends)
        nx, ny, nq = cs[(cs.index((cx, cy, q)) + 1) % 4]
        t1 = math.pi * (nq); ex, ey = nx + rc * math.cos(t1), ny + rc * math.sin(t1)
        sx, sy = out[-1]
        for k in range(1, per_side + 1):
            f = k / (per_side + 1); out.append((sx + (ex - sx) * f, sy + (ey - sy) * f))
    return out


def generate(p):
    w,d,h=p["width"],p["depth"],p["height"]
    o=root("air_fryer_basket")
    shell=p["finish"]
    # 2026-11-14 form QA: was a plain rounded cube with a slab drawer and white key strip.
    # Now: a lofted, softly tapered and domed shell (rear at +d/2; handle tip at -d/2), a
    # distinct pull-out basket drawer with a dark parting gap and C-shaped grip, and an inset
    # dark glass display with a turned dial on the upper front.
    ds=d-7.5; A,B=w/2,ds/2; yc=d/2-B; rc=min(w,ds)*.2
    secs=[(1.0,.94),(h*.06,1.0),(h*.56,1.0),(h*.84,.965),
          (h*.90,.950),(h*.95,.915),(h*.98,.875),(h,.82)]
    def sc(z):
        for (z0,s0),(z1,s1) in zip(secs,secs[1:]):
            if z<=z1: return s0+(s1-s0)*max(0.0,(z-z0)/max(1e-6,z1-z0))
        return secs[-1][1]
    V=[];rings=[]
    for z,s_ in secs:
        ring=_rrect(A*s_,B*s_,rc*s_)
        rings.append(list(range(len(V),len(V)+len(ring))));V.extend((x,y+yc,z) for x,y in ring)
    bot=len(V);V.append((0,yc,1.0));top=len(V);V.append((0,yc,h))
    n=len(rings[0]);F=[]
    for a_,b_ in zip(rings,rings[1:]):
        for i in range(n):
            k=(i+1)%n;F.append((a_[i],a_[k],b_[k],b_[i]))
    for i in range(n):
        k=(i+1)%n;F.append((bot,rings[0][k],rings[0][i]));F.append((rings[-1][i],rings[-1][k],top))
    chassis=mesh_object(o,"outer_chassis",V,F,[shell],smooth=True)
    # The top closes in one plane instead of a raised central fan. Flat cap
    # normals avoid the former diamond-shaped highlight across the lid.
    for poly in chassis.data.polygons[(len(rings)-1)*n:]:
        poly.use_smooth=False
    yf=yc-B                                   # shell front plane (flat zone)
    # Upper front control area: dark backing, glass display cover, readout and a turned dial.
    zp=h*.71; yp=yc-B*sc(zp)
    cube(o,"control_panel",(w*.64,1.2,h*.17),(0,yp,zp),"rubber_black",bevel_mm=3)
    cube(o,"display_glass",(w*.34,.5,h*.10),(-w*.1,yp-.7,zp),"glass",bevel_mm=1.5)
    for i in range(3):
        cube(o,"display_digit_%d"%i,(1.3,.2,2.0),(-w*.1-2.0+i*2.0,yp-.6,zp),"glass_opal",bevel_mm=.2)
    dial=cylinder(o,"control_dial",min(2.4,h*.07),1.6,(w*.19,yp-1.2,zp),"stainless",32,1.2)
    dial.rotation_euler[0]=math.pi/2
    cube(o,"dial_pointer",(.35,.3,1.4),(w*.19,yp-2.05,zp+.7),"rubber_black",bevel_mm=.1)
    # Pull-out basket drawer: dark parting gap around a separate front, C-grip with release key.
    z0,z1=h*.10,h*.54; zm=(z0+z1)/2
    cube(o,"drawer_parting_gap",(w*.865,1.0,z1-z0+1.0),(0,yf+.2,zm),"rubber_black",bevel_mm=4)
    cube(o,"drawer_front",(w*.84,4.0,z1-z0),(0,yf-.2,zm),shell,bevel_mm=10)
    fy=yf-2.2; zt=z1-h*.06; gw=min(w*.34,11)
    cube(o,"drawer_handle",(gw,5.4,2.6),(0,fy-2.6,zt),shell,bevel_mm=9)
    cube(o,"handle_grip",(gw,2.4,8.0),(0,-d/2+1.25,zt-3.6),shell,bevel_mm=9)
    cube(o,"handle_lower_return",(gw,4.4,2.0),(0,fy-2.1,zt-7.0),shell,bevel_mm=7)
    cube(o,"basket_release_key",(3.0,1.6,.8),(0,fy-3.4,zt+1.6),"metal_light",bevel_mm=3)
    # Hidden basket and grill inside the chassis (kept for component topology).
    cube(o,"basket_floor",(w*.7,ds*.63,1.8),(0,yc-ds*.08,h*.19),"metal_dark",bevel_mm=1)
    for side,x in (("left",-w*.35),("right",w*.35)):
        cube(o,"basket_wall_"+side,(1.6,ds*.63,h*.19),(x,yc-ds*.08,h*.29),"metal_dark",bevel_mm=1)
    for i in range(6):
        cube(o,"grill_rib_%02d"%i,(w*.62,.65,.9),(0,yc-ds*.33+i*ds*.1,h*.23),"stainless",bevel_mm=.3)
    # Rear exhaust louvres on the back face, following its taper.
    for i in range(7):
        z=h*.55+i*h*.045
        cube(o,"rear_vent_%02d"%i,(w*.5,.7,.65),(0,yc+B*sc(z)+.05,z),"metal_dark",bevel_mm=.2)
    for x in (-w*.33,w*.33):
        for y in (yc-B*.7,yc+B*.7):
            cylinder(o,"rubber_foot_%s_%s"%(round(x,1),round(y,1)),1.5,1.3,(x,y,.65),"rubber_black",20,.5)
    set_dynamic(o,component_rules={"topology":"countertop_appliance_removable_drawer_basket_grill_vent_control",
        "material_slots":{"chassis":shell,"basket":"metal_dark","grill":"stainless","panel":"glass"},
        "movable_components":["drawer_front","drawer_handle","handle_grip","basket_floor"],"not_operational_appliance":True})
    return o

def install(register):
    w,d,h=30,35,34
    ps={"width":number("width",w,24,42,"Appliance width cm"),
        "depth":number("depth",d,28,48,"Appliance depth cm"),
        "height":number("height",h,28,45,"Appliance height cm"),
        "finish":choice("metal_dark",["metal_dark","lacquer_cream"],"Chassis PBR finish")}
    md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"surface","role":"kitchen_appliance",
        "clearance_cm":{"front":45,"side":10,"behind":15},"support_surfaces":[],
        "description":"Basket-style countertop air fryer with independent drawer, grill, controls and rear vents; illustrative, not electrically functional."}
    register("air_fryer","basket",generate,ps,md,
        [{"relation":"surface","description":"Place on stable countertop with manufacturer-specific ventilation clearance."}],
        catalog_label_params=["width","depth","height","finish"])
