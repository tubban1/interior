"""S1 slot 62: outdoor bench cushion with segmented foam and tie straps.

2026-11-19 r18: ONE continuous box-cushion shell (rounded box mapped from a welded lattice, flat
bottom) with three crowned channels formed by real stitched seam grooves across the top and a
pinch down both gussets, so the pad reads as a single 130 cm bench cushion, not three pads joined
by tabs. Contrast piping cord runs round the top and bottom perimeter seams, double topstitching
sits in each channel seam, and the four ties are paired symmetrically at both rear corners:
sewn into the rear top seam, folding down the back gusset and lying on the bench in a V.
"""
import math
import bmesh
from interior_engine.catalog.modeling import root, line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import mesh_object

TIE_REACH = 14.0     # cm the ties lie behind the rear edge (bbox +Y = depth/2 + TIE_REACH)
TRIM = {"linen":"fabric_ink","cotton":"fabric_ink","velvet":"linen_oat"}


def _fix_normals(ob):
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    return ob


def _axis(half, r, step):
    """Lattice coordinates for one axis: uniform inside, angle-uniform in both rounding bands."""
    inner=half-r
    n=max(1,int(math.ceil(2*inner/step)))
    mid=[-inner+2*inner*i/n for i in range(n+1)]
    band=[r*math.tan(math.radians(45*k/6)) for k in range(1,7)]   # P offsets beyond inner
    return [-(inner+b) for b in reversed(band)]+mid+[inner+b for b in band]


def _ribbon(V,F,pts,width,thick):
    """Flat fabric tape along pts (cm, path mostly in a vertical plane), closed box section."""
    n=len(pts);base=len(V)
    for i,(x,y,z) in enumerate(pts):
        a=pts[max(i-1,0)];b=pts[min(i+1,n-1)]
        tx,ty,tz=b[0]-a[0],b[1]-a[1],b[2]-a[2]
        L=math.sqrt(tx*tx+ty*ty+tz*tz) or 1.0
        tx,ty,tz=tx/L,ty/L,tz/L
        nx,ny,nz=0.0,tz,-ty
        nl=math.sqrt(ny*ny+nz*nz) or 1.0;ny,nz=ny/nl,nz/nl
        for sx,sn in ((-1,-1),(1,-1),(1,1),(-1,1)):
            V.append((x+sx*width/2,y+sn*ny*thick/2,z+sn*nz*thick/2))
    for i in range(n-1):
        a,b=base+4*i,base+4*(i+1)
        for k in range(4):
            F.append((a+k,a+(k+1)%4,b+(k+1)%4,b+k))
    F.append((base+3,base+2,base+1,base));e=base+4*(n-1);F.append((e,e+1,e+2,e+3))


