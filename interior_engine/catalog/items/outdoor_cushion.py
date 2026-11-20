"""S1 slot 62: outdoor bench cushion with segmented foam and tie straps.

2026-11-19 r19: ONE boxed cushion shell (rounded box mapped from a welded lattice, flat bottom,
straight vertical gussets) whose top panel has a single gentle crown; the two channel seams are
shallow sewn dips with tone-on-tone double topstitching, fading out before the piped edge, so the
gussets and piping run straight (no pinched notches). Contrast piping cord sits right on the top
and bottom box edges. The four ties come out of the rear top seam, hang down the back gusset and
fall onto the surface in soft curving tails with a loose fold. The shell and ties use a
Form-local outdoor-canvas variant of the fabric with a coarser, visible weave.

2026-11-19 r20: softer foam (2 cm crown, gussets bulging ~0.6 cm at mid-height, rounder edges),
channel seams sunk ~1.6 cm below the crown, a finer ~7 mm canvas pitch so the gussets no longer
read as ticking, and ties whose tails turn to lie along the back edge (bbox depth 56.6 -> 51.0;
the 45 cm pad depth is the registered default and is unchanged).

2026-11-19 r21: each tie pair is sewn into the rear top piping seam and tied into a small flat bow
resting against the back gusset (no tabs on the seat, nothing on the ground behind the pad).

2026-11-20 r22: crisp boxed top seam: small (1.6 x 1.0 cm) box-edge rounding, a 1.2 cm crown that
rises straight from the piped edge and only ~0.1 cm gusset bulge, so the top piping cord sits on
the actual top seam at the outer edge (its outer face is flush with the pad footprint) with no
ledge outside it. The bows stand proud of the gusset in the piping colour, with raised loops, a
chunky knot and two ~3.5 cm tails draping down the back gusset (within ~1.5 cm of the cloth).
Stronger outdoor-canvas weave (coarser ~9 mm pitch, higher thread contrast and deeper bump).
"""
import math
import bmesh
from interior_engine.catalog.modeling import root, line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import mesh_object

TRIM = {"linen":"fabric_ink","cotton":"fabric_ink","velvet":"linen_oat"}
TIE_W, TIE_T = 2.4, .3


def _fix_normals(ob):
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    return ob


