"""Slot 63: removable-basket air fryer, distinct chassis and pull-out cooking drawer."""
import math
from interior_engine.catalog.modeling import root,cube,line,cylinder
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items.tableware import material_variant

OPEN=7.0   # cm the basket drawer rests pulled out (shows the basket; adds to the bbox depth)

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
    # 2026-11-17 repair r7 (placeholder lid slab, blocky stub handle, lock-like dial, sticker
    # window): the shell itself now closes in a continuous shallow dome (no separate lid plate),
    # the body is deeper with a short bar handle on two arms, the dial is a dark knob in a
    # stainless bezel with a lit index mark, and the drawer front is plain.
    # 2026-11-17 repair r9 (slab drawer bolted on the front, basket never visible, smeared flat
    # patch on the lid, single dull colour, narrow drawer over a featureless block):
    # - the drawer front is a curved panel that continues the shell (0.3 cm proud, wrapping both
    #   front corners, 92 % of the body width) and closes a real opening cut in the chassis, framed
    #   by a dark gasket bezel; the drawer rests pulled out OPEN cm so the non-stick pan, its
    #   rolled stainless rim and the grill rack are seen from above (bbox depth = depth + OPEN);
    # - the crown is one continuous smooth dome down to the pole (no flat cap) with a fine
    #   stainless lid seam; the dark-metal finish is a graphite variant with a clear satin sheen;
    # - a stainless accent line crosses the lower drawer front.
    ds=d-6.0; A,B=w/2-.15,ds/2-.15; yc=d/2-.15-B; rc=min(w,ds)*.2
    rc=max(.3,min(rc,A-.2,B-.2))
    z0,z1=h*.10,h*.54; zm=(z0+z1)/2
    zs=h*.84; S0=.965
    secs=[(1.0,.94),(h*.06,1.0),(z0,1.0),(z1,1.0),(h*.56,1.0),(zs,S0)]
    for ph in (9,18,27,36,45,54,62,69,75,80,84,87,89):
        t=math.radians(ph)
        secs.append((zs+(h-zs)*math.sin(t)**.75,S0*math.cos(t)**.42))
    def sc(z):
        for (za,s0),(zb,s1) in zip(secs,secs[1:]):
            if z<=zb: return s0+(s1-s0)*max(0.0,(z-za)/max(1e-6,zb-za))
        return secs[-1][1]
    def setmat(ob,mat):
        for i in range(len(ob.data.materials)): ob.data.materials[i]=mat
        return ob
    shell_mat=material_variant("metal_dark","air_fryer_graphite_r9",color="#3A3B3E",rough=.33) if shell=="metal_dark" else None
    def loft(part,sections,mat,cap_bottom=True,cap_top=True,smooth=True,hole=None):
        """Loft rounded-rectangle sections [(half_x, half_y, corner_r, z), ...] (bottom to top).
        hole=(band, i0, i1) leaves the side quads i0..i1-1 of that band open."""
        V=[];rings=[]
        for a_,b_,r_,z in sections:
            ring=_rrect(a_,b_,r_)
            rings.append(list(range(len(V),len(V)+len(ring))));V.extend((x,y+yc,z) for x,y in ring)
        n=len(rings[0]);F=[]
        for j,(a_,b_) in enumerate(zip(rings,rings[1:])):
            for i in range(n):
                if hole and j==hole[0] and hole[1]<=i<hole[2]: continue
                k=(i+1)%n;F.append((a_[i],a_[k],b_[k],b_[i]))
        nside=len(F)
        if cap_bottom:
            bot=len(V);V.append((0,yc,sections[0][3]))
            for i in range(n):
                k=(i+1)%n;F.append((bot,rings[0][k],rings[0][i]))
        if cap_top:
            top=len(V);V.append((0,yc,h if hole else sections[-1][3]))
            for i in range(n):
                k=(i+1)%n;F.append((rings[-1][i],rings[-1][k],top))
        ob=mesh_object(o,part,V,F,[mat],smooth=smooth)
        return ob,nside,n
    # Drawer opening: ring vertices 27..41 (33.75 deg into each front corner) of the z0..z1 band.
    chassis,nside,n=loft("outer_chassis",[(A*s_,B*s_,rc*s_,z) for z,s_ in secs],shell,hole=(2,27,41))
    if shell_mat: setmat(chassis,shell_mat)
    # The flat underside keeps flat normals; the crown stays smooth right up to the pole.
    for poly in chassis.data.polygons[nside:nside+n]:
        poly.use_smooth=False
    # Fine stainless lid seam following the dome.
    zl,sl=secs[10]
    ring=[(x,y+yc,zl) for x,y in _rrect(A*sl,B*sl,rc*sl)]
    line(o,"lid_seam_ring",ring+[ring[0]],1.1,"stainless")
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
    L,t=.85,.26;q=(L+t)/2;yd_=yp-1.0
    seg={"a":(0,2*q,1),"g":(0,0,1),"d":(0,-2*q,1),"b":(q,q,0),"c":(q,-q,0),"f":(-q,q,0),"e":(-q,-q,0)}
    for i,lit in enumerate(("bc","abcdefg","abcdef")):
        for name in lit:
            sx_,sz_,horiz=seg[name]
            cube(o,"display_digit_%d_%s"%(i,name),(L,.2,t) if horiz else (t,.2,L),
                 (dxc-2.0+i*2.0+sx_,yd_,zp+sz_),"ceramic_white",bevel_mm=0)
    dr=min(2.4,h*.07); xk=w*.19
    bez=cylinder(o,"dial_bezel",dr+.45,.5,(xk,yp-.75,zp),"stainless",48,1)
    bez.rotation_euler[0]=math.pi/2
    dial=cylinder(o,"control_dial",dr,1.8,(xk,yp-1.2,zp),"vinyl_charcoal",48,3)
    dial.rotation_euler[0]=math.pi/2
    cube(o,"dial_index_mark",(.3,.25,.9),(xk,yp-2.15,zp+dr-.85),"ceramic_white",bevel_mm=0)
    # ---- curved front solids that follow the shell (signed angle al from straight ahead, deg;
    # e = offset outside the shell surface, cm; dy = slide along Y) ----
    def fpt(al,e,dy):
        t_=1.5*math.pi+math.radians(al); cx_=(A-rc)*(1 if al>0 else -1)
        return (cx_+(rc+e)*math.cos(t_),yc-(B-rc)+(rc+e)*math.sin(t_)+dy)
    def fcurve(a0,a1,e,dy):
        """Points left to right for al in [a0,a1] (the straight front lies at al=0)."""
        def arc(u0,u1):
            m=max(2,int(math.ceil(abs(u1-u0)/5.625)))
            return [fpt(u0+(u1-u0)*k/m,e,dy) for k in range(m+1)]
        if a1<=0 or a0>=0: return arc(a0,a1)
        left=arc(a0,-1e-9); right=arc(1e-9,a1)
        xs=[-(A-rc)+2*(A-rc)*k/4 for k in (1,2,3)]
        return left+[(x,yc-B-e+dy) for x in xs]+right
    def strip(V,F,flat,a0,a1,e0,e1,za,zb,dy=0.0):
        O=fcurve(a0,a1,e1,dy); I=fcurve(a0,a1,e0,dy); m=len(O); b0=len(V)
        for (ox,oy),(ix,iy) in zip(O,I):
            V.extend([(ox,oy,za),(ox,oy,zb),(ix,iy,za),(ix,iy,zb)])
        for i in range(m-1):
            p_=b0+4*i; q_=p_+4
            F.append((p_,q_,q_+1,p_+1)); F.append((p_+2,p_+3,q_+3,q_+2))
        for i in range(m-1):
            p_=b0+4*i; q_=p_+4
            flat.append(len(F)); F.append((p_+1,q_+1,q_+3,p_+3))
            flat.append(len(F)); F.append((p_,p_+2,q_+2,q_))
        e_=b0+4*(m-1)
        flat.append(len(F)); F.append((b0,b0+1,b0+3,b0+2))
        flat.append(len(F)); F.append((e_,e_+2,e_+3,e_+1))
    def solid(part,strips,mat,bevel_mm=0,dy=0.0):
        V=[];F=[];flat=[]
        for a0,a1,e0,e1,za,zb in strips:
            strip(V,F,flat,a0,a1,e0,e1,za,zb,dy)
        ob=mesh_object(o,part,V,F,[mat],smooth=True,bevel_mm=bevel_mm)
        for i in flat: ob.data.polygons[i].use_smooth=False
        return ob
    AD=56.25                                  # drawer edge (matches the chassis opening)
    # Dark gasket bezel framing the opening in the chassis (top / bottom rails, two side posts).
    solid("drawer_opening_bezel",[(-AD-5.5,AD+5.5,-1.0,.12,z1,z1+.55),(-AD-5.5,AD+5.5,-1.0,.12,z0-.55,z0),
                                  (-AD-5.3,-AD,-.95,.10,z0-.3,z1+.3),(AD,AD+5.3,-.95,.10,z0-.3,z1+.3)],"rubber_black")
    # Pull-out drawer, resting OPEN cm out: curved front, pan, rack, rim, handle.
    yd=yf-OPEN
    front=solid("drawer_front",[(-AD+.6,AD-.6,-1.5,.3,z0+.12,z1-.12)],shell,bevel_mm=1.5,dy=-OPEN)
    if shell_mat: setmat(front,shell_mat)
    za_=z0+h*.085
    solid("drawer_accent_line",[(-44,44,.15,.4,za_,za_+.45)],"stainless",dy=-OPEN)
    fy=yd-.3                                  # drawer face (flat zone)
    # Bar handle: one bent tube (two arms rooted 0.6 cm inside the drawer front, rounded corners,
    # straight grip whose front reaches -d/2-OPEN) with a stainless ferrule at each root.
    zt=z1-h*.10; hx=min(w*.2,6.5); tr=.9; yg=-d/2-OPEN+tr; rr=min(1.6,(fy-yg)*.6)
    pts=[(-hx,fy+.6,zt)]
    for cx_,t0 in ((-hx+rr,math.pi),(hx-rr,1.5*math.pi)):
        pts+=[(cx_+rr*math.cos(t0+.5*math.pi*k/6),yg+rr+rr*math.sin(t0+.5*math.pi*k/6),zt) for k in range(7)]
    pts.append((hx,fy+.6,zt))
    line(o,"drawer_handle",pts,tr*10,"rubber_black")
    for s_,nm in ((-1,"left"),(1,"right")):
        fer=cylinder(o,"handle_ferrule_"+nm,tr+.35,.7,(s_*hx,fy-.25,zt),"stainless",32,1)
        fer.rotation_euler[0]=math.pi/2
    # Non-stick pan behind the front (walls rooted inside the curved front), grill rack, rolled rim.
    pan=material_variant("metal_dark","air_fryer_nonstick_r9",color="#2B2C2E",rough=.5)
    xp=(A-rc)+rc*.5; ya=yd+1.3; yb=ya+min(ds*.78,ds-OPEN-3.0); zr=z1-1.0
    setmat(cube(o,"basket_floor",(2*xp-.2,yb-.05-(ya+.1),.8),(0,(ya+.1+yb-.05)/2,z0+.9),"metal_dark",bevel_mm=1),pan)
    for side,s_ in (("left",-1),("right",1)):
        setmat(cube(o,"basket_wall_"+side,(.8,yb-.1-ya,zr-(z0+.9)),(s_*(xp-.4),(ya+yb-.1)/2,(z0+.9+zr)/2),"metal_dark",bevel_mm=1),pan)
    setmat(cube(o,"basket_back_wall",(2*xp-.2,.8,zr-.05-(z0+.95)),(0,yb-.4,(z0+.95+zr-.05)/2),"metal_dark",bevel_mm=1),pan)
    zg=z0+3.2; nr=8
    for i in range(nr):
        cube(o,"grill_rib_%02d"%i,(2*xp-1.4,.7,.7),(0,ya+2.2+i*(yb-ya-4.4)/(nr-1),zg),"stainless",bevel_mm=.3)
    cube(o,"grill_spine",(.7,yb-ya-1.8,.6),(0,(ya+yb)/2,zg-.2),"stainless",bevel_mm=.3)
    rx,ry0,ry1,rq=xp-.4,ya+.4,yb-.4,1.0
    rim=[]
    for cx_,cy_,t0 in ((rx-rq,ry1-rq,0),(-rx+rq,ry1-rq,.5),(-rx+rq,ry0+rq,1),(rx-rq,ry0+rq,1.5)):
        rim+=[(cx_+rq*math.cos(math.pi*(t0+.5*k/5)),cy_+rq*math.sin(math.pi*(t0+.5*k/5)),zr) for k in range(6)]
    line(o,"basket_rim",rim+[rim[0]],2.8,"stainless")
    # Rear exhaust louvres on the back face, following its taper.
    for i in range(7):
        z=h*.62+i*h*.035
        cube(o,"rear_vent_%02d"%i,(w*.5,.7,.65),(0,yc+B*sc(z)-.25,z),"rubber_black",bevel_mm=.2)
    for x in (-w*.33,w*.33):
        for y in (yc-B*.7,yc+B*.7):
            cylinder(o,"rubber_foot_%s_%s"%(round(x,1),round(y,1)),1.5,1.3,(x,y,.65),"rubber_black",20,.5)
    set_dynamic(o,component_rules={"topology":"countertop_appliance_removable_drawer_basket_grill_vent_control",
        "material_slots":{"chassis":shell,"basket":"metal_dark","grill":"stainless","panel":"display_gloss_black","handle":"rubber_black","trim":"stainless"},
        "movable_components":["drawer_front","drawer_accent_line","drawer_handle","handle_ferrule_left","handle_ferrule_right","basket_floor","basket_wall_left","basket_wall_right","basket_back_wall","basket_rim","grill_spine"],"not_operational_appliance":True})
    return o

def install(register):
    w,d,h=30,35,34
    ps={"width":number("width",w,24,42,"Appliance width cm"),
        "depth":number("depth",d,28,48,"Appliance depth cm"),
        "height":number("height",h,28,45,"Appliance height cm"),
        "finish":choice("metal_dark",["metal_dark","lacquer_cream"],"Chassis PBR finish")}
    md={"bbox_cm":{"min":[-w/2,-d/2-OPEN,0],"max":[w/2,d/2,h],"size":[w,d+OPEN,h]},
        "mount":"surface","role":"kitchen_appliance",
        "clearance_cm":{"front":45,"side":10,"behind":15},"support_surfaces":[],
        "description":"Basket-style countertop air fryer with independent drawer, grill, controls and rear vents; illustrative, not electrically functional."}
    register("air_fryer","basket",generate,ps,md,
        [{"relation":"surface","description":"Place on stable countertop with manufacturer-specific ventilation clearance."}],
        catalog_label_params=["width","depth","height","finish"])
