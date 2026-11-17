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
    # 2026-11-17 repair r5 (box-pad handle, blank display, featureless near-black body with a pale
    # flat top): the shell is 0.15 cm inside the box so a stainless trim band can wrap it, the
    # top carries a raised matte cover plate, the display shows lit seven-segment digits on gloss
    # black, the drawer has a viewing window and a real stick handle with a release key.
    ds=d-9.0; A,B=w/2-.15,ds/2-.15; yc=d/2-.15-B; rc=min(w,ds)*.2
    ht=h-.5                                   # shell top; the cover plate rises to h
    secs=[(1.0,.94),(ht*.06,1.0),(ht*.56,1.0),(ht*.84,.965),
          (ht*.90,.950),(ht*.95,.915),(ht*.98,.875),(ht,.82)]
    def sc(z):
        for (z0,s0),(z1,s1) in zip(secs,secs[1:]):
            if z<=z1: return s0+(s1-s0)*max(0.0,(z-z0)/max(1e-6,z1-z0))
        return secs[-1][1]
    def loft(part,sections,mat,cap_bottom=True,cap_top=True,smooth=True):
        """Loft rounded-rectangle sections [(half_x, half_y, corner_r, z), ...] (bottom to top)."""
        V=[];rings=[]
        for a_,b_,r_,z in sections:
            ring=_rrect(a_,b_,r_)
            rings.append(list(range(len(V),len(V)+len(ring))));V.extend((x,y+yc,z) for x,y in ring)
        n=len(rings[0]);F=[]
        for a_,b_ in zip(rings,rings[1:]):
            for i in range(n):
                k=(i+1)%n;F.append((a_[i],a_[k],b_[k],b_[i]))
        nside=len(F)
        if cap_bottom:
            bot=len(V);V.append((0,yc,sections[0][3]))
            for i in range(n):
                k=(i+1)%n;F.append((bot,rings[0][k],rings[0][i]))
        if cap_top:
            top=len(V);V.append((0,yc,sections[-1][3]))
            for i in range(n):
                k=(i+1)%n;F.append((rings[-1][i],rings[-1][k],top))
        ob=mesh_object(o,part,V,F,[mat],smooth=smooth)
        return ob,nside,n
    chassis,nside,n=loft("outer_chassis",[(A*s_,B*s_,rc*s_,z) for z,s_ in secs],shell)
    # Flat caps keep flat normals (no fan-shaped highlight across the lid).
    for poly in chassis.data.polygons[nside:]:
        poly.use_smooth=False
    # Raised matte cover plate on the lid (hides the bare metallic cap, reads as a moulded top).
    plate,ps_,pn=loft("top_cover_plate",[(A*.80,B*.80,rc*.80,ht-.25),(A*.80,B*.80,rc*.80,h-.2),
                                         (A*.80-.2,B*.80-.2,rc*.80-.2,h)],"vinyl_charcoal",smooth=False)
    for poly in plate.data.polygons[:pn]:
        poly.use_smooth=True
    # Stainless trim band between the control zone and the drawer (closed rectangular section).
    band,bs_,bn=loft("trim_band",[(A-.4,B-.4,rc-.4,h*.572),(A+.15,B+.15,rc+.15,h*.572),
                                  (A+.15,B+.15,rc+.15,h*.597),(A-.4,B-.4,rc-.4,h*.597)],"stainless",False,False,smooth=False)
    for poly in band.data.polygons[bn:2*bn]:
        poly.use_smooth=True
    yf=yc-B                                   # shell front plane (flat zone)
    # Upper front control area: matte bezel, gloss display with lit digits, turned dial.
    zp=h*.71; yp=yc-B*sc(zp)
    cube(o,"control_panel",(w*.64,1.2,h*.17),(0,yp,zp),"rubber_black",bevel_mm=3)
    dxc=-w*.1
    cube(o,"display_glass",(w*.34,.5,h*.10),(dxc,yp-.7,zp),"display_gloss_black",bevel_mm=1.5)
    # seven-segment readout "180": bars 0.15 cm proud of the display face
    L,t=.85,.26;q=(L+t)/2;yd=yp-1.0
    seg={"a":(0,2*q,1),"g":(0,0,1),"d":(0,-2*q,1),"b":(q,q,0),"c":(q,-q,0),"f":(-q,q,0),"e":(-q,-q,0)}
    for i,lit in enumerate(("bc","abcdefg","abcdef")):
        for name in lit:
            sx_,sz_,horiz=seg[name]
            cube(o,"display_digit_%d_%s"%(i,name),(L,.2,t) if horiz else (t,.2,L),
                 (dxc-2.0+i*2.0+sx_,yd,zp+sz_),"ceramic_white",bevel_mm=0)
    dr=min(2.4,h*.07)
    bez=cylinder(o,"dial_bezel",dr+.45,.5,(w*.19,yp-.75,zp),"metal_light",48,1)
    bez.rotation_euler[0]=math.pi/2
    dial=cylinder(o,"control_dial",dr,1.6,(w*.19,yp-1.2,zp),"stainless",32,1.2)
    dial.rotation_euler[0]=math.pi/2
    cube(o,"dial_pointer",(.35,.3,1.4),(w*.19,yp-2.05,zp+.7),"rubber_black",bevel_mm=.1)
    # Pull-out basket drawer: dark parting gap around a separate front with a viewing window.
    z0,z1=h*.10,h*.54; zm=(z0+z1)/2
    cube(o,"drawer_parting_gap",(w*.865,2.4,z1-z0+1.0),(0,yf+.9,zm),"rubber_black",bevel_mm=4)
    cube(o,"drawer_front",(w*.84,3.2,z1-z0),(0,yf-.2,zm),shell,bevel_mm=10)
    fy=yf-1.8                                 # drawer face
    cube(o,"drawer_window",(w*.44,.5,(z1-z0)*.30),(0,fy-.05,z0+(z1-z0)*.27),"glass_ceramic_black",bevel_mm=2)
    # Stick handle: flared root on the drawer face, rounded grip bar, finger-stop tip, release key.
    zt=z1-h*.10; gw=min(w*.16,5.2)
    cube(o,"drawer_handle",(gw+1.8,1.6,5.0),(0,fy-.6,zt),"vinyl_charcoal",bevel_mm=5)
    ytip=-d/2
    cube(o,"handle_grip",(gw,fy+.3-(ytip+.4),3.2),(0,(fy+.3+ytip+.4)/2,zt),"vinyl_charcoal",bevel_mm=12)
    cube(o,"handle_lower_return",(gw+.2,1.8,4.6),(0,ytip+.9,zt-.5),"vinyl_charcoal",bevel_mm=7)
    cube(o,"basket_release_key",(gw*.5,2.4,.7),(0,fy-2.6,zt+1.6+.15),"metal_light",bevel_mm=2.5)
    # Hidden basket and grill inside the chassis (kept for component topology).
    cube(o,"basket_floor",(w*.7,ds*.63,1.8),(0,yc-ds*.08,h*.19),"metal_dark",bevel_mm=1)
    for side,x in (("left",-w*.35),("right",w*.35)):
        cube(o,"basket_wall_"+side,(1.6,ds*.63,h*.19),(x,yc-ds*.08,h*.29),"metal_dark",bevel_mm=1)
    for i in range(6):
        cube(o,"grill_rib_%02d"%i,(w*.62,.65,.9),(0,yc-ds*.33+i*ds*.1,h*.23),"stainless",bevel_mm=.3)
    # Rear exhaust louvres on the back face, following its taper.
    for i in range(7):
        z=h*.62+i*h*.035
        cube(o,"rear_vent_%02d"%i,(w*.5,.7,.65),(0,yc+B*sc(z)-.25,z),"rubber_black",bevel_mm=.2)
    for x in (-w*.33,w*.33):
        for y in (yc-B*.7,yc+B*.7):
            cylinder(o,"rubber_foot_%s_%s"%(round(x,1),round(y,1)),1.5,1.3,(x,y,.65),"rubber_black",20,.5)
    set_dynamic(o,component_rules={"topology":"countertop_appliance_removable_drawer_basket_grill_vent_control",
        "material_slots":{"chassis":shell,"basket":"metal_dark","grill":"stainless","panel":"display_gloss_black","handle":"vinyl_charcoal","trim":"stainless"},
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
