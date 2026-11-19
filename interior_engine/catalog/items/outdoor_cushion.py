"""S1 slot 62: outdoor bench cushion with segmented foam and tie straps.

2026-11-19 r19: ONE boxed cushion shell (rounded box mapped from a welded lattice, flat bottom,
straight vertical gussets) whose top panel has a single gentle crown; the two channel seams are
shallow sewn dips with tone-on-tone double topstitching, fading out before the piped edge, so the
gussets and piping run straight (no pinched notches). Contrast piping cord sits right on the top
and bottom box edges. The four ties come out of the rear top seam, hang down the back gusset and
fall onto the surface in soft curving tails with a loose fold. The shell and ties use a
Form-local outdoor-canvas variant of the fabric with a coarser, visible weave.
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
    k=52.0/min(n.inputs["Scale"].default_value for n in waves)
    for n in waves:
        n.inputs["Scale"].default_value*=k
        n.inputs["Distortion"].default_value=.32
    for n in nodes:
        if n.type=="VECT_MATH" and n.operation=="MULTIPLY":
            v=tuple(n.inputs[1].default_value)
            n.inputs[1].default_value=(v[0]*4,v[1]*4,v[2]*4)
        if n.type=="BUMP":
            n.inputs["Strength"].default_value=.62;n.inputs["Distance"].default_value=.0007
    # Heathered yarn: a soft multi-centimetre tone mottle multiplied into the weave colour, so
    # even flat-lit top panels read as woven outdoor canvas rather than matte plastic.
    nt=m.node_tree;lk=nt.links
    bsdf=next((n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"),None)
    geo=next((n for n in nt.nodes if n.type=="NEW_GEOMETRY"),None)
    if bsdf is not None and geo is not None and bsdf.inputs["Base Color"].links:
        src=bsdf.inputs["Base Color"].links[0].from_socket
        st=nt.nodes.new("ShaderNodeVectorMath");st.operation="MULTIPLY"
        st.inputs[1].default_value=(1.0,7.0,1.0)          # slubs stretched along the warp
        lk.new(geo.outputs["Position"],st.inputs[0])
        nz=nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value=11.0;nz.inputs["Detail"].default_value=6.0
        nz.inputs["Roughness"].default_value=.62
        lk.new(st.outputs["Vector"],nz.inputs["Vector"])
        tone=nt.nodes.new("ShaderNodeValToRGB")
        tone.color_ramp.elements[0].position=.36;tone.color_ramp.elements[0].color=(.86,.85,.83,1)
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
    crown=min(.9,.12*h)              # single top-panel crown above the boxed height
    hb=h-crown;C=hb/2;zc=C           # boxed core: z 0..hb, flat bottom on the bench
    rx=ry=min(3.0,.07*d);rz=min(1.8,.5*C)
    seams=[-A+w/3,-A+2*w/3];sig=1.3;gd=min(1.0,.12*h)

    def deform(x,y,z):
        s=max(0.0,(z-zc)/C);wt=s**4                 # only the top panel moves
        ex=1-min(1.0,abs(x)/A)**8;ey=1-min(1.0,abs(y)/B)**4
        u=((x+A)%(w/3))/(w/3)
        dc=max(0.0,math.sin(math.pi*u))**.6
        g=sum(math.exp(-((x-sx)/sig)**2) for sx in seams)
        z+=wt*ey*(crown*ex*(.72+.28*dc)-gd*g)
        return x,y,z

    def surf(P):
        inner=(A-rx,B-ry,C-rz);rr=(rx,ry,rz)
        cl=[max(-inner[i],min(inner[i],P[i])) for i in range(3)]
        dv=[(P[i]-cl[i])/rr[i] for i in range(3)]
        L=math.sqrt(sum(q*q for q in dv)) or 1.0
        return deform(cl[0]+rx*dv[0]/L,cl[1]+ry*dv[1]/L,zc+cl[2]+rz*dv[2]/L)

    return dict(A=A,B=B,C=C,zc=zc,hb=hb,crown=crown,rx=rx,ry=ry,rz=rz,seams=seams,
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


def _ties(S):
    """Four ties, a pair at each rear corner: tucked under the top piping, hanging down the back
    gusset, bending onto the surface and curving away in soft tails with one loose fold."""
    A,B,C,zc,rz,ry=S["A"],S["B"],S["C"],S["zc"],S["rz"],S["ry"]
    c45=math.cos(math.radians(45))
    V,F=[],[]
    ht=TIE_T/2
    yb=B+ht+.02                                   # hanging face just clear of the gusset
    br=.9                                         # floor bend radius
    for side in (-1,1):
        xc=side*(A-9.0)
        for k,(turn,length) in ((-1,(58.0,9.5)),(1,(46.0,11.0))):
            x0=xc+k*side*1.6
            ld=k*side                              # inner tie turns inward, outer outward
            zp=S["deform"](x0,B-ry+ry*c45,zc+(C-rz)+rz*c45)[2]
            pts=[(x0,B-2.2,zp-.05),(x0,B-.9,zp+.02),(x0,B-.15,zp-.12),(x0,yb-.05,zp-.55),(x0,yb,zp-1.2)]
            zf=ht+.025;ztop=zp-1.2;zbot=zf+br
            nd=max(2,int((ztop-zbot)/.8))
            for j in range(1,nd+1):
                z=ztop+(zbot-ztop)*j/nd
                pts.append((x0,yb+.04*math.sin(math.pi*j/nd),z))   # hangs with a faint belly
            cy,cz=yb+br,zbot
            for j in range(1,7):
                a=math.radians(90*j/6)
                pts.append((x0,cy-br*math.cos(a),cz-br*math.sin(a)))
            x,y=pts[-1][0],pts[-1][1]
            n=int(length/.55)
            for j in range(1,n+1):
                t=j/n
                hd=math.radians(turn*(3*t*t-2*t*t*t))
                x+=ld*math.sin(hd)*length/n;y+=math.cos(hd)*length/n
                fold=.42*max(0.0,math.sin(math.pi*(t-.2)/.42)) if .2<t<.62 else 0.0
                pts.append((x,y,zf+fold))
            _ribbon(V,F,pts,TIE_W,TIE_T)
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

    # ---- four ties: a pair at each rear corner, hanging and falling into soft tails
    V,F=_ties(S)
    ties=_fix_normals(mesh_object(o,"tie_ribbons",V,F,[m],smooth=True))
    ties.data.materials[0]=canvas
    set_dynamic(o,component_rules={"topology":"one boxed shell with a single crowned top panel and two shallow stitched channel seams, contrast top/bottom edge piping, tone-on-tone double topstitching, four paired rear-corner ties hanging into soft tails",
        "material_slots":{"shell":m,"piping":trim,"topstitch":m,"ties":m},"stretch_zone":["width","depth"]})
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
