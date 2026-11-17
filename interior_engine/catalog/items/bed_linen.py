"""S1 slot 61: filled duvet cover: lofted, softly folded envelope with a rolled edge, contrast piped
seam and a buttoned envelope flap (brass buttons) across the foot end of the top."""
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
    """Deterministic soft folds in [-1, 1]: two long diagonal drapes, a cross drape, a slump
    toward one side and finer secondary wrinkles (2026-11-17 r3: was too regular and too
    shallow to read)."""
    v = (.38 * math.sin(x * .045 + y * .021 + .7) + .22 * math.sin(-x * .019 + y * .052 + 2.1)
         + .14 * math.sin(x * .031 - y * .067 + 4.0) + .12 * math.sin(x * .13 - y * .09)
         + .09 * math.sin(x * .21 + y * .17 + 1.3) * math.sin(y * .043 + .4)
         + .05 * math.sin(x * .29 - y * .23 + 2.6))
    return max(-1.0, min(1.0, v))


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
    # 2026-11-14 form QA: one closed, smooth-shaded filled envelope: a flat-bottomed body whose
    # perimeter is a soft rolled edge, a lofted centre and long drape folds on the top.
    # 2026-11-17 review r3 (still read as a flat 6 cm board; no visible seam / closure / brass):
    # 10 cm default loft, fold amplitude ~2.4 cm with cross drapes and secondary wrinkles (no
    # clamped plateaus), a contrast piped seam, and an envelope flap with brass buttons on the TOP
    # near the foot end, following the cover surface.
    r=min(h*.5,4.0)                       # horizontal radius of the rolled edge
    a,b=w/2-r,d/2-r
    zc=h*.40                              # seam (equator) height of the rolled edge
    rz_dn=zc; rz_up=h*.25                 # bottom rests on z=0; edge top at .65h
    puff=h*.20; amp=h*.24                 # centre loft + fold amplitude
    rc=min(10.0,a*.2,b*.2)
    ol=_outline(a,b,rc,step=3.0)

    def top_z(px,py):
        q=min(1.0,((abs(px)/a)**8+(abs(py)/b)**8)**.125)
        e=1-q**3
        return zc+rz_up+puff*e+amp*(.35+.65*e)*_wrinkle(px,py)

    K=28; V=[]; rings=[]
    def ring(pts):
        rings.append(list(range(len(V),len(V)+len(pts)))); V.extend(pts)
    # bottom interior (flat, resting), outward
    for k in range(1,K):
        sc=k/K; ring([(x*sc,y*sc,0.0) for x,y,_,_ in ol])
    # rolled perimeter edge, bottom -> top
    for j in range(0,13):
        ph=-math.pi/2+math.pi*j/12
        rzz=rz_dn if ph<0 else rz_up
        pts=[]
        for x,y,nx,ny in ol:
            px,py=x+nx*r*math.cos(ph),y+ny*r*math.cos(ph)
            z=zc+rzz*math.sin(ph)
            if ph>0:
                z+=amp*.35*math.sin(ph)**2*_wrinkle(x,y)   # folds run out over the edge
            pts.append((px,py,max(0.0,z)))
        ring(pts)
    # top interior, inward, lofted and folded
    for k in range(K-1,0,-1):
        sc=k/K
        ring([(x*sc,y*sc,top_z(x*sc,y*sc)) for x,y,_,_ in ol])
    bot=len(V); V.append((0.0,0.0,0.0))
    top=len(V); V.append((0.0,0.0,top_z(0.0,0.0)))
    n=len(ol); F=[]
    for A,B in zip(rings,rings[1:]):
        for i in range(n):
            k=(i+1)%n; F.append((A[i],A[k],B[k],B[i]))
    for i in range(n):
        k=(i+1)%n
        F.append((bot,rings[0][k],rings[0][i])); F.append((rings[-1][i],rings[-1][k],top))
    mesh_object(o,"filled_envelope",V,F,[fabric],smooth=True)
    # Contrast piping in the perimeter seam, half embedded in the rolled edge.
    pipe=PIPING[fabric]
    seam=[(x+nx*(r+.1),y+ny*(r+.1),zc) for x,y,nx,ny in ol]
    line(o,"perimeter_piping",seam+[seam[0]],5.0,pipe)
    # Envelope flap across the foot end (-Y) on the top, following the cover, with brass buttons.
    pw=max(30.0,2*a-36)
    y0,y1=-b+4.0,-b+13.0
    BV,BF=[],[]
    _band(BV,BF,-pw/2,pw/2,y0,y1,max(8,int(pw/3)),4,lambda x,y:top_z(x,y)+.45,lambda x,y:top_z(x,y)-.35)
    mesh_object(o,"foot_flap",BV,BF,[fabric],smooth=True,bevel_mm=1.5)
    nb=max(3,int(pw/24))
    for i in range(nb):
        x=-pw/2+pw*(i+.5)/nb; y=(y0+y1)/2
        cylinder(o,"closure_button_%02d"%i,1.2,.5,(x,y,top_z(x,y)+.45+.12),"brass",24,.8)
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
    # bbox = measured default build: piping (5 mm cord, 1 mm off the rolled edge) adds 0.6 cm a side
    md={"bbox_cm":{"min":[-100.6,-110.6,0],"max":[100.6,110.6,9.95],"size":[201.2,221.2,9.95]},
        "mount":"surface","role":"bedding","clearance_cm":{"front":0,"side":0,"behind":0},
        "support_surfaces":[],"description":"Filled duvet cover: lofted envelope with soft drape folds, rolled edge, contrast piped seam and a buttoned envelope flap with brass buttons across the foot end."}
    register("bed_linen","duvet_cover",generate,ps,md,
        [{"relation":"surface","description":"Place on mattress, not a load-bearing support."}],
        catalog_label_params=["width","depth","height","fabric"])