def generate(p):
    w,d,h=float(p["width"]),float(p["depth"]),float(p["height"])
    o=root("outdoor_cushion_bench")
    m=p["fabric"];trim=TRIM.get(m,"fabric_ink")
    A,B=w/2,d/2
    crown=min(1.7,.2*h)            # channel dome above the boxed height
    hb=h-crown;C=hb/2;zc=C          # boxed core: z 0..hb, flat bottom on the bench
    rx=ry=min(3.4,.09*d);rz=min(3.0,.78*C)
    seams=[-A+w/3,-A+2*w/3];sig=1.5;gd=min(1.7,.22*h)

    def groove(x):
        return sum(math.exp(-((x-s)/sig)**2) for s in seams)

    def deform(x,y,z):
        g=groove(x)
        s=max(0.0,(z-zc)/C);wt=s*s
        u=((x+A)%(w/3))/(w/3)
        dome=(max(0.0,math.sin(math.pi*u))**.55)*(1-min(1.0,abs(y)/B)**4)
        # fabric drawn in by the seam stitching: shallow puckers fanning off each groove (only
        # ever lowers the surface, so the crowned top stays at exactly h)
        pk=sum(math.exp(-((x-s)/4.2)**2) for s in seams)
        pucker=.2*pk*(.5+.5*math.sin(y*.85+x*.3))
        z+=wt*(crown*dome-gd*g-pucker*dome)
        side=min(1.0,abs(y)/B)**4
        y-=math.copysign(.55*g*side*(1-abs(z-zc)/(C+1e-6)*.3),y)
        return x,y,z

    def surf(P):
        inner=(A-rx,B-ry,C-rz);rr=(rx,ry,rz)
        cl=[max(-inner[i],min(inner[i],P[i])) for i in range(3)]
        dv=[(P[i]-cl[i])/rr[i] for i in range(3)]
        L=math.sqrt(sum(q*q for q in dv)) or 1.0
        return deform(cl[0]+rx*dv[0]/L,cl[1]+ry*dv[1]/L,zc+cl[2]+rz*dv[2]/L)

    # ---- single continuous shell from a welded cube-surface lattice
    xs=_axis(A,rx,1.0);ys=_axis(B,ry,1.0);zs=_axis(C,rz,.8)
    NX,NY,NZ=len(xs),len(ys),len(zs)
    V,F,idx=[],[],{}
    def vid(i,j,k):
        key=(i,j,k)
        if key not in idx:
            idx[key]=len(V);V.append(surf((xs[i],ys[j],zs[k])))
        return idx[key]
    for k in (0,NZ-1):
        for i in range(NX-1):
            for j in range(NY-1):
                F.append((vid(i,j,k),vid(i+1,j,k),vid(i+1,j+1,k),vid(i,j+1,k)))
    for j in (0,NY-1):
        for i in range(NX-1):
            for k in range(NZ-1):
                F.append((vid(i,j,k),vid(i+1,j,k),vid(i+1,j,k+1),vid(i,j,k+1)))
    for i in (0,NX-1):
        for j in range(NY-1):
            for k in range(NZ-1):
                F.append((vid(i,j,k),vid(i,j+1,k),vid(i,j+1,k+1),vid(i,j,k+1)))
    _fix_normals(mesh_object(o,"pad_shell",V,F,[m],smooth=True))

    # ---- contrast piping cord in the top and bottom perimeter seams (half embedded)
    pr=.5
    def contour(step=.8):
        pts=[];ix,iy=A-rx,B-ry
        corners=[(ix,iy,0),(-ix,iy,90),(-ix,-iy,180),(ix,-iy,270)]
        sides=[((ix,-iy),(ix,iy)),((ix,iy),(-ix,iy)),((-ix,iy),(-ix,-iy)),((-ix,-iy),(ix,-iy))]
        for (a,b),(cx,cy,a0) in zip(sides,corners):
            L=math.hypot(b[0]-a[0],b[1]-a[1]);n=max(1,int(L/step))
            nrm=((b[1]-a[1])/L,-(b[0]-a[0])/L)
            for t in range(n):
                f=t/n;pts.append((a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f,nrm))
            for t in range(10):
                th=math.radians(a0+9*t);pts.append((cx,cy,(math.cos(th),math.sin(th))))
        return pts
    ring=contour()
    for tag,phi in (("top",40.0),("bottom",-40.0)):
        c,s=math.cos(math.radians(phi)),math.sin(math.radians(phi))
        P=[]
        for cx,cy,(nx,ny) in ring:
            q=(cx+rx*c*nx,cy+ry*c*ny,zc+math.copysign(C-rz,s)+rz*s)
            x,y,z=deform(*q)
            P.append((x+.45*pr*c*nx,y+.45*pr*c*ny,z+.45*pr*s))
        line(o,"piping_%s"%tag,P+[P[0]],pr*10,trim)

    # ---- double topstitching either side of each channel seam, over the top panel
    for si,sx in enumerate(seams):
        for off in (-1.05,1.05):
            P=[]
            n=40
            for t in range(n+1):
                y=-(B-ry*.75)+2*(B-ry*.75)*t/n
                x,yy,z=surf((sx+off,y,C))
                P.append((x,yy,z+.06))
            line(o,"topstitch_%d_%s"%(si,"a" if off<0 else "b"),P,2.2,trim)

    # ---- four ties: a symmetric pair at each rear corner, sewn into the rear top seam
    c40,s40=math.cos(math.radians(40)),math.sin(math.radians(40))
    zp=deform(0,B,zc+(C-rz)+rz*s40)[2]
    V,F=[],[]
    for side in (-1,1):
        xc=side*(A-8.0)
        for k,curl in ((-1,-1.0),(1,1.0)):          # inner tie splays inward, outer outward
            x0=xc+k*side*1.45
            dx=side*curl*3.2
            pts=[(x0,B-2.0,zp),(x0,B+.6,zp+.15),(x0,B+1.5,zp-.6),(x0,B+1.9,zc),
                 (x0,B+2.2,1.6),(x0,B+2.9,.55),(x0,B+3.8,.2)]
            for j in range(1,9):
                t=j/8
                pts.append((x0+dx*t*t,B+3.8+(TIE_REACH-3.8)*t,.2))
            _ribbon(V,F,pts,2.4,.34)
    _fix_normals(mesh_object(o,"tie_ribbons",V,F,[m],smooth=False))
    set_dynamic(o,component_rules={"topology":"one boxed shell with two stitched channel seams (three crowned channels), contrast top/bottom piping, double topstitching, four paired rear-corner ties",
        "material_slots":{"shell":m,"piping":trim,"topstitch":trim,"ties":m},"stretch_zone":["width","depth"]})
    return o


def install(register):
    w,d,h=130,45,8
    ps={"width":number("width",w,90,180,"Bench pad width cm"),
        "depth":number("depth",d,35,65,"Bench pad depth cm"),
        "height":number("height",h,5,13,"Foam and shell thickness cm"),
        "fabric":choice("linen",["linen","cotton","velvet"],"Outdoor-look upholstery finish")}
    ymax=d/2+TIE_REACH
    md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,ymax,h],"size":[w,ymax+d/2,h]},
        "mount":"surface","role":"seating_accessory","clearance_cm":{"front":0,"side":0,"behind":0},
        "support_surfaces":[],"description":"Three-channel bench pad with four independent securing ties and contrast edge piping; no weather certification."}
    register("outdoor_cushion","bench",generate,ps,md,
        [{"relation":"surface","description":"Rest on bench seat and tie to its frame."}],
        catalog_label_params=["width","depth","height","fabric"])
