"""S1 slot 61: filled duvet cover: lofted, crumpled envelope with a soft rolled edge, contrast welt
cord on the edge shoulder and a buttoned envelope flap (brass buttons) across the foot end."""
import math
from interior_engine.catalog.modeling import root,line,cylinder
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

def _outline(a, b, rc, step=4.0):
    """Rounded-rectangle core outline (half sizes a, b; corner radius rc), CCW seen from +Z,
    sampled by arc length. Returns [(x, y, nx, ny)] with outward unit normals."""
    rc = max(.5, min(rc, a - .5, b - .5))
    out = []
    def side(x0, y0, x1, y1, nx, ny):
        L = math.hypot(x1 - x0, y1 - y0); n = max(2, int(math.ceil(L / step)))
        for i in range(n):
            t = i / n; out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, nx, ny))
    def corner(cx, cy, a0):
        for i in range(6):
            ang = a0 + math.pi / 2 * i / 6
            out.append((cx + rc * math.cos(ang), cy + rc * math.sin(ang), math.cos(ang), math.sin(ang)))
    side(a, -(b - rc), a, b - rc, 1, 0); corner(a - rc, b - rc, 0)
    side(a - rc, b, -(a - rc), b, 0, 1); corner(-(a - rc), b - rc, math.pi / 2)
    side(-a, b - rc, -a, -(b - rc), -1, 0); corner(-(a - rc), -(b - rc), math.pi)
    side(-(a - rc), -b, a - rc, -b, 0, -1); corner(a - rc, -(b - rc), 1.5 * math.pi)
    return out


def _wrinkle(x, y):
    """Deterministic crumpled-cloth relief in about [-.6, .9] (cm inputs).
    2026-11-17 review r5 (still read as a flat rigid slab: the r3 folds were 140 cm long waves of
    ~1 cm, i.e. slopes of 0.05 that no light picks up): pinched fabric folds instead. Three
    families of narrow raised creases (34 / 23 / 15 cm apart, each crest ~5 cm wide with broad
    slack valleys between) run in different directions over a domain that is warped so no crease
    is straight; each family lives in soft patches, so creases start, fade and cross like a shaken
    duvet; a slow billow underneath."""
    u = x + 10.0 * math.sin(y * .031 + 1.1) + 4.0 * math.sin(y * .083 + x * .02 + .5)
    v = y + 9.0 * math.sin(x * .027 + 2.0) + 4.0 * math.sin(x * .071 - y * .015 + 1.7)

    def ridge(t, wd):
        s = math.sin(t) / wd
        return math.exp(-s * s)

    def patch(t):
        return .5 + .5 * math.sin(t)

    f1 = ridge((u * .74 + v * .67) * math.pi / 34.0, .42) * (.25 + .75 * patch(x * .017 - y * .012 + .6))
    f2 = ridge((-u * .42 + v * .91) * math.pi / 23.0 + 1.0, .46) * (.15 + .85 * patch(x * .013 + y * .019 + 2.9))
    f3 = ridge((u * .97 + v * .26) * math.pi / 15.0 + 2.2, .5) * patch(-x * .022 + y * .016 + 4.4) ** 2
    billow = math.sin(x * .03 + y * .018 + .7) * math.sin(y * .024 - .5)
    return .55 * f1 + .45 * f2 + .22 * f3 + .3 * billow - .3


PIPING = {"linen": "fabric_ink", "cotton": "fabric_ink", "velvet": "linen"}


