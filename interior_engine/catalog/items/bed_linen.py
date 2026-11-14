"""S1 slot 61: sewn duvet cover with open lower envelope, inset seam and button placket."""
import math
from interior_engine.catalog.modeling import root,cube,line,cylinder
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
    """Deterministic soft folds in [-1, 1]: two long diagonal drapes plus a finer ripple."""
    return (.55 * math.sin(x * .045 + y * .021 + .7) + .30 * math.sin(-x * .019 + y * .052 + 2.1)
            + .15 * math.sin(x * .13 - y * .09))


def generate(p):
    w,d,h=p["width"],p["depth"],p["height"]
    o=root("bed_linen_duvet_cover")
    fabric=p["fabric"]
    # 2026-11-14 form QA: the cover was a rigid 6 cm board with square edges. It is now one closed,
    # smooth-shaded filled envelope: a flat-bottomed body whose perimeter is a soft rolled edge
    # (half-tube of radius ~h/2), a lofted centre and deterministic long drape folds on the top.
    r=min(h*.5,4.0)                       # horizontal radius of the rolled edge
    a,b=w/2-r,d/2-r
    zc=h*.40                              # seam (equator) height of the rolled edge
    rz_dn=zc; rz_up=h*.25                 # bottom rests on z=0; edge top at .65h
    puff=h*.17; amp=h*.17                 # centre loft + fold amplitude, max stays <= h
    ol=_outline(a,b,min(10.0,a*.2,b*.2))
    K=16; V=[]; rings=[]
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
                z+=amp*.35*math.sin(ph)**2*_wrinkle(px,py)   # folds run out over the edge
            pts.append((px,py,max(0.0,z)))
        ring(pts)
    # top interior, inward, lofted and folded
    for k in range(K-1,0,-1):
        sc=k/K; pts=[]
        for x,y,_,_ in ol:
            px,py=x*sc,y*sc
            e=1-sc**3
            z=zc+rz_up+puff*e+amp*(.35+.65*e)*_wrinkle(px,py)
            pts.append((px,py,min(h,max(zc,z))))
        ring(pts)
    bot=len(V); V.append((0.0,0.0,0.0))
    top=len(V); V.append((0.0,0.0,min(h,zc+rz_up+puff+amp*_wrinkle(0,0))))
    n=len(ol); F=[]
    for A,B in zip(rings,rings[1:]):
        for i in range(n):
            k=(i+1)%n; F.append((A[i],A[k],B[k],B[i]))
    for i in range(n):
        k=(i+1)%n
        F.append((bot,rings[0][k],rings[0][i])); F.append((rings[-1][i],rings[-1][k],top))
    mesh_object(o,"filled_envelope",V,F,[fabric],smooth=True)
    # Self-coloured piping in the perimeter seam, half embedded in the rolled edge.
    seam=[(x+nx*(r+.05),y+ny*(r+.05),zc) for x,y,nx,ny in ol]
    line(o,"perimeter_piping",seam+[seam[0]],3.2,"lacquer_cream")
    # Foot end (-Y): separate button placket band proud of the flat end face, seven buttons.
    pw=max(20.0,(a-10)*1.6)
    # Band sits a little below the seam where the rolled edge is flattest; its back is sunk
    # into the end face so it never shows a gap where the edge rolls away.
    pz=zc-h*.07; ph_=min(h*.38,2.6)
    cube(o,"foot_placket",(pw,1.2,ph_),(0,-d/2+.3,pz),fabric,bevel_mm=2)
    for i in range(7):
        x=(i-3)*pw/7.6
        bt=cylinder(o,"closure_button_%02d"%i,min(1.0,ph_*.4),.4,(x,-d/2-.45,pz),"brass",24,.6)
        bt.rotation_euler[0]=math.pi/2
    set_dynamic(o,component_rules={"topology":"filled_sewn_envelope_rolled_edge_piping_foot_button_placket",
        "material_slots":{"shell":fabric,"piping":"lacquer_cream","closure":"brass"},
        "stretch_zone":["width","depth"],"not_physical_simulation":True})
    return o

def install(register):
    w,d,h=200,220,6
    ps={"width":number("width",w,140,260,"Duvet cover outer width cm"),
        "depth":number("depth",d,180,260,"Duvet cover length cm"),
        "height":number("height",h,4,12,"Filled envelope thickness cm"),
        "fabric":choice("linen",["linen","cotton","velvet"],"Shell fabric PBR material")}
    md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"surface","role":"bedding","clearance_cm":{"front":0,"side":0,"behind":0},
        "support_surfaces":[],"description":"Hollow sewn duvet cover with separate seams, open foot placket and seven buttons; simplified filled envelope."}
    register("bed_linen","duvet_cover",generate,ps,md,
        [{"relation":"surface","description":"Place on mattress, not a load-bearing support."}],
        catalog_label_params=["width","depth","height","fabric"])
