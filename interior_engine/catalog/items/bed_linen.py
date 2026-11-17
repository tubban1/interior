"""S1 slot 61: filled duvet cover: pillowy, billowed envelope with a thin sewn edge, contrast welt
cord on the edge shoulder and a straight buttoned envelope flap (brass buttons) across the foot end."""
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


def _smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _relief(x, y):
    """Deterministic duvet relief (cm inputs) -> (billow, crease).
    2026-11-17 review r7 (still a flat slab / mattress pad: one plateau with faint 1 cm wrinkles):
    - billow in about [-1, 1]: broad pillowy lumps 35-60 cm across (the filling settles unevenly);
    - crease in about [-.25, .9]: two families of soft pinched folds (34 / 23 cm apart, each ~9 cm
      wide, living in patches) on a warped domain, so no fold is straight.
    Nothing is narrower than ~9 cm: finer relief aliases on the 2.5 cm mesh into a wood-grain."""
    u = x + 10.0 * math.sin(y * .031 + 1.1) + 4.0 * math.sin(y * .083 + x * .02 + .5)
    v = y + 9.0 * math.sin(x * .027 + 2.0) + 4.0 * math.sin(x * .071 - y * .015 + 1.7)

    def ridge(t, wd):
        s = math.sin(t) / wd
        return math.exp(-s * s)

    def patch(t):
        return .5 + .5 * math.sin(t)

    billow = (.5 * math.sin(u * .101 + 1.3) * math.sin(v * .131 + .4) + .32 * math.sin((u * .6 + v * .8) * .17 + 2.1)
              + .18 * math.sin((u * .9 - v * .45) * .23 + .7))
    f1 = ridge((u * .74 + v * .67) * math.pi / 34.0, .6) * (.25 + .75 * patch(x * .017 - y * .012 + .6))
    f2 = ridge((-u * .42 + v * .91) * math.pi / 23.0 + 1.0, .7) * (.15 + .85 * patch(x * .013 + y * .019 + 2.9))
    crease = .55 * f1 + .45 * f2 - .25
    return billow, crease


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


def _tube_loop(V, F, pts, rad, sides=8):
    """Closed round cord along a CCW (seen from +Z) loop of points lying roughly in a Z plane."""
    n = len(pts); base = len(V)
    for i in range(n):
        p, a, b = pts[i], pts[i - 1], pts[(i + 1) % n]
        tx, ty = b[0] - a[0], b[1] - a[1]
        tl = math.hypot(tx, ty) or 1.0
        sx, sy = ty / tl, -tx / tl                      # outward side of a CCW loop
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            c, s = rad * math.cos(ang), rad * math.sin(ang)
            V.append((p[0] + sx * c, p[1] + sy * c, p[2] + s))
    for i in range(n):
        A = base + i * sides; B = base + ((i + 1) % n) * sides
        for k in range(sides):
            k2 = (k + 1) % sides
            F.append((A + k, B + k, B + k2, A + k2))


