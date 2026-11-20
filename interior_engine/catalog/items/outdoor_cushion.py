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

2026-11-20 r26: soft lofted box cushion (top dome 2.0 cm, bottom dome 0.5 cm, 0.4 cm gusset
bulge, 2.5 cm rounded corners), one fine canvas weave scale on every panel (triplanar, isotropic
grain and slubs), piping centred on the top and bottom seams at the outer edge, and one larger
tied bow (two loops, two tails) at each back corner. bbox metadata computed from the geometry.

2026-11-20 r27: canvas rebuilt so the gussets match the top in scale and tone: no 2.5 cm slub
mottle, no sub-texel bump octaves (they aliased in the export bake into dark grit on vertical
panels); a fine warp/weft yarn grain, light bump and a soft +-4 % tonal drift. Geometry unchanged.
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
    """r26: Form-local outdoor canvas built from the stock fabric's two thread colours with ONE
    texture scale on every panel: an isotropic ~5 mm yarn grain (colour + bump) and an isotropic
    heathered slub mottle. The r22 copy mixed an X*Z thread grid on the gussets with an X*Y grid
    on top, and its ~3 mm pitch aliased in the 1024 px bake into a coarse checker on the sides.
    Fabrics without a woven graph (velvet) keep their stock material."""
    import bpy
    from interior_engine.materials.pbr import create
    name="Interior/"+fabric+"_bench_canvas"
    m=bpy.data.materials.get(name)
    if m is not None:return m
    base=create(fabric)
    if not base.use_nodes or not any(n.type=="TEX_WAVE" for n in base.node_tree.nodes):
        return base
    bp=next(n for n in base.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    dark=light=tuple(bp.inputs["Base Color"].default_value)
    if bp.inputs["Base Color"].links and bp.inputs["Base Color"].links[0].from_node.type=="VALTORGB":
        el=bp.inputs["Base Color"].links[0].from_node.color_ramp.elements
        dark,light=tuple(el[0].color),tuple(el[-1].color)
    m=base.copy();m.name=name
    nt=m.node_tree;ns=nt.nodes;lk=nt.links
    for n in list(ns):
        if n.type not in ("OUTPUT_MATERIAL","BSDF_PRINCIPLED"):ns.remove(n)
    p=next(n for n in ns if n.type=="BSDF_PRINCIPLED")

    # r27: the r26 copy looked right on the top but the face-on gussets read darker, coarse and
    # blotchy: (1) a 2.5 cm "slub" mottle multiplied the colour by up to -16 %, which is invisible
    # on the foreshortened top and dominant on a gusset seen square-on; (2) a strong bump whose
    # finest octave (~0.4 mm) was below the 0.59 mm texel of the 0.6 m / 1024 px export bake, so
    # the baked normal map was aliased pixel noise that the raking key light turned into dark
    # grit on every vertical panel. Now: the exporter box-projects the shell in world metres with
    # this material's single 0.6 m tile (same texel density on top, gussets and bottom), and the
    # texture itself is resolution-safe: a fine two-direction canvas grain (warp/weft streaks of
    # ~2.5-3 mm, >= 4 texels each), a light bump and only a soft +-4 % large-scale tonal drift.
    geo=ns.new("ShaderNodeNewGeometry");P=geo.outputs["Position"]          # world metres
    # First noise node sets the export tile (tile = 300/scale, clamped to 0.60 m): keep 150.
    gr=ns.new("ShaderNodeTexNoise");gr.inputs["Scale"].default_value=150.0
    gr.inputs["Detail"].default_value=1.0;gr.inputs["Roughness"].default_value=.5
    lk.new(P,gr.inputs["Vector"])

    def streak(sx,sy,sz):
        """Noise stretched along one axis: elongated yarn streaks (warp or weft)."""
        mp=ns.new("ShaderNodeMapping");mp.inputs["Scale"].default_value=(sx,sy,sz)
        lk.new(P,mp.inputs["Vector"])
        nz=ns.new("ShaderNodeTexNoise");nz.inputs["Scale"].default_value=1.0
        nz.inputs["Detail"].default_value=1.0;nz.inputs["Roughness"].default_value=.5
        lk.new(mp.outputs["Vector"],nz.inputs["Vector"])
        return nz.outputs["Fac"]
    # warp runs along X (pad length), weft across: fine on short axis, long on the thread axis.
    # Z gets the fine frequency in both so gussets show the same thread size as the top.
    wa=streak(60.0,360.0,360.0);we=streak(360.0,60.0,360.0)
    th=ns.new("ShaderNodeMath");th.operation="ADD";lk.new(wa,th.inputs[0]);lk.new(we,th.inputs[1])
    yarn=ns.new("ShaderNodeMath");yarn.operation="MULTIPLY_ADD"
    lk.new(th.outputs[0],yarn.inputs[0]);yarn.inputs[1].default_value=.35
    lk.new(gr.outputs["Fac"],yarn.inputs[2])                                  # grain + .35*(warp+weft)
    nrm=ns.new("ShaderNodeMath");nrm.operation="MULTIPLY"
    lk.new(yarn.outputs[0],nrm.inputs[0]);nrm.inputs[1].default_value=1/1.7   # mean ~.5
    tex=nrm.outputs[0]
    ramp=ns.new("ShaderNodeValToRGB")
    # centred on the yarn signal's mean (.5) so the overall tone stays the r26 cream
    ramp.color_ramp.elements[0].position=.32;ramp.color_ramp.elements[0].color=tuple(
        dark[i]*.72+light[i]*.28 if i<3 else 1.0 for i in range(4))
    ramp.color_ramp.elements[1].position=.68;ramp.color_ramp.elements[1].color=tuple(
        dark[i]*.22+light[i]*.78 if i<3 else 1.0 for i in range(4))
    lk.new(tex,ramp.inputs["Fac"])
    sl=ns.new("ShaderNodeTexNoise");sl.inputs["Scale"].default_value=6.0       # ~15 cm drift
    sl.inputs["Detail"].default_value=1.0;sl.inputs["Roughness"].default_value=.5
    lk.new(P,sl.inputs["Vector"])
    tone=ns.new("ShaderNodeValToRGB")
    tone.color_ramp.elements[0].position=.30;tone.color_ramp.elements[0].color=(.95,.95,.94,1)
    tone.color_ramp.elements[1].position=.70;tone.color_ramp.elements[1].color=(1.03,1.03,1.03,1)
    lk.new(sl.outputs["Fac"],tone.inputs["Fac"])
    mx=ns.new("ShaderNodeMix");mx.data_type="RGBA";mx.blend_type="MULTIPLY"
    mx.inputs["Factor"].default_value=1.0
    lk.new(ramp.outputs["Color"],mx.inputs[6]);lk.new(tone.outputs["Color"],mx.inputs[7])
    lk.new(mx.outputs[2],p.inputs["Base Color"])
    bump=ns.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.18
    bump.inputs["Distance"].default_value=.0003
    lk.new(tex,bump.inputs["Height"]);lk.new(bump.outputs["Normal"],p.inputs["Normal"])
    p.inputs["Roughness"].default_value=.86
    return m


def _axis(half, r, step):
    """Lattice coordinates for one axis: uniform inside, angle-uniform in both rounding bands."""
    inner=half-r
    n=max(1,int(math.ceil(2*inner/step)))
    if n%2:n+=1                                   # keep a vertex on the centre line (crown apex)
    mid=[-inner+2*inner*i/n for i in range(n+1)]
    band=[r*math.tan(math.radians(45*k/6)) for k in range(1,7)]   # P offsets beyond inner
    return [-(inner+b) for b in reversed(band)]+mid+[inner+b for b in band]


PR=.5                                  # piping cord radius (cm)


def _core(w,d,h,ins):
    """Pure-python cushion geometry (cm). r26: a filled, lofted box cushion: top panel domed
    ~2.0 cm and bottom panel ~0.5 cm (both rising smoothly from the piped seams), gussets bulging
    ~0.6 cm at mid-height, soft 2.5 cm plan corners and a soft roll into each seam. The three
    quilted channels remain as shallow sewn dips in the top dome."""
    A,B=w/2,d/2
    bl=min(.4,.05*h)                 # gusset bulge at mid-height (piping stays flush with it)
    crown=min(2.0,.25*h)             # top dome above the top seam
    crb=min(.5,.065*h)               # bottom dome below the bottom seam (centre touches z=0)
    A0,B0=A-ins,B-ins
    hb=h-crown-crb;C=hb/2;zc=crb+C
    rx=ry=min(2.5,.06*d);rz=min(1.2,.4*C)
    seams=[-A+w/3,-A+2*w/3];sig=1.8;gd=min(1.0,.12*h)
    sl=max(2.0,.18*min(A0,B0))      # dome rise length from the seam
    gmax=(1-math.exp(-A0/sl))*(1-math.exp(-B0/sl))

    def dome(x,y):
        dx=max(0.0,A0-abs(x));dy=max(0.0,B0-abs(y))
        return (1-math.exp(-dx/sl))*(1-math.exp(-dy/sl))/gmax

    def deform(x,y,z):
        zr=max(-1.0,min(1.0,(z-zc)/C))
        cx=max(-(A0-rx),min(A0-rx,x));cy=max(-(B0-ry),min(B0-ry,y))
        dx,dy=x-cx,y-cy;L=math.hypot(dx,dy)
        x0,y0=x,y
        if L>1e-9:
            f=bl*(1-zr*zr)*min(1.0,L/rx)
            x+=dx/L*f;y+=dy/L*f
        g=dome(x0,y0)
        wt=max(0.0,zr)**3;wb=max(0.0,-zr)**3
        u=((x0+A)%(w/3))/(w/3)
        dc=max(0.0,math.sin(math.pi*u))**.5
        gs=sum(math.exp(-((x0-sx)/sig)**2) for sx in seams)
        z+=wt*g*(crown*(.6+.4*dc)-gd*gs)-wb*g*crb
        return x,y,z

    def surf(P):
        inner=(A0-rx,B0-ry,C-rz);rr=(rx,ry,rz)
        cl=[max(-inner[i],min(inner[i],P[i])) for i in range(3)]
        dv=[(P[i]-cl[i])/rr[i] for i in range(3)]
        L=math.sqrt(sum(q*q for q in dv)) or 1.0
        return deform(cl[0]+rx*dv[0]/L,cl[1]+ry*dv[1]/L,zc+cl[2]+rz*dv[2]/L)

    S=dict(A=A,B=B,A0=A0,B0=B0,bl=bl,C=C,zc=zc,hb=hb,crown=crown,rx=rx,ry=ry,rz=rz,seams=seams,
           deform=deform,surf=surf)
    S["piping"]=_piping(S)
    return S


def _piping(S):
    """Centre lines of the top and bottom piping cords: exactly on the seam (the 45 deg point of
    the seam roll) at the outer edge, pushed out so the cord half-covers the seam."""
    A0,B0,rx,ry,rz,C,zc,deform=S["A0"],S["B0"],S["rx"],S["ry"],S["rz"],S["C"],S["zc"],S["deform"]
    pts=[];ix,iy=A0-rx,B0-ry
    corners=[(ix,iy,0),(-ix,iy,90),(-ix,-iy,180),(ix,-iy,270)]
    sides=[((ix,-iy),(ix,iy)),((ix,iy),(-ix,iy)),((-ix,iy),(-ix,-iy)),((-ix,-iy),(ix,-iy))]
    for (a,b),(cx,cy,a0) in zip(sides,corners):
        L=math.hypot(b[0]-a[0],b[1]-a[1]);n=max(1,int(L/.8))
        nrm=((b[1]-a[1])/L,-(b[0]-a[0])/L)
        for t in range(n):
            f=t/n;pts.append((a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f,nrm))
        for t in range(10):
            th=math.radians(a0+9*t);pts.append((cx,cy,(math.cos(th),math.sin(th))))
    out={}
    for tag,phi in (("top",45.0),("bottom",-45.0)):
        c,s=math.cos(math.radians(phi)),math.sin(math.radians(phi))
        P=[]
        for cx,cy,(nx,ny) in pts:
            x,y,z=deform(cx+rx*c*nx,cy+ry*c*ny,zc+math.copysign(C-rz,s)+rz*s)
            zz=z+.4*PR*s
            if s<0:zz=max(zz,PR)              # thin pads: bottom cord rests on the bench
            P.append((x+.4*PR*c*nx,y+.4*PR*c*ny,zz))
        out[tag]=P
    return out


def _shape(w,d,h):
    """Core inset so the outermost cloth/piping lands exactly on the w x d footprint."""
    S=_core(w,d,h,0.0)
    ex=max(max(abs(p[0]) for p in S["piping"]["top"])+PR-S["A"],S["bl"])
    return _core(w,d,h,ex)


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
    T=TIE_T;bw=2.0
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

    # r26: one clearly readable tied bow at each back corner: the tie pair leaves the rear top
    # seam under the piping, is knotted ~1.7 cm lower, throws two short loops sideways and lets
    # two tails hang down the back gusset to just above the bottom piping (wider tape, loops that
    # stand ~1 cm off the cloth, a chunky knot).
    zt=S["zc"]+(C-rz)+rz*.5               # under the top piping cord (sewn into the seam)
    f=max(.5,min(1.0,(zt-1.0)/4.6))       # bow shrinks on thin pads to stay above the bottom cord
    zk=zt-1.7*f                           # knot centre
    zs=S["zc"]+(C-rz)+rz*.5*max(0.0,min(1.0,(C-2.4)/.5))   # thin pads: leave below the tight seam roll
    for side in (-1,1):
        xc=side*(A-9.0)
        for k in (-1,1):
            n=8;path=[]
            for j in range(n+1):
                t=j/n;e=t*t*(3-2*t)
                path.append((xc+k*(1.0-.55*t),zs-(zs-(zk+.4*f))*t,-.05+(L0+.05)*min(1.0,t*2.5)))
            tape(path,bw)
        for k in (-1,1):
            rr=max(1.0,1.3*f);lw=min(1.25,.75*rr);Lp=4.4*f+.4
            cx,cz=xc+k*(Lp-rr),zk-.2*f
            raw=[]
            for j in range(25):
                t=j/24;raw.append((xc+k*.3+(cx-xc-k*.3)*t,zk+(cz+rr-zk)*math.sin(math.pi*t/2),0.0))
            for j in range(1,24):
                a=math.radians(90-180*j/24);raw.append((cx+k*rr*math.cos(a),cz+rr*math.sin(a),j/24))
            for j in range(1,25):
                t=j/24;raw.append((cx+(xc+k*.3-cx)*t,cz-rr+(zk-.05*f-(cz-rr))*(1-math.cos(math.pi*t/2)),1.0))
            nr=len(raw)-1
            path=[(x,z,L1+(L1-L0+.02)*u+.8*math.sin(math.pi*i/nr)) for i,(x,z,u) in enumerate(raw)]
            tape(path,lw)
        for k in (-1,1):
            n=18;path=[];z0=zk-.3;zb=max(1.8,z0-3.2*f)
            for j in range(n+1):
                t=j/n
                path.append((xc+k*(.4+1.1*t),z0-(z0-zb)*t,L2+.9-.6*t+.3*math.sin(math.pi*t)))
            tape(path,1.5)
        n=12;pts,nrm=[],[]
        for j in range(n+1):
            t=j/n;x=xc-1.0+2.0*t
            P,N=at(x,zk+.04*math.sin(math.pi*t),L0+(L2+1.3-L0)*math.sin(math.pi*t)**.6)
            pts.append(P);nrm.append(N)
        _ribbon_on(V,F,pts,nrm,2.1,.6)
    return V,F


def _shell(S):
    A,B,C,rx,ry,rz,surf=S["A"],S["B"],S["C"],S["rx"],S["ry"],S["rz"],S["surf"]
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
    V,F=_shell(S)
    shell=_fix_normals(mesh_object(o,"pad_shell",V,F,[m],smooth=True))
    shell.data.materials[0]=canvas

    # ---- contrast piping cord exactly on the top and bottom seams at the outer edge
    for tag,P in S["piping"].items():
        line(o,"piping_%s"%tag,P+[P[0]],PR*10,trim)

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
    set_dynamic(o,component_rules={"topology":"one lofted boxed shell with domed top and bottom panels and two shallow stitched channel seams, contrast top/bottom edge piping, tone-on-tone double topstitching, four rear-seam ties, each pair tied in a bow with hanging tails against the back gusset",
        "material_slots":{"shell":m,"piping":trim,"topstitch":m,"ties":trim},"stretch_zone":["width","depth"]})
    return o


def _bbox(w,d,h):
    """Exact default-parameter bounds (cm) of shell, piping cords (+ cord radius) and ties."""
    S=_shape(w,d,h)
    pts=list(_shell(S)[0])+list(_ties(S)[0])
    for P in S["piping"].values():
        for x,y,z in P:
            pts+=[(x-PR,y-PR,z-PR),(x+PR,y+PR,z+PR)]
    lo=[round(min(p[i] for p in pts),3) for i in range(3)]
    hi=[round(max(p[i] for p in pts),3) for i in range(3)]
    return lo,hi


def install(register):
    w,d,h=130,45,8
    ps={"width":number("width",w,90,180,"Bench pad width cm"),
        "depth":number("depth",d,35,65,"Bench pad depth cm"),
        "height":number("height",h,5,13,"Foam and shell thickness cm"),
        "fabric":choice("linen",["linen","cotton","velvet"],"Outdoor-look upholstery finish")}
    lo,hi=_bbox(w,d,h)
    md={"bbox_cm":{"min":lo,"max":hi,"size":[round(hi[i]-lo[i],3) for i in range(3)]},
        "mount":"surface","role":"seating_accessory","clearance_cm":{"front":0,"side":0,"behind":0},
        "support_surfaces":[],"description":"Three-channel bench pad with four independent securing ties and contrast edge piping; no weather certification."}
    register("outdoor_cushion","bench",generate,ps,md,
        [{"relation":"surface","description":"Rest on bench seat and tie to its frame."}],
        catalog_label_params=["width","depth","height","fabric"])