def _canvas(fabric):
    """Form-local outdoor-canvas copy of the shell fabric: same warp/weft graph with a ~2 cm
    thread pitch, more thread wander and a deeper bump so the weave reads at catalogue distance
    (the stock ~5 mm pitch renders as flat matte beige). Fabrics without a weave are returned
    unchanged."""
    import bpy
    from interior_engine.materials.pbr import create
    name="Interior/"+fabric+"_outdoor_canvas"
    m=bpy.data.materials.get(name)
    if m is not None:return m
    base=create(fabric)
    if not base.use_nodes or not any(n.type=="TEX_WAVE" for n in base.node_tree.nodes):
        return base
    m=base.copy();m.name=name
    nodes=list(m.node_tree.nodes)
    waves=[n for n in nodes if n.type=="TEX_WAVE"]
    # r20: ~7 mm pitch (the 2 cm pitch read as a waffle/ticking checker on the vertical gussets,
    # where the X and Z thread bands cross); finer wander so top and gussets read as one cloth.
    # r22: ~9 mm pitch with high thread contrast: the 7 mm low-contrast weave read flat at
    # catalogue distance.
    k=95.0/min(n.inputs["Scale"].default_value for n in waves)
    for n in waves:
        n.inputs["Scale"].default_value*=k
        n.inputs["Distortion"].default_value=.3
    for n in nodes:
        if n.type=="VECT_MATH" and n.operation=="MULTIPLY":
            v=tuple(n.inputs[1].default_value)
            n.inputs[1].default_value=(v[0]*2,v[1]*2,v[2]*2)
        if n.type=="BUMP":
            n.inputs["Strength"].default_value=.85;n.inputs["Distance"].default_value=.0009
        if n.type=="VALTORGB" and len(n.color_ramp.elements)==2 and n.inputs["Fac"].links                 and n.inputs["Fac"].links[0].from_node.type in ("MIX_RGB","MIX"):
            e0,e1=n.color_ramp.elements
            c0=tuple(e0.color);e0.color=(c0[0]*.72,c0[1]*.70,c0[2]*.66,1.0)
            e0.position=.18;e1.position=.52
    # Heathered yarn: a soft multi-centimetre tone mottle multiplied into the weave colour, so
    # even flat-lit top panels read as woven outdoor canvas rather than matte plastic.
    nt=m.node_tree;lk=nt.links
    bsdf=next((n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"),None)
    geo=next((n for n in nt.nodes if n.type=="NEW_GEOMETRY"),None)
    if bsdf is not None and geo is not None and bsdf.inputs["Base Color"].links:
        src=bsdf.inputs["Base Color"].links[0].from_socket
        st=nt.nodes.new("ShaderNodeVectorMath");st.operation="MULTIPLY"
        st.inputs[1].default_value=(1.0,2.2,1.0)          # r22: short slubs (long ones read as wood grain)
        lk.new(geo.outputs["Position"],st.inputs[0])
        nz=nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value=60.0;nz.inputs["Detail"].default_value=6.0
        nz.inputs["Roughness"].default_value=.62
        lk.new(st.outputs["Vector"],nz.inputs["Vector"])
        tone=nt.nodes.new("ShaderNodeValToRGB")
        tone.color_ramp.elements[0].position=.32;tone.color_ramp.elements[0].color=(.80,.79,.76,1)
        tone.color_ramp.elements[1].position=.66;tone.color_ramp.elements[1].color=(1,1,1,1)
        lk.new(nz.outputs["Fac"],tone.inputs["Fac"])
        mx=nt.nodes.new("ShaderNodeMix");mx.data_type="RGBA";mx.blend_type="MULTIPLY"
        mx.inputs["Factor"].default_value=1.0
        lk.new(src,mx.inputs[6]);lk.new(tone.outputs["Color"],mx.inputs[7])
        lk.new(mx.outputs[2],bsdf.inputs["Base Color"])
    return m


def _axis(half, r, step):
    """Lattice coordinates for one axis: uniform inside, angle-uniform in both rounding bands."""
    inner=half-r
    n=max(1,int(math.ceil(2*inner/step)))
    if n%2:n+=1                                   # keep a vertex on the centre line (crown apex)
    mid=[-inner+2*inner*i/n for i in range(n+1)]
    band=[r*math.tan(math.radians(45*k/6)) for k in range(1,7)]   # P offsets beyond inner
    return [-(inner+b) for b in reversed(band)]+mid+[inner+b for b in band]


def _shape(w,d,h):
    """Pure-python cushion geometry shared by generate() and the bbox metadata."""
    A,B=w/2,d/2
    # r20: soft foam: a real top crown, gussets that bulge out at mid-height (the core is inset
    # by the bulge so the overall footprint stays w x d), rounder box edges, and channel seams
    # pulled well below the crown so the three quilted sections read.
    # r22: crisp boxed edge so the top piping sits on the real top seam at the outer edge: small
    # edge rounding, the core inset just enough that the piping cord's outer face lands on the
    # pad footprint, and only a slight gusset bulge that stays inside the piping.
    bl=min(.12,.015*h)               # gusset bulge at mid-height
    ins=.19                          # core inset: piping outer face flush with w x d
    A0,B0=A-ins,B-ins
    crown=min(1.2,.15*h)             # top-panel crown above the boxed height
    hb=h-crown;C=hb/2;zc=C           # boxed core: z 0..hb, flat bottom on the bench
    rx=ry=min(1.6,.05*d);rz=min(1.0,.4*C)
    seams=[-A+w/3,-A+2*w/3];sig=1.6;gd=min(1.8,.22*h)

    def deform(x,y,z):
        zr=max(-1.0,min(1.0,(z-zc)/C))
        cx=max(-(A0-rx),min(A0-rx,x));cy=max(-(B0-ry),min(B0-ry,y))
        dx,dy=x-cx,y-cy;L=math.hypot(dx,dy)
        x0,y0=x,y
        if L>1e-9:
            f=bl*(1-zr*zr)*min(1.0,L/rx)
            x+=dx/L*f;y+=dy/L*f
        s=max(0.0,zr);wt=s**3                       # top panel crowns, gussets stay soft
        # crown rises from zero at the piped seam to nearly full within ~4 cm of the edge
        de=max(0.0,min(A0-abs(x0),B0-abs(y0)))
        ex=1.0;ey=1-math.exp(-de/1.7)
        u=((x0+A)%(w/3))/(w/3)
        dc=max(0.0,math.sin(math.pi*u))**.5
        g=sum(math.exp(-((x0-sx)/sig)**2) for sx in seams)
        ez=1-min(1.0,abs(y0)/(B0-ry))**6            # seams fade out before the piped edge band
        z+=wt*(ey*crown*ex*(.6+.4*dc)-ez*gd*g)
        return x,y,z

    def surf(P):
        inner=(A0-rx,B0-ry,C-rz);rr=(rx,ry,rz)
        cl=[max(-inner[i],min(inner[i],P[i])) for i in range(3)]
        dv=[(P[i]-cl[i])/rr[i] for i in range(3)]
        L=math.sqrt(sum(q*q for q in dv)) or 1.0
        return deform(cl[0]+rx*dv[0]/L,cl[1]+ry*dv[1]/L,zc+cl[2]+rz*dv[2]/L)

    return dict(A=A,B=B,A0=A0,B0=B0,bl=bl,C=C,zc=zc,hb=hb,crown=crown,rx=rx,ry=ry,rz=rz,seams=seams,
                deform=deform,surf=surf)


def _ribbon(V,F,pts,width,thick):
    """Fabric tape of real thickness along pts (cm); the width axis is parallel-transported
    from +X so the tape can hang, bend onto the floor and curve sideways without twisting."""
    n=len(pts);base=len(V)
    s=(1.0,0.0,0.0)
    for i,(x,y,z) in enumerate(pts):
        a=pts[max(i-1,0)];b=pts[min(i+1,n-1)]
        t=(b[0]-a[0],b[1]-a[1],b[2]-a[2]);L=math.sqrt(sum(q*q for q in t)) or 1.0
        t=tuple(q/L for q in t)
        dp=sum(s[j]*t[j] for j in range(3))
        s=tuple(s[j]-dp*t[j] for j in range(3));L=math.sqrt(sum(q*q for q in s)) or 1.0
        s=tuple(q/L for q in s)
        nv=(t[1]*s[2]-t[2]*s[1],t[2]*s[0]-t[0]*s[2],t[0]*s[1]-t[1]*s[0])
        for sw,sn in ((-1,-1),(1,-1),(1,1),(-1,1)):
            V.append(tuple((x,y,z)[j]+sw*s[j]*width/2+sn*nv[j]*thick/2 for j in range(3)))
    for i in range(n-1):
        a,b=base+4*i,base+4*(i+1)
        for k in range(4):
            F.append((a+k,a+(k+1)%4,b+(k+1)%4,b+k))
    F.append((base+3,base+2,base+1,base));e=base+4*(n-1);F.append((e,e+1,e+2,e+3))


def _ribbon_on(V,F,pts,nrm,width,thick):
    """Fabric tape of real thickness along pts whose width lies in the cloth surface (width axis
    = tangent x surface normal) and whose thickness is along the surface normal, so a tie can lie
    flat against the curved back gusset and turn sideways (bow loops) without twisting."""
    n=len(pts);base=len(V)
    for i,(P,N) in enumerate(zip(pts,nrm)):
        a=pts[max(i-1,0)];b=pts[min(i+1,n-1)]
        t=[b[j]-a[j] for j in range(3)];L=math.sqrt(sum(q*q for q in t)) or 1.0
        t=[q/L for q in t]
        s=[t[1]*N[2]-t[2]*N[1],t[2]*N[0]-t[0]*N[2],t[0]*N[1]-t[1]*N[0]]
        L=math.sqrt(sum(q*q for q in s)) or 1.0;s=[q/L for q in s]
        nv=[s[1]*t[2]-s[2]*t[1],s[2]*t[0]-s[0]*t[2],s[0]*t[1]-s[1]*t[0]]
        for sw,sn in ((-1,-1),(1,-1),(1,1),(-1,1)):
            V.append(tuple(P[j]+sw*s[j]*width/2+sn*nv[j]*thick/2 for j in range(3)))
    for i in range(n-1):
        a,b=base+4*i,base+4*(i+1)
        for k in range(4):
            F.append((a+k,a+(k+1)%4,b+(k+1)%4,b+k))
    F.append((base+3,base+2,base+1,base));e=base+4*(n-1);F.append((e,e+1,e+2,e+3))


def _ties(S):
    """Four ties, a pair at each rear corner, sewn into the rear top piping seam and tied together
    into a neat flat bow lying against the back gusset, so nothing lies on the seat, on the
    bench or sticks out behind the pad."""
    # r21: the ties no longer start as tabs on the seating surface or trail on the ground behind
    # the pad (reviewer: 6 cm of flat tails behind the 45 cm pad, clipping any backrest). Each
    # pair now leaves the rear seam from under the top piping cord, drops a few millimetres and is
    # knotted into a small bow (wrapped knot band, two flat loops, two short splayed tails) that
    # hugs the back gusset between the top and bottom piping; the whole bow stays within ~1 cm
    # of the gusset.
    B0,C,zc,rz,ry=S["B0"],S["C"],S["zc"],S["rz"],S["ry"]
    A=S["A"];surf=S["surf"]
    V,F=[],[]
    T=TIE_T;bw=1.6
    L0=T/2+.04;L1=L0+T+.03;L2=L1+T+.05

    def back(x,z):
        lo,hi=-(C-rz)-60.0,(C-rz)+60.0
        for _ in range(48):
            m=(lo+hi)/2
            if surf((x,B0+20.0,m))[2]<z:lo=m
            else:hi=m
        return surf((x,B0+20.0,(lo+hi)/2))

    def at(x,z,o):
        p=back(x,z);px=back(x+.2,z);pz=back(x,z+.2)
        u=[pz[j]-p[j] for j in range(3)];v=[px[j]-p[j] for j in range(3)]
        n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
        L=math.sqrt(sum(q*q for q in n)) or 1.0;n=[q/L for q in n]
        if n[1]<0:n=[-q for q in n]
        return tuple(p[j]+n[j]*o for j in range(3)),tuple(n)

    def tape(path,width):
        pts,nrm=[],[]
        for x,z,o in path:
            P,N=at(x,z,o);pts.append(P);nrm.append(N)
        _ribbon_on(V,F,pts,nrm,width,T)

    zt=S["zc"]+(C-rz)+rz*.5               # under the top piping cord (sewn into the seam)
    f=max(.4,min(1.0,(zt-1.0)/4.36))      # bow shrinks on thin pads to stay above the bottom cord
    zk=zt-2.0*f                           # knot centre
    for side in (-1,1):
        xc=side*(A-14.0)
        # two ties sewn into the seam, converging into the knot
        for k in (-1,1):
            n=8;path=[]
            for j in range(n+1):
                t=j/n;e=t*t*(3-2*t)
                path.append((xc+k*(.95-.5*e),zt-(zt-(zk+.4*f))*t,-.05+(L0+.05)*min(1.0,t*2.5)))
            tape(path,bw)
        # two flat loops, one each side of the knot, tucked under the knot band: a straight run
        # out, a round tip (radius above half the tape width, so the tape never folds over itself)
        # and a straight run back one layer higher
        for k in (-1,1):
            rr=max(.7,.95*f);lw=min(1.1,1.15*rr);Lp=3.4
            cx,cz=xc+k*(Lp-rr),zk-.12*f
            raw=[]
            for j in range(25):                    # eases into the tip tangentially (no kink)
                t=j/24;raw.append((xc+k*.25+(cx-xc-k*.25)*t,zk+(cz+rr-zk)*math.sin(math.pi*t/2),0.0))
            for j in range(1,24):
                a=math.radians(90-180*j/24);raw.append((cx+k*rr*math.cos(a),cz+rr*math.sin(a),j/24))
            for j in range(1,25):
                t=j/24;raw.append((cx+(xc+k*.25-cx)*t,cz-rr+(zk-.05*f-(cz-rr))*(1-math.cos(math.pi*t/2)),1.0))
            # r22: loops billow out from the gusset (up to ~0.5 cm) instead of lying flat
            nr=len(raw)-1
            path=[(x,z,L1+(L1-L0+.02)*u+.5*math.sin(math.pi*i/nr)) for i,(x,z,u) in enumerate(raw)]
            tape(path,lw)
        # r22: two tails hanging from under the knot down the back gusset: they leave the knot
        # proud of the cloth, belly out ~1 cm, splay slightly and end above the bottom piping
        for k in (-1,1):
            n=18;path=[];z0=zk-.25;zb=max(1.4,z0-3.6*f)
            for j in range(n+1):
                t=j/n
                path.append((xc+k*(.35+.85*t+.2*math.sin(math.pi*t)),z0-(z0-zb)*t,
                             L1+.35+.5*math.sin(math.pi*t*.9)-.3*t))
            tape(path,1.2)
        # chunky wrapped knot band over the crossing (dives back to the cloth at both ends)
        n=12;path=[];pts,nrm=[],[]
        for j in range(n+1):
            t=j/n;x=xc-.9+1.8*t
            P,N=at(x,zk+.04*math.sin(math.pi*t),L0+(L2+.75-L0)*math.sin(math.pi*t)**.6)
            pts.append(P);nrm.append(N)
        _ribbon_on(V,F,pts,nrm,1.7,.55)
    return V,F


def generate(p):
    w,d,h=float(p["width"]),float(p["depth"]),float(p["height"])
    o=root("outdoor_cushion_bench")
    m=p["fabric"];trim=TRIM.get(m,"fabric_ink")
    S=_shape(w,d,h)
    A,B,C,zc,rx,ry,rz=S["A"],S["B"],S["C"],S["zc"],S["rx"],S["ry"],S["rz"]
    deform,surf=S["deform"],S["surf"]
    canvas=_canvas(m)

    # ---- single continuous shell from a welded cube-surface lattice
    xs=_axis(A,rx,1.0);ys=_axis(B,ry,1.0);zs=_axis(C,rz,.6)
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
    shell=_fix_normals(mesh_object(o,"pad_shell",V,F,[m],smooth=True))
    shell.data.materials[0]=canvas

    # ---- contrast piping cord on the top and bottom box edges (half embedded)
    pr=.5
    def contour(step=.8):
        pts=[];ix,iy=S["A0"]-rx,S["B0"]-ry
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
    for tag,phi in (("top",45.0),("bottom",-45.0)):
        c,s=math.cos(math.radians(phi)),math.sin(math.radians(phi))
        P=[]
        for cx,cy,(nx,ny) in ring:
            q=(cx+rx*c*nx,cy+ry*c*ny,zc+math.copysign(C-rz,s)+rz*s)
            x,y,z=deform(*q)
            zz=z+.45*pr*s
            if s<0:zz=max(zz,pr+.02)                # bottom cord stays on the bench, not below it
            P.append((x+.45*pr*c*nx,y+.45*pr*c*ny,zz))
        line(o,"piping_%s"%tag,P+[P[0]],pr*10,trim)

    # ---- tone-on-tone double topstitching either side of each shallow channel seam
    for si,sx in enumerate(S["seams"]):
        for off in (-.6,.6):
            P=[]
            n=48
            for t in range(n+1):
                y=-(B-ry*.9)+2*(B-ry*.9)*t/n
                x,yy,z=surf((sx+off,y,C))
                P.append((x,yy,z+.02))
            st=line(o,"topstitch_%d_%s"%(si,"a" if off<0 else "b"),P,.9,m)
            st.data.materials[0]=canvas

    # ---- four ties: a pair at each rear corner, sewn into the rear seam and tied in a flat bow
    V,F=_ties(S)
    ties=_fix_normals(mesh_object(o,"tie_ribbons",V,F,[trim],smooth=False))   # r21: flat: tight bow folds gave split corner normals
    # r22: ties in the piping colour so the bows read as real fabric ties, not embossed decals
    set_dynamic(o,component_rules={"topology":"one boxed shell with a single crowned top panel and two shallow stitched channel seams, contrast top/bottom edge piping, tone-on-tone double topstitching, four rear-seam ties, each pair tied in a bow with hanging tails against the back gusset",
        "material_slots":{"shell":m,"piping":trim,"topstitch":m,"ties":trim},"stretch_zone":["width","depth"]})
    return o


def _tie_ymax(w,d,h):
    V,_=_ties(_shape(w,d,h))
    return round(max(v[1] for v in V),3)


def install(register):
    w,d,h=130,45,8
    ps={"width":number("width",w,90,180,"Bench pad width cm"),
        "depth":number("depth",d,35,65,"Bench pad depth cm"),
        "height":number("height",h,5,13,"Foam and shell thickness cm"),
        "fabric":choice("linen",["linen","cotton","velvet"],"Outdoor-look upholstery finish")}
    ymax=_tie_ymax(w,d,h)
    md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,ymax,h],"size":[w,round(ymax+d/2,3),h]},
        "mount":"surface","role":"seating_accessory","clearance_cm":{"front":0,"side":0,"behind":0},
        "support_surfaces":[],"description":"Three-channel bench pad with four independent securing ties and contrast edge piping; no weather certification."}
    register("outdoor_cushion","bench",generate,ps,md,
        [{"relation":"surface","description":"Rest on bench seat and tie to its frame."}],
        catalog_label_params=["width","depth","height","fabric"])