def _band(V, F, x0, x1, y0, y1, nx, ny, ztop, zbot):
    """Closed thin slab whose top and bottom follow height functions ztop(x, y) / zbot(x, y)."""
    def grid(fz):
        base = len(V)
        for j in range(ny + 1):
            y = y0 + (y1 - y0) * j / ny
            for i in range(nx + 1):
                x = x0 + (x1 - x0) * i / nx
                V.append((x, y, fz(x, y)))
        return base
    T, B = grid(ztop), grid(zbot)
    w = nx + 1
    for j in range(ny):
        for i in range(nx):
            a = j * w + i
            F.append((T + a, T + a + 1, T + a + w + 1, T + a + w))          # up
            F.append((B + a, B + a + w, B + a + w + 1, B + a + 1))          # down
    ring = [j * w for j in range(ny, -1, -1)] + [i for i in range(1, nx + 1)] +            [j * w + nx for j in range(1, ny + 1)] + [ny * w + i for i in range(nx - 1, 0, -1)]
    # ring: perimeter CCW seen from +Z (x0,y1 -> x0,y0 -> x1,y0 -> x1,y1 -> back)
    n = len(ring)
    for k in range(n):
        p, q = ring[k], ring[(k + 1) % n]
        F.append((T + q, T + p, B + p, B + q))


