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

2026-11-20 r28: top piping moved up to the top edge (60 deg on the seam roll, cord top ~0.6 cm below
the crown) and bottom piping on the bottom edge; the top is a gentle 1.2 cm crown that rises over
~30 % of the half depth with each channel pillowed, instead of a 2 cm plateau that read as an inset
lid. Ties rebuilt as real fabric straps: two straps from the rear seam into a wrapped knot, two
open ribbon loops that stand ~2 cm off the gusset and two loose diagonal tails over the bottom
piping, at each back corner. Slightly stronger canvas weave contrast/bump. bbox computed.

2026-11-20 r29: real boxed construction. Top panel and boxing band meet at a crisp seam (0.45 cm
edge roll, plan corners rounded separately), and the welt cord runs along that seam, half buried
in both panels, in a darker tone-on-tone canvas instead of a hard ink-blue frame on the top face.
The bows are replaced by four plain flat tie tapes tucked under the rear top welt, hanging flat
down the back boxing band (bbox depth 51.0 -> 45.2). Pillowed top crown 1.6 cm, deeper channels.
"""
import math
import bmesh
from interior_engine.catalog.modeling import root, line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import mesh_object

TRIM = {"linen":"fabric_ink","cotton":"fabric_ink","velvet":"linen_oat"}
TIE_W, TIE_T = 2.0, .25


def _fix_normals(ob):
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    return ob


def _canvas(fabric,shade=1.0):
    """r29: shade<1 gives a darker tone-on-tone welt/tie variant of the same canvas.
    r26: Form-local outdoor canvas built from the stock fabric's two thread colours with ONE
    texture scale on every panel: an isotropic ~5 mm yarn grain (colour + bump) and an isotropic
    heathered slub mottle. The r22 copy mixed an X*Z thread grid on the gussets with an X*Y grid
    on top, and its ~3 mm pitch aliased in the 1024 px bake into a coarse checker on the sides.
    Fabrics without a woven graph (velvet) keep their stock material."""
    import bpy
    from interior_engine.materials.pbr import create
    name="Interior/"+fabric+("_bench_canvas" if shade==1.0 else "_bench_welt_%d"%round(shade*100))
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
        (dark[i]*.80+light[i]*.20)*shade if i<3 else 1.0 for i in range(4))
    ramp.color_ramp.elements[1].position=.68;ramp.color_ramp.elements[1].color=tuple(
        (dark[i]*.16+light[i]*.84)*shade if i<3 else 1.0 for i in range(4))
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
    bump=ns.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.26   # r28: weave reads at catalog distance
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


def _plan_axis(half, re, rp, step):
    """r29 plan lattice: coarse in the middle, ~4 mm through the plan-corner zone (so the rounded
    corner is smooth) and angle-uniform over the small seam roll at the edge."""
    a=half-rp;inner=half-re
    n=max(2,int(math.ceil(2*a/step)));n+=n%2
    mid=[-a+2*a*i/n for i in range(n+1)]
    m=max(2,int(math.ceil((rp-re)/.4)))
    pos=[a+(rp-re)*i/m for i in range(1,m+1)]+[inner+re*math.tan(math.radians(45*k/6)) for k in range(1,7)]
    return [-q for q in reversed(pos)]+mid+pos


PR=.45                                 # piping cord radius (cm)
PO=.12                                 # cord centre pushed out of the seam roll (cm)


def _core(w,d,h,ins):
    """Pure-python cushion geometry (cm). r29: a real boxed cushion. The top panel and the boxing
    band (gusset) meet at a crisp sewn seam (edge roll only ~0.45 cm), the plan corners are
    rounded separately (2.5 cm), and the piping welt is the seam itself: its cord centre lies on
    the seam roll so it is half buried in both the top panel and the boxing band. The top panel
    is pillowed (1.6 cm crown rising from the seam) with three channels sewn into it."""
    A,B=w/2,d/2
    bl=min(.35,.045*h)               # gusset bulge at mid-height
    crown=min(1.6,.2*h)
    crb=min(.5,.065*h)               # bottom dome below the bottom seam (centre touches z=0)
    A0,B0=A-ins,B-ins
    hb=h-crown-crb;C=hb/2;zc=crb+C
    rp=min(2.5,.06*d)                # plan corner radius
    re=min(.45,.15*C)                # seam roll radius (crisp boxed edge)
    seams=[-A+w/3,-A+2*w/3];sig=2.0;gd=min(1.0,.12*h)
    sl=max(2.0,.3*min(A0,B0))
    gmax=(1-math.exp(-A0/sl))*(1-math.exp(-B0/sl))

    def dome(x,y):
        dx=max(0.0,A0-abs(x));dy=max(0.0,B0-abs(y))
        return (1-math.exp(-dx/sl))*(1-math.exp(-dy/sl))/gmax

    def cmap(x,y):
        """square plan corner -> quarter disc of radius rp (identity outside the corner zones)"""
        ux=abs(x)-(A0-rp);vy=abs(y)-(B0-rp)
        if ux>0 and vy>0:
            s=max(ux,vy)/math.hypot(ux,vy)
            x=math.copysign(A0-rp+ux*s,x);y=math.copysign(B0-rp+vy*s,y)
        return x,y

    def pn(x,y):
        """outward plan normal and distance from the plan-corner centre line"""
        qx=abs(x)-(A0-rp);qy=abs(y)-(B0-rp)
        sx=math.copysign(1.0,x);sy=math.copysign(1.0,y)
        if qx>0 and qy>0:
            r=math.hypot(qx,qy);return (sx*qx/r,sy*qy/r),r
        if qx>=qy:return (sx,0.0),qx
        return (0.0,sy),qy

    def deform(x,y,z):
        zr=max(-1.0,min(1.0,(z-zc)/C))
        (nx,ny),r=pn(x,y)
        t=max(0.0,min(1.0,(r-(rp-re))/re))
        f=bl*(1-zr*zr)*t
        x0,y0=x,y
        x+=nx*f;y+=ny*f
        g=dome(x0,y0)
        wt=max(0.0,zr)**3;wb=max(0.0,-zr)**3
        u=((x0+A)%(w/3))/(w/3)
        dc=max(0.0,math.sin(math.pi*u))**.5
        gs=sum(math.exp(-((x0-sx)/sig)**2) for sx in seams)
        z+=wt*g*(crown*(.45+.55*dc)-gd*gs)-wb*g*crb
        return x,y,z

    def surf(P):
        inner=(A0-re,B0-re,C-re)
        cl=[max(-inner[i],min(inner[i],P[i])) for i in range(3)]
        dv=[P[i]-cl[i] for i in range(3)]
        L=math.sqrt(sum(q*q for q in dv)) or 1.0
        x,y=cmap(cl[0]+re*dv[0]/L,cl[1]+re*dv[1]/L)
        return deform(x,y,zc+cl[2]+re*dv[2]/L)

    S=dict(A=A,B=B,A0=A0,B0=B0,bl=bl,C=C,zc=zc,hb=hb,crown=crown,re=re,rp=rp,seams=seams,
           deform=deform,surf=surf,cmap=cmap,pn=pn)
    S["piping"]=_piping(S)
    return S


def _piping(S):
    """r29: centre lines of the top and bottom welts. Each cord runs along the 45 deg line of the
    seam roll between panel and boxing band and is pushed out only PO, so it is half sewn into
    both panels (continuous with them) instead of lying on the top face."""
    A0,B0,C,zc,re=S["A0"],S["B0"],S["C"],S["zc"],S["re"]
    cmap,pn,deform=S["cmap"],S["pn"],S["deform"]
    c=math.sqrt(.5)
    a=A0-re+re*c;b=B0-re+re*c
    sq=[(a,-b),(a,b),(-a,b),(-a,-b)]
    out={}
    for tag,s in (("top",1.0),("bottom",-1.0)):
        z0=zc+s*(C-re+re*c)
        P=[]
        for i in range(4):
            p,q=sq[i],sq[(i+1)%4]
            L=math.hypot(q[0]-p[0],q[1]-p[1]);n=max(2,int(math.ceil(L/.3)))
            for j in range(n):
                f=j/n
                X,Y=cmap(p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f)
                X,Y,Z=deform(X,Y,z0)
                (nx,ny),_=pn(X,Y)
                zz=Z+s*PO*c
                if s<0:zz=max(zz,PR)              # bottom cord rests on the bench
                P.append((X+nx*PO*c,Y+ny*PO*c,zz))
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


def _tape(V,F,pts,wv,width,thick):
    """Fabric tape of real thickness along pts with an explicit per-point width direction (used for
    bow loops, whose tip turns straight out of the cloth so the surface-based frame degenerates)."""
    n=len(pts);base=len(V)
    for i,P in enumerate(pts):
        a=pts[max(i-1,0)];b=pts[min(i+1,n-1)]
        t=[b[j]-a[j] for j in range(3)];L=math.sqrt(sum(q*q for q in t)) or 1.0
        t=[q/L for q in t];w=list(wv[i])
        dp=sum(w[j]*t[j] for j in range(3));w=[w[j]-dp*t[j] for j in range(3)]
        L=math.sqrt(sum(q*q for q in w)) or 1.0;w=[q/L for q in w]
        nv=[t[1]*w[2]-t[2]*w[1],t[2]*w[0]-t[0]*w[2],t[0]*w[1]-t[1]*w[0]]
        for sw,sn in ((-1,-1),(1,-1),(1,1),(-1,1)):
            V.append(tuple(P[j]+sw*w[j]*width/2+sn*nv[j]*thick/2 for j in range(3)))
    for i in range(n-1):
        a,b=base+4*i,base+4*(i+1)
        for k in range(4):
            F.append((a+k,a+(k+1)%4,b+(k+1)%4,b+k))
    F.append((base+3,base+2,base+1,base));e=base+4*(n-1);F.append((e,e+1,e+2,e+3))


def _ties(S):
    """r29: four plain flat fabric tapes, a pair at each back corner. Each tape's root is tucked
    under the rear top welt (sewn into the seam), then it hangs straight down flat against the
    boxing band with a slight outward splay and a square-cut end just above the bottom welt."""
    B0,C,zc,re=S["B0"],S["C"],S["zc"],S["re"]
    A=S["A"];surf=S["surf"]
    V,F=[],[]

    def back(x,z):
        lo,hi=-C-60.0,C+60.0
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

    zt=zc+(C-re)+.1                       # root: under the rear top welt
    zbp=max(p[2] for p in S["piping"]["bottom"])+PR
    ze=zbp+.25                            # square-cut end just above the bottom welt
    for side in (-1,1):
        xc=side*(A-9.0)
        for k in (-1,1):
            n=24;pts,nrm=[],[]
            for j in range(n+1):
                t=j/n
                P,N=at(xc+k*(1.35+1.0*t*t),zt-(zt-ze)*t,-.1+.24*min(1.0,t*4.0)+.08*t**3)
                pts.append(P);nrm.append(N)
            _ribbon_on(V,F,pts,nrm,TIE_W,TIE_T)
    return V,F


def _shell(S):
    A0,B0,C,re,rp,surf=S["A0"],S["B0"],S["C"],S["re"],S["rp"],S["surf"]
    xs=_plan_axis(A0,re,rp,1.0);ys=_plan_axis(B0,re,rp,1.0);zs=_axis(C,re,.6)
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
    B0,C,surf=S["B0"],S["C"],S["surf"]
    canvas=_canvas(m)
    # r29: welt and ties in a darker tone-on-tone version of the same canvas (the r28 ink-blue
    # cord read as a hard wire frame); fabrics without a woven canvas keep the stock trim fabric.
    welt=_canvas(m,.6)
    if welt is canvas:welt=None

    # ---- single continuous shell from a welded cube-surface lattice
    V,F=_shell(S)
    shell=_fix_normals(mesh_object(o,"pad_shell",V,F,[m],smooth=True))
    shell.data.materials[0]=canvas

    # ---- welted seams: the piping cord IS the top/bottom seam, half sewn into panel and band
    for tag,P in S["piping"].items():
        pc=line(o,"piping_%s"%tag,P+[P[0]],PR*10,trim)
        if welt is not None:pc.data.materials[0]=welt

    # ---- tone-on-tone double topstitching either side of each shallow channel seam
    for si,sx in enumerate(S["seams"]):
        for off in (-.6,.6):
            P=[]
            n=48
            for t in range(n+1):
                y=-(B0-2.0)+2*(B0-2.0)*t/n
                x,yy,z=surf((sx+off,y,C))
                P.append((x,yy,z+.02))
            st=line(o,"topstitch_%d_%s"%(si,"a" if off<0 else "b"),P,.9,m)
            st.data.materials[0]=canvas

    # ---- four flat tie tapes: a pair at each rear corner, tucked under the rear top welt
    V,F=_ties(S)
    ties=_fix_normals(mesh_object(o,"tie_ribbons",V,F,[trim],smooth=False))
    if welt is not None:ties.data.materials[0]=welt
    set_dynamic(o,component_rules={"topology":"one boxed shell with a pillowed top panel, crisp welted top and bottom seams and two stitched channel seams, tone-on-tone double topstitching, four flat tie tapes sewn into the rear top seam hanging down the back boxing band",
        "material_slots":{"shell":m,"piping":m if welt is not None else trim,"topstitch":m,"ties":m if welt is not None else trim},"stretch_zone":["width","depth"]})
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