def generate(p):
    w,d,h=p["width"],p["depth"],p["height"]
    o=root("bed_linen_duvet_cover")
    fabric=p["fabric"]
    # One closed, smooth-shaded filled envelope: flat resting underside, thin sewn edge, pillowy body.
    # 2026-11-17 review r7 (flat slab / mattress pad; wavy placket; buttons at uneven heights):
    # - pillow section instead of a plateau: the sewn edge is only ~.26h thick and the top climbs
    #   over ~30 cm to ~.75h, with a crown, broad billows (+-.16h) and soft pinched creases on
    #   top, so the side silhouette is a lumpy lens, not a ruled board;
    # - the foot-end band that carries the envelope flap is kept free of billows / creases and is
    #   straight across the bed, so the flap edge and its stitch line are straight and every button
    #   sits at the same height, seated square on the flap (tilted to the slope of the shoulder);
    # - thin 1 cm welt cord (a mesh, no curve) on the edge shoulder.
    r=min(h*.22,2.4)                      # horizontal radius of the sewn edge
    a,b=w/2-r,d/2-r
    zc=h*.14                              # seam (equator) height of the edge
    rz_dn=zc; rz_up=h*.12                 # bottom rests on z=0; edge top at .26h
    loft=h*.48                            # body rise above the edge
    rise=min(30.0,.32*min(a,b))           # the top reaches body height this far in from the edge
    rc=min(10.0,a*.2,b*.2)
    base=_outline(a,b,rc,step=2.5)
    n=len(base)
    ol=[]
    for i,(x,y,nx,ny) in enumerate(base):
        t=2*math.pi*i/n
        wob=-.75*(1+.6*math.sin(5*t+.8)+.4*math.sin(11*t+2.3))   # 0 .. -1.5 cm, inward only
        ol.append((x+nx*wob,y+ny*wob,nx,ny))

    def shoulder(t):
        return math.sin(math.pi/2*max(0.0,min(1.0,t/rise)))**1.25

    def top_z(px,py):
        S=shoulder(a-abs(px))*shoulder(b-abs(py))
        m=_smooth((py+b-27.0)/22.0)                         # 0 on the foot band (flap zone)
        z=zc+rz_up+loft*S
        if m>0:
            bl,cr=_relief(px,py)
            crown=math.cos(math.pi/2*min(1.0,abs(px)/a))*math.cos(math.pi/2*min(1.0,abs(py)/b))
            z+=m*((.3+.7*S)*h*(.16*bl+.1*cr)+.12*h*crown*S)
        return z

    def edge_pt(x,y,nx,ny,ph):
        px,py=x+nx*r*math.cos(ph),y+ny*r*math.cos(ph)
        if ph<0:
            z=zc+rz_dn*math.sin(ph)
        else:
            z=zc+(top_z(x,y)-zc)*math.sin(ph)               # the relief runs out over the edge
        return (px,py,max(0.0,z))

    K=int(round(min(a,b)/2.5)); V=[]; rings=[]
    def ring(pts):
        rings.append(list(range(len(V),len(V)+len(pts)))); V.extend(pts)
    # bottom interior (flat, resting), outward
    for sc in (.34,.67):
        ring([(x*sc,y*sc,0.0) for x,y,_,_ in ol])
    # sewn perimeter edge, bottom -> top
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
    # Contrast welt cord sewn on the upper shoulder of the edge (40 % embedded).
    pipe=PIPING[fabric]
    ph_s=math.radians(30); cord=.5
    seam=[]
    for x,y,nx,ny in ol:
        px,py,pz=edge_pt(x,y,nx,ny,ph_s)
        seam.append((px+nx*cord*.2*math.cos(ph_s),py+ny*cord*.2*math.cos(ph_s),pz+cord*.2*math.sin(ph_s)))
    PV,PF=[],[]
    _tube_loop(PV,PF,seam,cord)
    mesh_object(o,"perimeter_piping",PV,PF,[pipe],smooth=True)
    # Envelope flap across the foot end (-Y) on the straight foot band, with brass buttons.
    pw=max(30.0,2*(a-rise)-4.0)
    y0,y1=-b+6.0,-b+22.0
    BV,BF=[],[]
    _band(BV,BF,-pw/2,pw/2,y0,y1,max(8,int(pw/2.5)),7,lambda x,y:top_z(x,y)+.7,lambda x,y:top_z(x,y)-.3)
    mesh_object(o,"foot_flap",BV,BF,[fabric],smooth=True,bevel_mm=2.0)
    # stitched closure line: a straight raised welt along the open (head-side) edge of the flap
    ys=y1-1.6; zs=top_z(0.0,ys)+.7
    line(o,"flap_topstitch",[(-pw/2+1.5,ys,zs),(0.0,ys,zs),(pw/2-1.5,ys,zs)],3.0,pipe)
    nb=max(3,int(pw/22))
    yb=y1-7.0
    tilt=math.atan(top_z(0.0,yb+.5)-top_z(0.0,yb-.5))
    for i in range(nb):
        x=-pw/2+pw*(i+.5)/nb
        # 3.6 cm button, 1 cm tall, square on the flap and sunk 0.35 cm into it
        bt=cylinder(o,"closure_button_%02d"%i,1.8,1.0,(x,yb,top_z(0.0,yb)+.7+.15),"brass",32,2.5)
        bt.rotation_euler=(tilt,0.0,0.0)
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
    # bbox = computed default build (r7): outline wanders inward, welt cord on the edge shoulder
    md={"bbox_cm":{"min":[-100.09,-110.23,0],"max":[100.29,110.24,10.0],"size":[200.38,220.47,10.0]},
        "mount":"surface","role":"bedding","clearance_cm":{"front":0,"side":0,"behind":0},
        "support_surfaces":[],"description":"Filled duvet cover: pillowy billowed envelope with soft folds, thin sewn edge, contrast piped seam and a straight buttoned envelope flap with brass buttons across the foot end."}
    register("bed_linen","duvet_cover",generate,ps,md,
        [{"relation":"surface","description":"Place on mattress, not a load-bearing support."}],
        catalog_label_params=["width","depth","height","fabric"])