def generate(p):
    w,d,h=p["width"],p["depth"],p["height"]
    o=root("bed_linen_duvet_cover")
    fabric=p["fabric"]
    # One closed, smooth-shaded filled envelope: flat resting underside, soft rolled edge, lofted
    # centre and crumpled folds on the top.
    # 2026-11-17 review r5 (flat rigid slab; closure / buttons tiny; piping not discernible):
    # - the edge is thinner than the centre (a filled duvet slumps at its edges) and its outline
    #   wanders inward by up to ~1.5 cm, so the silhouette is no longer a ruled rounded rectangle;
    # - pinched fabric folds (see _wrinkle) up to ~2.5 cm high on a 2.5 cm mesh, running out over
    #   the rolled edge;
    # - a 1.6 cm contrast welt cord sewn on the upper shoulder of the edge (visible from above and
    #   from the side, not hidden at the equator);
    # - an 18 cm envelope flap standing 0.8 cm proud across the foot end with 3.6 cm brass buttons.
    r=min(h*.36,3.6)                      # horizontal radius of the rolled edge
    a,b=w/2-r,d/2-r
    zc=h*.26                              # seam (equator) height of the rolled edge
    rz_dn=zc; rz_up=h*.20                 # bottom rests on z=0; edge top at .46h
    puff=h*.25; amp=h*.34                 # centre loft + fold amplitude
    rc=min(10.0,a*.2,b*.2)
    base=_outline(a,b,rc,step=2.5)
    n=len(base)
    ol=[]
    for i,(x,y,nx,ny) in enumerate(base):
        t=2*math.pi*i/n
        wob=-.75*(1+.6*math.sin(5*t+.8)+.4*math.sin(11*t+2.3))   # 0 .. -1.5 cm, inward only
        ol.append((x+nx*wob,y+ny*wob,nx,ny))

    def top_z(px,py):
        q=min(1.0,((abs(px)/a)**8+(abs(py)/b)**8)**.125)
        e=1-q**3
        return zc+rz_up+puff*e+amp*(.35+.65*e)*_wrinkle(px,py)

    def edge_pt(x,y,nx,ny,ph):
        px,py=x+nx*r*math.cos(ph),y+ny*r*math.cos(ph)
        z=zc+(rz_dn if ph<0 else rz_up)*math.sin(ph)
        if ph>0:
            z+=amp*.35*math.sin(ph)**2*_wrinkle(x,y)       # folds run out over the edge
        return (px,py,max(0.0,z))

    K=int(round(min(a,b)/2.5)); V=[]; rings=[]
    def ring(pts):
        rings.append(list(range(len(V),len(V)+len(pts)))); V.extend(pts)
    # bottom interior (flat, resting), outward
    for sc in (.34,.67):
        ring([(x*sc,y*sc,0.0) for x,y,_,_ in ol])
    # rolled perimeter edge, bottom -> top
    for j in range(0,13):
        ph=-math.pi/2+math.pi*j/12
        ring([edge_pt(x,y,nx,ny,ph) for x,y,nx,ny in ol])
    # top interior, inward, lofted and folded
    for k in range(K-1,0,-1):
        sc=k/K
        ring([(x*sc,y*sc,top_z(x*sc,y*sc)) for x,y,_,_ in ol])
    bot=len(V); V.append((0.0,0.0,0.0))
    top=len(V); V.append((0.0,0.0,top_z(0.0,0.0)))
    F=[]
    for A,B in zip(rings,rings[1:]):
        for i in range(n):
            k=(i+1)%n; F.append((A[i],A[k],B[k],B[i]))
    for i in range(n):
        k=(i+1)%n
        F.append((bot,rings[0][k],rings[0][i])); F.append((rings[-1][i],rings[-1][k],top))
    mesh_object(o,"filled_envelope",V,F,[fabric],smooth=True)
    # Contrast welt cord sewn on the upper shoulder of the rolled edge (40 % embedded).
    pipe=PIPING[fabric]
    ph_s=math.radians(38); cord=.8
    seam=[]
    for x,y,nx,ny in ol:
        px,py,pz=edge_pt(x,y,nx,ny,ph_s)
        seam.append((px+nx*cord*.2*math.cos(ph_s),py+ny*cord*.2*math.cos(ph_s),pz+cord*.2*math.sin(ph_s)))
    line(o,"perimeter_piping",seam+[seam[0]],cord*10,pipe)
    # Envelope flap across the foot end (-Y) on the top, following the cover, with brass buttons.
    pw=max(30.0,2*a-30)
    y0,y1=-b+5.0,-b+23.0
    BV,BF=[],[]
    _band(BV,BF,-pw/2,pw/2,y0,y1,max(8,int(pw/2.5)),7,lambda x,y:top_z(x,y)+.8,lambda x,y:top_z(x,y)-.4)
    mesh_object(o,"foot_flap",BV,BF,[fabric],smooth=True,bevel_mm=2.0)
    # stitched closure line: a raised self-fabric welt along the open (head-side) edge of the flap
    st=[(-pw/2+1.5+(pw-3.0)*i/int(pw/2.5),y1-1.6,top_z(-pw/2+1.5+(pw-3.0)*i/int(pw/2.5),y1-1.6)+.8) for i in range(int(pw/2.5)+1)]
    line(o,"flap_topstitch",st,3.0,pipe)
    nb=max(3,int(pw/22))
    for i in range(nb):
        x=-pw/2+pw*(i+.5)/nb; y=y1-6.0
        # 3.6 cm button, 1 cm tall, sunk 0.45 cm into the flap so it stays seated on a sloping fold
        cylinder(o,"closure_button_%02d"%i,1.8,1.0,(x,y,top_z(x,y)+.8+.05),"brass",32,2.5)
    set_dynamic(o,component_rules={"topology":"filled_sewn_envelope_rolled_edge_piping_top_foot_flap_buttons",
        "material_slots":{"shell":fabric,"piping":pipe,"closure":"brass"},
        "stretch_zone":["width","depth"],"not_physical_simulation":True})
    return o

def install(register):
    # 2026-11-17 review r3: 10 cm default loft (6 cm read as a board)
    w,d,h=200,220,10
    ps={"width":number("width",w,140,260,"Duvet cover outer width cm"),
        "depth":number("depth",d,180,260,"Duvet cover length cm"),
        "height":number("height",h,4,12,"Filled envelope thickness cm"),
        "fabric":choice("linen",["linen","cotton","velvet"],"Shell fabric PBR material")}
    # bbox = measured default build (r5): outline wanders inward, welt cord on the edge shoulder
    md={"bbox_cm":{"min":[-99.96,-110.1,0],"max":[100.16,110.11,9.37],"size":[200.12,220.21,9.37]},
        "mount":"surface","role":"bedding","clearance_cm":{"front":0,"side":0,"behind":0},
        "support_surfaces":[],"description":"Filled duvet cover: lofted envelope with soft drape folds, rolled edge, contrast piped seam and a buttoned envelope flap with brass buttons across the foot end."}
    register("bed_linen","duvet_cover",generate,ps,md,
        [{"relation":"surface","description":"Place on mattress, not a load-bearing support."}],
        catalog_label_params=["width","depth","height","fabric"])
