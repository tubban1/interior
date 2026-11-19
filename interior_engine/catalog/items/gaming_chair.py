"""Independent S1 parametric form gaming_chair/office, Windows slots 101-110.

2026-11-17 repair round 3 (review: boxy slab seat and stacked-box back, plain-block wings and
pillows; cartoonish brown/black two-tone; flat black rear slab with an exposed bracket plate and
bar; thin flat arm pads on floating brackets; 43 cm seat with a gap to the back and a headrest
floating over the neck pillow). Racing-style gaming chair, back on +Y, front -Y:
- five-star base with tapered legs, twin-wheel casters, gas lift with bellows, tilt mechanism;
- contoured bucket seat (54 cm): ONE swept cushion with a waterfall front, raised rounded side
  bolsters and a charcoal knit centre insert on a moulded shell, carried by an under-seat
  plate on the mechanism;
- ONE contoured reclined back: a racing silhouette (waist, shoulder wings, neck notch and an
  integrated headrest) swept as a single cushion with forward body wings, lumbar contour,
  knit centre panels and a convex leather rear with a knit rear panel; its lower front sits
  in the seat's rear (no gap);
- neck and lumbar pillows are domed contoured cushions sunk into the back surface;
- side recline brackets (under-seat arm + upright bolted to the back's side) with pivot covers
  and a recline lever replace the central bracket plate / bar;
- 4D armrests: under-seat L bracket, thick post with an adjuster sleeve and button, domed pad.
Colours: black leather + charcoal knit (contemporary), black frame. Deterministic, cm.

2026-11-17 repair round 5 (review: upholstery flat grey / charcoal without grain or weave; rear
mesh panel a flat rectangle; back a very thin slab with an abrupt headrest bulge; boxy, loosely
connected arm brackets / sleeves and seat mount):
- form-local material variants: pebbled leather grain and a dark honeycomb spacer-mesh knit;
- the centre panels of the back and seat are diamond-quilted in the geometry itself, and the
  rear mesh panel is a recessed inlay in the leather shell;
- the back is a thicker shell (convex padded rear, deeper front) whose body wings blend
  gradually into the shoulders and headrest; the neck pillow is flatter and sunk deeper;
- each armrest is one bent round steel tube that leaves the tilt mechanism under the seat,
  is bolted to the under-seat plate, bends up and carries a round adjuster sleeve, collar and
  a pad carrier under the pad; the gas lift enters a tapered socket under the mechanism.

2026-11-17 repair round 7 (review: back + headrest a stiff boxy slab with flat sides; leather and
perforated inserts a coarse speckled / dotted placeholder texture; seat bolsters wide and flat
with a hard front edge):
- the back is a sculpted racing shell: hips -> waist -> flared shoulder wings -> a headrest that
  tapers in one S-curve to a rounded top; soft (superellipse 4) cross-sections that run out to a
  thin rolled edge instead of a flat side wall; deep forward torso bolsters; the whole shell is
  bowed in side view (lumbar forward, headrest tipped forward); plain convex leather rear;
- upholstery: black leather whose grain is in the normal map only (no colour speckle), and the
  centre panels are the stock woven fabric (fabric_ink) instead of the dotted spacer mesh;
- seat: narrower, crowned side bolsters that fade toward the front, and a long 75 deg waterfall
  whose padding thins out, so the front is a soft roll rather than a hard edge;
- neck / lumbar pillows are soft ovals (rounded outline, domed) instead of blocks.
2026-11-17 repair round 9 (machine gate: 2 faces with opposed corner normals on contoured_back):
- the swept cushions (back, seat, pillows, arm pads) no longer have sliver edge columns, and the
  corner quads of each sheet are split through the corner vertex; shapes and bbox unchanged.
2026-11-18 repair round 12 (review: lumpy, dented seat / back; blue inserts bleeding past the
bolsters; arms on a thin floating tube; plastic-looking leather; blob pillows) - simpler:
- no quilting grooves in the geometry: the seat and back are smooth upholstered sweeps;
- charcoal woven centre panels that stop well inside the bolsters (no blue);
- loose neck / lumbar pillows removed;
- armrests on a conventional bracket: flat steel bar bolted under the seat plate, rectangular
  upright, black height-adjust cover with button, pad carrier, pad (both sides identical);
- satin PU leather with a gentle tonal mottle and a deeper fine grain. bbox unchanged.
2026-11-19 repair round 14 (review: flat uniform grey upholstery with no stitching / piping;
blobby back slab without defined bolsters, wings or pillows; a decal-like flat seat insert; thin
boxy arm pads on rigid black blocks):
- black satin PU leather with red PU centre inserts, grey piping on every insert / bolster seam,
  red twin stitch lines on the bolsters and arm pads, black channel tufting across the inserts;
- back = thin leather shell + separate raised side bolsters that flare into shoulder wings, a
  recessed red insert between them, charcoal-bezel harness slots, and a piped headrest pillow
  and lumbar pillow, each held by a strap that wraps round the back;
- seat = base cushion + separate raised side bolsters + a recessed red insert swept along the
  same path as the cushion, so it follows the dish and rolls over the waterfall front;
- 4D armrests: tapered rounded charcoal shroud over the column, shaped domed pad. bbox unchanged.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line,tapered_leg
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_101_110 as base
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items._casework import set_dynamic

MAIN="leather_black";INS="fabric_ink";FR="metal_dark";SHELL="vinyl_charcoal"
TH=math.radians(6)                       # back recline (top toward +Y)
SEAT_L=53.0                              # seat path length (waterfall front stays behind the casters)


def _variant(base,key):
    import bpy
    from interior_engine.materials.pbr import create
    name="Interior/"+key
    m=bpy.data.materials.get(name)
    if m is not None:return m,False
    m=create(base).copy();m.name=name
    return m,True


def _leather_grain():
    """Black PU leather with a fine grain carried by the normal map only (r7: the r5 pebble
    variant had a 5 mm, high-contrast colour noise that read as speckles; stock is flat)."""
    from interior_engine.materials.pbr import rgba
    m,fresh=_variant(MAIN,MAIN+"_fine_grain")
    if not fresh:return m
    nodes=list(m.node_tree.nodes)
    p=next(n for n in nodes if n.type=="BSDF_PRINCIPLED")
    # r12 (review: leather read as plain dark plastic): a soft satin PU leather - slightly
    # rougher, a gentle tonal mottle (no speckle) and a deeper fine grain in the normal map.
    p.inputs["Roughness"].default_value=.52;m.roughness=.52
    p.inputs["Sheen Weight"].default_value=.15
    tex=next((n for n in nodes if n.type=="TEX_NOISE"),None)
    if tex is not None:
        tex.inputs["Scale"].default_value=300;tex.inputs["Detail"].default_value=4
    ramp=next((n for n in nodes if n.type=="VALTORGB"),None)
    if ramp is not None:
        ramp.color_ramp.elements[0].color=rgba("#111316")
        ramp.color_ramp.elements[-1].color=rgba("#25282D")
    bump=next((n for n in nodes if n.type=="BUMP"),None)
    if bump is not None:
        bump.inputs["Strength"].default_value=.55;bump.inputs["Distance"].default_value=.0005
    return m


def _insert():
    """r12: charcoal woven centre panels (the stock fabric_ink read blue and bled past the
    bolsters); same woven graph, two close dark greys."""
    from interior_engine.catalog.items.tableware import material_variant
    return material_variant(INS,"gaming_chair_insert_charcoal",ramp=("#24272B","#3A3E44"))


def _skin(ob):
    """Swap the stock leather / insert slots of a mesh for the form-local variants."""
    for i,slot in enumerate(ob.material_slots):
        nm=slot.material.name if slot.material else ""
        if nm=="Interior/"+MAIN:ob.data.materials[i]=_leather_grain()
        elif nm=="Interior/"+INS:ob.data.materials[i]=_insert()
    return ob


def _quilt(x,l,pitch=9.0,sigma=.9):
    """Diamond quilting groove field (0..1) at lateral x / lengthwise l (cm)."""
    g=0.0
    for v in (x+l,x-l):
        f=(v/pitch)%1.0;dist=min(f,1-f)*pitch/math.sqrt(2)
        g=max(g,math.exp(-(dist/sigma)**2))
    return g


# ---------------------------------------------------------------- pure mesh builders
def _orient(V,F):
    vol=0.0
    for f in F:
        a=V[f[0]]
        for i in range(1,len(f)-1):
            b,c=V[f[i]],V[f[i+1]]
            vol+=(a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]))
    return F if vol>0 else [tuple(reversed(f)) for f in F]


def _trace(start,heading_deg,segs,step=1.0):
    """Planar (a=y, z) path: ("line",L) / ("arc",R,turn_deg; + = counter-clockwise)."""
    x,z=start;ang=math.radians(heading_deg);pts=[(x,z)]
    for seg in segs:
        if seg[0]=="line":
            n=max(1,int(math.ceil(seg[1]/step)))
            for _ in range(n):
                x+=seg[1]/n*math.cos(ang);z+=seg[1]/n*math.sin(ang);pts.append((x,z))
        else:
            R,turn=seg[1],math.radians(seg[2])
            n=max(2,int(math.ceil(abs(turn)*R/step)))
            for _ in range(n):
                a2=ang+turn/n;am=(ang+a2)/2;c=2*R*math.sin(abs(turn)/n/2)
                x+=c*math.cos(am);z+=c*math.sin(am);ang=a2;pts.append((x,z))
    return pts


def _frame(pts):
    cum=[0.0]
    for p,q in zip(pts,pts[1:]):cum.append(cum[-1]+math.hypot(q[0]-p[0],q[1]-p[1]))
    N=[]
    for k in range(len(pts)):
        p=pts[max(k-1,0)];q=pts[min(k+1,len(pts)-1)]
        ta,tz=q[0]-p[0],q[1]-p[1];l=math.hypot(ta,tz)
        N.append((tz/l,-ta/l))
    return cum,N


def _sweep_data(pts,us,half,front,back,front_mat,back_mat,wall_mat,shift=(0,0,0)):
    """Closed cushion swept along a (y,z) path; x=u*half(s). front/back(s,u) are offsets (>0)
    along +N/-N, N=(tz,-ty) of the path tangent. Returns world V (x,y,z), F, face mats."""
    cum,N=_frame(pts);S=cum[-1]
    m,n=len(pts),len(us);dx,dy,dz=shift
    V=[]
    for side,fn in ((1,front),(-1,back)):
        for k,(a,z) in enumerate(pts):
            s=cum[k]/S;hw=half(s);na,nz=N[k]
            for u in us:
                c=side*fn(s,u);V.append((u*hw+dx,a+na*c+dy,z+nz*c+dz))
    Fi=lambda k,j:k*n+j
    Bi=lambda k,j:m*n+k*n+j
    F=[];M=[]
    for k in range(m-1):
        sm=(cum[k]+cum[k+1])/2/S
        for j in range(n-1):
            um=(us[j]+us[j+1])/2
            fq=(Fi(k,j),Fi(k,j+1),Fi(k+1,j+1),Fi(k+1,j));bq=(Bi(k,j),Bi(k+1,j),Bi(k+1,j+1),Bi(k,j+1))
            if k in (0,m-2) and j in (0,n-2):
                # r9: the four corner quads of each sheet have three rim vertices in one plane and
                # one padded vertex. Left as quads, the exporter may cut off the flat rim triangle,
                # which faces straight out while its smooth normals follow the steep rim (dot ~0 ->
                # opposed corner normals after glTF re-import). Split them through the corner vertex.
                r=0 if (k==0)==(j==0) else 1
                for q,mt in ((fq,front_mat(sm,um)),(bq,back_mat(sm,um))):
                    q=q[r:]+q[:r]
                    F.append((q[0],q[1],q[2]));M.append(mt);F.append((q[0],q[2],q[3]));M.append(mt)
            else:
                F.append(fq);M.append(front_mat(sm,um))
                F.append(bq);M.append(back_mat(sm,um))
        F.append((Fi(k,0),Fi(k+1,0),Bi(k+1,0),Bi(k,0)));M.append(wall_mat)
        F.append((Fi(k,n-1),Bi(k,n-1),Bi(k+1,n-1),Fi(k+1,n-1)));M.append(wall_mat)
    for j in range(n-1):
        F.append((Fi(0,j),Bi(0,j),Bi(0,j+1),Fi(0,j+1)));M.append(wall_mat)
        F.append((Fi(m-1,j),Fi(m-1,j+1),Bi(m-1,j+1),Bi(m-1,j)));M.append(wall_mat)
    return V,_orient(V,F),M


def _knots(t,K):
    if t<=K[0][0]:return K[0][1]
    for (t0,v0),(t1,v1) in zip(K,K[1:]):
        if t<=t1:
            f=(t-t0)/(t1-t0);f=f*f*(3-2*f);return v0+(v1-v0)*f
    return K[-1][1]


def _ramp(x,a,b):
    t=min(1.0,max(0.0,(x-a)/(b-a)));return t*t*(3-2*t)


def _R(u):return max(0.0,1-abs(u)**10)**.5
def _E(s):return max(0.0,1-abs(2*s-1)**14)**.5
def _Rs(u):return max(0.0,1-abs(u)**4)**.5            # soft upholstered cross-section
def _Es(s):return max(0.0,1-abs(2*s-1)**8)**.5        # soft run-out at both ends
def _us(n):
    # r9: 75 % cosine + 25 % uniform spacing. Pure cosine spacing made the outermost columns
    # 0.005 cm slivers (hw*(1-cos(pi/n))) whose normals are numerically unstable.
    return [-(.75*math.cos(math.pi*j/n)+.25*(1-2*j/n)) for j in range(n+1)]


def _leather(key,ramp):
    """Satin PU leather variant (fine grain in the normal map) in a given colour pair."""
    from interior_engine.materials.pbr import rgba
    m,fresh=_variant(MAIN,key)
    if not fresh:return m
    nodes=list(m.node_tree.nodes)
    p=next(n for n in nodes if n.type=="BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value=.5;m.roughness=.5
    p.inputs["Sheen Weight"].default_value=.15
    tex=next((n for n in nodes if n.type=="TEX_NOISE"),None)
    if tex is not None:
        tex.inputs["Scale"].default_value=300;tex.inputs["Detail"].default_value=4
    ramp_n=next((n for n in nodes if n.type=="VALTORGB"),None)
    if ramp_n is not None:
        ramp_n.color_ramp.elements[0].color=rgba(ramp[0])
        ramp_n.color_ramp.elements[-1].color=rgba(ramp[1])
        m.diffuse_color=tuple((a+b)/2 for a,b in zip(rgba(ramp[0])[:3],rgba(ramp[1])[:3]))+(m.diffuse_color[3],)
    bump=next((n for n in nodes if n.type=="BUMP"),None)
    if bump is not None:
        bump.inputs["Strength"].default_value=.55;bump.inputs["Distance"].default_value=.0005
    return m


def _red():return _leather("gaming_chair_pu_red",("#5A0E14","#8E1C25"))
def _grey():return _leather("gaming_chair_pu_piping_grey",("#6C7077","#92969C"))


def _set(ob,mat):
    """Put a form-local material variant in every slot of a mesh / curve."""
    for i in range(len(ob.data.materials)):ob.data.materials[i]=mat
    return ob


def _band(P,us,X,Fr,Bk,fmat=None,wmat=0,post=None):
    """Closed cushion over a sub-path P=[(a,z,na,nz,s,t)]: x=X(s,t,u), front sheet at offset
    Fr(s,t,u) and rear sheet at Bk(s,t,u) (Fr>Bk) along the path normal. Same face layout as
    _sweep_data (split corner quads, side and end walls)."""
    m,n=len(P),len(us)
    V=[]
    for fn in (Fr,Bk):
        for (a,z,na,nz,s,t) in P:
            for u in us:
                c=fn(s,t,u);v=(X(s,t,u),a+na*c,z+nz*c)
                V.append(post(v,s) if post else v)
    Fi=lambda k,j:k*n+j
    Bi=lambda k,j:m*n+k*n+j
    F=[];M=[]
    for k in range(m-1):
        tm=(P[k][5]+P[k+1][5])/2
        for j in range(n-1):
            um=(us[j]+us[j+1])/2;fm=fmat(tm,um) if fmat else 0
            fq=(Fi(k,j),Fi(k,j+1),Fi(k+1,j+1),Fi(k+1,j));bq=(Bi(k,j),Bi(k+1,j),Bi(k+1,j+1),Bi(k,j+1))
            if k in (0,m-2) and j in (0,n-2):
                r=0 if (k==0)==(j==0) else 1
                for q,mt in ((fq,fm),(bq,wmat)):
                    q=q[r:]+q[:r]
                    F.append((q[0],q[1],q[2]));M.append(mt);F.append((q[0],q[2],q[3]));M.append(mt)
            else:
                F.append(fq);M.append(fm);F.append(bq);M.append(wmat)
        F.append((Fi(k,0),Fi(k+1,0),Bi(k+1,0),Bi(k,0)));M.append(wmat)
        F.append((Fi(k,n-1),Bi(k,n-1),Bi(k+1,n-1),Fi(k+1,n-1)));M.append(wmat)
    for j in range(n-1):
        F.append((Fi(0,j),Bi(0,j),Bi(0,j+1),Fi(0,j+1)));M.append(wmat)
        F.append((Fi(m-1,j),Fi(m-1,j+1),Bi(m-1,j+1),Bi(m-1,j)));M.append(wmat)
    return V,_orient(V,F),M


def _sub(pts,cum,N,s0,s1):
    S=cum[-1];idx=[k for k in range(len(pts)) if s0<=cum[k]/S<=s1]
    sa,sb=cum[idx[0]]/S,cum[idx[-1]]/S
    return [(pts[k][0],pts[k][1],N[k][0],N[k][1],cum[k]/S,(cum[k]/S-sa)/(sb-sa)) for k in idx]


def _Et(t):return max(0.0,1-abs(2*t-1)**6)**.5           # soft ends of a panel / bolster


def _rrect(w,d,r,n=5):
    pts=[]
    for cx,cy,a0 in ((w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)):
        for i in range(n+1):
            a=math.radians(a0+90*i/n);pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return pts


def _loft(o,part,cx,cy,secs,mat):
    """Tapered rounded-rectangle shroud: secs=[(z,w,d)] bottom..top, capped both ends."""
    rings=[[(cx+x,cy+y,z) for x,y in _rrect(w,dd,.35*min(w,dd))] for z,w,dd in secs]
    n=len(rings[0]);V=[v for r in rings for v in r];F=[]
    for i in range(len(rings)-1):
        for j in range(n):
            F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    for i,z in ((0,secs[0][0]),(len(rings)-1,secs[-1][0])):
        c=len(V);V.append((cx,cy,z))
        for j in range(n):F.append((c,i*n+(j+1)%n,i*n+j))
    F=_orient(V,F)
    ob=mesh_object(o,part,V,F,[mat],smooth=True)
    return ob


def _pillow_data(start,ydir,length,half_w,thick):
    """Rounded-rectangle pillow swept down the back from `start` (path coords); its flat rear
    lies on the start plane. Returns V,F,M and the perimeter piping loop."""
    pts=_trace(start,math.degrees(math.atan2(ydir[1],ydir[0])),[("line",length)],.6)
    half=lambda s:half_w*(.6+.4*max(0.0,1-abs(2*s-1)**5)**.5)
    dome=lambda s,u:max(0.0,1-abs(u)**4)**.5*max(0.0,1-abs(2*s-1)**4)**.5
    V,F,M=_sweep_data(pts,_us(24),half,lambda s,u:.5+thick*dome(s,u),lambda s,u:.4,
                      lambda s,u:0,lambda s,u:0,0)
    cum,N=_frame(pts);S=cum[-1]
    side=lambda sx,k:(sx*half(cum[k]/S),pts[k][0]+N[k][0]*.05,pts[k][1]+N[k][1]*.05)
    loop=[side(1,k) for k in range(len(pts))]+[side(-1,k) for k in reversed(range(len(pts)))]
    return V,F,M,loop+[loop[0]]


def generate(p):
    w,d,h=p["width"],p["depth"],p["height"]
    o=root("gaming_chair_office")
    # ---- base -----------------------------------------------------------------------
    R=min(w,d)/2-4.5
    hub_z=11.0
    cylinder(o,"base_hub",5.0,6,(0,0,hub_z),FR,vertices=48,bevel_mm=4)
    for j in range(5):
        a=-math.pi/2+j*2*math.pi/5
        cx,cy=math.cos(a),math.sin(a)
        L=R-3
        leg=cube(o,"star_leg_%d"%j,(L,5.0,3.6),(cx*(L/2+2),cy*(L/2+2),hub_z-1.2),FR,bevel_mm=8)
        leg.rotation_euler[2]=a
        tx,ty=cx*R,cy*R
        cylinder(o,"caster_stem_%d"%j,.9,1.6,(tx,ty,8.0),"stainless",vertices=16,bevel_mm=.5)
        hood=cube(o,"caster_hood_%d"%j,(5.4,4.6,2.6),(tx,ty,6.6),FR,bevel_mm=8)
        hood.rotation_euler[2]=a
        for s in (-1,1):   # twin wheels either side of the hood, axle across the leg direction
            wx,wy=tx-cy*s*1.9,ty+cx*s*1.9
            wh=cylinder(o,"caster_wheel_%d_%d"%(j,s),2.9,1.5,(wx,wy,2.9),"rubber_black",vertices=32,bevel_mm=4)
            wh.rotation_euler[0]=math.pi/2;wh.rotation_euler[2]=a   # axle perpendicular to the leg
    cylinder(o,"gas_lift_bellows",3.6,12,(0,0,hub_z+3+6),"rubber_black",vertices=32,bevel_mm=3)
    cylinder(o,"gas_lift_column",2.6,14,(0,0,hub_z+15+5),"stainless",vertices=32,bevel_mm=1)
    mech_z=hub_z+15+12
    tapered_leg(o,"mechanism_socket",11.0,6.4,5.0,(0,0,mech_z-4.3),FR,vertices=32)
    cube(o,"tilt_mechanism",(26,24,4),(0,-2,mech_z),FR,bevel_mm=12)
    cylinder(o,"tilt_tension_knob",2.2,3.0,(0,-11,mech_z-2.6),"rubber_black",vertices=32,bevel_mm=3)
    cube(o,"tilt_lever",(12,1.4,1.4),(w*.17+4,-8,mech_z-.5),FR,bevel_mm=4)
    kn=cylinder(o,"tilt_lever_grip",1.1,3.4,(w*.17+10.5,-8,mech_z-.5),"rubber_black",vertices=24,bevel_mm=2)
    kn.rotation_euler[1]=math.pi/2
    red,grey,blk=_red(),_grey(),_leather_grain()
    # ---- racing back (built first: it fixes the rear and the top) ----------------------
    # r14: a thin leather shell carries separate raised side bolsters that flare into shoulder
    # wings, a recessed red centre insert between them (piped, stitched, channel-tufted),
    # harness slots, and a strapped headrest pillow and lumbar pillow.
    zb0=mech_z+6
    Lb=(h-zb0)/math.cos(TH)
    head=math.degrees(math.atan2(-math.cos(TH),-math.sin(TH)))   # top -> bottom, forward-down
    top0=(Lb*math.sin(TH),zb0+Lb*math.cos(TH))
    bpath=_trace(top0,head,[("line",Lb)],.9)
    bcum,bN=_frame(bpath);bS=bcum[-1]
    HB=[(0,25.0),(.12,26.0),(.34,23.8),(.6,27.5),(.69,27.2),(.78,17.5),(.85,15.6),(.93,16.4),(1.0,15.5)]
    wk=min(1.0,(w/2-7.5)/28.0)
    def bhalf(s):
        sb=1-s
        top=_ramp(sb,.92,1.0);bot=_ramp(1-sb,.95,1.0)
        return wk*_knots(sb,HB)*(1-.8*top*top)**.5*(1-.5*bot*bot)**.5
    def bedge(sb):return .7+1.3*(1-_ramp(sb,.10,.35))
    def Fb(s,u):
        sb=1-s;lumbar=1.0*math.exp(-((sb-.24)/.1)**2)*(1-u*u)
        return bedge(sb)+(3.2+lumbar)*_Rs(u)*_Es(s)
    def bback(s,u):return bedge(1-s)+(3.0+2.0*(1-u*u))*_Rs(u)*_Es(s)
    def bow(sb):return 2.0*math.exp(-((sb-.2)/.16)**2)+3.0*_ramp(sb,.78,1.0)
    post=lambda v,s:(v[0],v[1]-bow(1-s),v[2])
    clampu=lambda x,hw:max(-1.0,min(1.0,x/hw))
    parts=[]            # (name, V, F, M, mats) in pre-shift coordinates
    tubes=[]            # (name, points, radius_mm, material)
    V,F,M=_sweep_data(bpath,_us(96),bhalf,Fb,bback,lambda s,u:0,lambda s,u:0,0)
    nb=len(_us(96));mb=len(bpath)
    V=[(x,y-bow(1-bcum[(i//nb)%mb]/bS),z) for i,(x,y,z) in enumerate(V)]
    parts.append(("contoured_back",V,F,M,blk))
    # side bolsters -> shoulder wings
    BW=5.8;HBo=[(0,4.5),(.1,6.5),(.45,7.0),(.6,7.5),(.68,5.5)]
    bsb=(.05,.68)
    xcb=lambda s:bhalf(s)-BW+.4
    def bol_fr(sx,s,t,u):
        x=sx*(xcb(s)+u*BW)
        return Fb(s,clampu(x,bhalf(s)))+.4+_knots(1-s,HBo)*_Rs(u)**.7*_Et(t)
    Pb=_sub(bpath,bcum,bN,1-bsb[1],1-bsb[0])
    for sx in (-1,1):
        V,F,M=_band(Pb,_us(22),lambda s,t,u,sx=sx:sx*(xcb(s)+u*BW),
                    lambda s,t,u,sx=sx:bol_fr(sx,s,t,u),
                    lambda s,t,u,sx=sx:.5*Fb(s,clampu(sx*(xcb(s)+u*BW),bhalf(s))),post=post)
        parts.append(("back_side_bolster_%d"%sx,V,F,M,blk))
        for ui,nm in ((-.6,"inner"),(.55,"outer")):         # red twin-needle stitch on the bolster
            tubes.append(("back_bolster_stitch_%s_%d"%(nm,sx),
                          [post((sx*(xcb(s)+ui*BW),a+na*bol_fr(sx,s,t,ui),z+nz*bol_fr(sx,s,t,ui)),s)
                           for (a,z,na,nz,s,t) in Pb if .04<t<.96],2.0,red))
    # recessed red centre insert, grey piping along the bolster seam, black channel tufting
    isb=(.07,.66)
    hib=lambda s:bhalf(s)-2*BW+1.1
    ins_fr=lambda s,t,u:Fb(s,clampu(u*hib(s),bhalf(s)))+.35+1.0*_Rs(u)*_Et(t)
    Pi=_sub(bpath,bcum,bN,1-isb[1],1-isb[0])
    V,F,M=_band(Pi,_us(40),lambda s,t,u:u*hib(s),ins_fr,
                lambda s,t,u:.5*Fb(s,clampu(u*hib(s),bhalf(s))),post=post)
    parts.append(("back_centre_insert",V,F,M,red))
    for sx in (-1,1):
        tubes.append(("back_piping_%d"%sx,[post((sx*(xcb(s)-BW+.1),a+na*(Fb(s,clampu(xcb(s)-BW,bhalf(s)))+.7),
                                                  z+nz*(Fb(s,clampu(xcb(s)-BW,bhalf(s)))+.7)),s)
                                            for (a,z,na,nz,s,t) in Pb if isb[0]<1-s<isb[1]],3.8,grey))
    for c,sbc in enumerate((.2,.32,.44,.56)):
        k=min(range(len(Pi)),key=lambda i:abs(1-Pi[i][4]-sbc));a,z,na,nz,s,t=Pi[k]
        us=[-.9+1.8*i/16 for i in range(17)]
        tubes.append(("back_channel_%d"%c,[post((u*hib(s),a+na*(ins_fr(s,t,u)-.05),z+nz*(ins_fr(s,t,u)-.05)),s) for u in us],2.2,blk))
    # pillows with straps
    def surf(s,x):
        best=Fb(s,clampu(x,bhalf(s)));sb=1-s
        for sx in (-1,1):
            u=(sx*x-xcb(s))/BW
            if abs(u)<=1 and bsb[0]<sb<bsb[1]:
                best=max(best,bol_fr(sx,s,(sb-bsb[0])/(bsb[1]-bsb[0]),u))
        return best
    for nm,sbc,ln,hw_p,th in (("headrest_pillow",.865,13.0,12.0,5.5),("lumbar_pillow",.255,17.0,12.5,6.5)):
        kc=min(range(mb),key=lambda i:abs(1-bcum[i]/bS-sbc));sc=bcum[kc]/bS
        a,z=bpath[kc];na,nz=bN[kc];oc=Fb(sc,0)-.6
        ydir=(-math.sin(TH),-math.cos(TH))
        st=(a+na*oc-ydir[0]*ln/2,z+nz*oc-ydir[1]*ln/2)
        V,F,M,loop=_pillow_data(st,ydir,ln,hw_p,th)
        bw_=bow(sbc)
        parts.append((nm,[(x,y-bw_,zz) for x,y,zz in V],F,M,blk))
        tubes.append((nm+"_piping",[(x,y-bw_,zz) for x,y,zz in loop],4.0,grey))
        bh=bhalf(sc)
        # r14 v2: the strap is a flat 3.2 cm band (0.36 cm thick) lying on the upholstery, not a cord
        fr=[(hw_p-2.5,oc+.6)]+[(x,surf(sc,x)+.15) for x in [hw_p+.6+(bh-.6-hw_p-.6)*i/6 for i in range(7)]]
        fr.append((bh+.25,0.0))
        rear=[(x,-bback(sc,clampu(x,bh))-.15) for x in [(bh-.6)*(1-2*i/14) for i in range(15)]]
        L=fr+rear+[(-x,off) for x,off in reversed(fr)]
        V=[];n=len(L);e,hw_b=.18,1.6
        for i,(x,off) in enumerate(L):
            tx=L[(i+1)%n][0]-L[i-1][0];to=L[(i+1)%n][1]-L[i-1][1];tl=math.hypot(tx,to)
            nx,no=-to/tl,tx/tl
            for ee,ww in ((e,hw_b),(e,-hw_b),(-e,-hw_b),(-e,hw_b)):
                xx,oo=x+nx*ee,off+no*ee
                V.append((xx,a+na*oo+ydir[0]*ww-bw_,z+nz*oo+ydir[1]*ww))
        F=[(i*4+c,i*4+(c+1)%4,((i+1)%n)*4+(c+1)%4,((i+1)%n)*4+c) for i in range(n) for c in range(4)]
        parts.append((nm+"_strap",V,_orient(V,F),[0]*len(F),blk))
    # shift so the rear is on +d/2 and the top exactly h
    ymax=max(max(v[1] for pt_ in parts for v in pt_[1]),max(pt[1]+r/10 for _,pts,r,_ in tubes for pt in pts))
    sy_=d/2-ymax;sz_=h-max(v[2] for v in parts[0][1])
    for nm,V,F,M,mt in parts:
        _set(mesh_object(o,nm,[(x,y+sy_,z+sz_) for x,y,z in V],F,[MAIN],face_mats=M,smooth=True),mt)
    for nm,pts,r,mt in tubes:
        _set(line(o,nm,[(x,y+sy_,z+sz_) for x,y,z in pts],r,MAIN),mt)
    def bpt(sb,u,off):
        s=1-sb;k=min(range(len(bcum)),key=lambda i:abs(bcum[i]/bS-s))
        a,z=bpath[k];na,nz=bN[k]
        return (u*bhalf(bcum[k]/bS),a+na*off+sy_-bow(sb),z+nz*off+sz_)
    Bt=bpt(0,0,0)
    # harness slots: charcoal bezel with a recessed black slot, above the insert
    for sx in (-1,1):
        sb=.70;u=sx*.3;f=Fb(1-sb,u)
        for nm,size,off,mt in (("harness_slot_bezel",(3.8,1.2,8.0),f+.1,SHELL),("harness_slot",(2.0,1.0,6.2),f+.12,"rubber_black")):
            x,y,z=bpt(sb,u,0)
            sl=cube(o,"%s_%d"%(nm,sx),size,(x,y-math.cos(TH)*off,z+math.sin(TH)*off),mt,bevel_mm=3)
            sl.rotation_euler[0]=-TH
    # ---- bucket seat: base cushion + raised side bolsters + recessed red insert ----------
    hw_s=min(27.0,w/2-8.5)
    zs=mech_z+2+1.5
    yr=Bt[1]-2.5
    Ls=SEAT_L;Rw,tw=9.0,75.0
    spath=_trace((yr,zs),180,[("line",Ls-Rw*math.radians(tw)),("arc",Rw,tw)],.9)
    scum,sN=_frame(spath)
    def shalf(s):return hw_s*(1-.05*_ramp(s,.72,1.0))
    def Fs(s,u):return .8+5.2*(1-.45*_ramp(s,.78,1.0))*_Rs(u)*_Es(s)
    V,F,M=_sweep_data(spath,_us(96),shalf,Fs,lambda s,u:1.5,lambda s,u:0,lambda s,u:1,1)
    sm=mesh_object(o,"bucket_seat",V,F,[MAIN,SHELL],face_mats=M,smooth=True)
    sm.data.materials[0]=blk
    BWs=6.5
    xcs=lambda s:shalf(s)-BWs+.4
    def sbol_fr(sx,s,t,u):
        x=sx*(xcs(s)+u*BWs)
        return Fs(s,clampu(x,shalf(s)))+.4+5.5*(1-.55*_ramp(s,.5,.9))*_Rs(u)**.7*_Et(t)
    Ps=_sub(spath,scum,sN,.03,.9)
    for sx in (-1,1):
        V,F,M=_band(Ps,_us(22),lambda s,t,u,sx=sx:sx*(xcs(s)+u*BWs),
                    lambda s,t,u,sx=sx:sbol_fr(sx,s,t,u),
                    lambda s,t,u,sx=sx:.5*Fs(s,clampu(sx*(xcs(s)+u*BWs),shalf(s))))
        _set(mesh_object(o,"seat_side_bolster_%d"%sx,V,F,[MAIN],face_mats=M,smooth=True),blk)
        for ui,nm in ((-.6,"inner"),(.55,"outer")):
            _set(line(o,"seat_bolster_stitch_%s_%d"%(nm,sx),
                      [(sx*(xcs(s)+ui*BWs),a+na*sbol_fr(sx,s,t,ui),z+nz*sbol_fr(sx,s,t,ui))
                       for (a,z,na,nz,s,t) in Ps if .04<t<.96],2.0,MAIN),red)
    his=lambda s:shalf(s)-2*BWs+1.1
    sins_fr=lambda s,t,u:Fs(s,clampu(u*his(s),shalf(s)))+.35+1.1*_Rs(u)*_Et(t)
    Psi=_sub(spath,scum,sN,.04,.95)
    V,F,M=_band(Psi,_us(40),lambda s,t,u:u*his(s),sins_fr,lambda s,t,u:.5*Fs(s,clampu(u*his(s),shalf(s))))
    _set(mesh_object(o,"seat_centre_insert",V,F,[MAIN],face_mats=M,smooth=True),red)
    for sx in (-1,1):
        _set(line(o,"seat_piping_%d"%sx,[(sx*(xcs(s)-BWs+.1),a+na*(Fs(s,clampu(xcs(s)-BWs,shalf(s)))+.7),
                                           z+nz*(Fs(s,clampu(xcs(s)-BWs,shalf(s)))+.7))
                                          for (a,z,na,nz,s,t) in Psi if .05<s<.9],3.8,MAIN),grey)
    for c,sc in enumerate((.2,.36,.52,.68)):
        k=min(range(len(Psi)),key=lambda i:abs(Psi[i][4]-sc));a,z,na,nz,s,t=Psi[k]
        us=[-.9+1.8*i/16 for i in range(17)]
        _set(line(o,"seat_channel_%d"%c,[(u*his(s),a+na*(sins_fr(s,t,u)-.05),z+nz*(sins_fr(s,t,u)-.05)) for u in us],2.2,MAIN),blk)
    seat_top=zs+8.0
    ymid=yr-Ls/2
    plate_z=zs-1.5-.7+.4
    cube(o,"under_seat_plate",(2*(hw_s-1),38,1.4),(0,ymid+2,plate_z),FR,bevel_mm=4)
    bx=hw_s-1+.8
    for sx in (-1,1):
        y0=yr-24;y1=Bt[1]+1.5
        cube(o,"recline_bracket_arm_%d"%sx,(1.6,y1-y0,4),(sx*bx,(y0+y1)/2,zs-1),FR,bevel_mm=4)
        _,uy,uz=bpt(.08,0,0)
        up=cube(o,"recline_bracket_upright_%d"%sx,(1.6,3.8,20),(sx*bx,uy,uz-1.0),FR,bevel_mm=4)
        up.rotation_euler[0]=-TH
        cv=cylinder(o,"recline_pivot_cover_%d"%sx,4.2,1.8,(sx*(bx+1.7),Bt[1],zs+.5),FR,vertices=48,bevel_mm=5)
        cv.rotation_euler[1]=math.pi/2
    cube(o,"recline_lever",(1.2,14,2),(bx+2.4,Bt[1]-8,zs-.5),"rubber_black",bevel_mm=4)
    # ---- 4D armrests ----------------------------------------------------------------
    # r14: steel bar under the seat -> one tapered charcoal shroud (wide at the foot, slimmer
    # at the top) hiding the height column, height button, pad carrier and a shaped padded
    # top (wider middle, rounded ends, domed) with red edge stitching.
    ax=w/2-5.0;ya=-2.0
    pad_base=seat_top+18.5
    under=plate_z-.7
    for sx in (-1,1):
        x0,x1=sx*9.0,sx*(ax+1.6)
        bar_t=1.6;bar_c=under-bar_t/2+.2
        cube(o,"arm_bracket_bar_%d"%sx,(abs(x1-x0),6.0,bar_t),((x0+x1)/2,ya,bar_c),FR,bevel_mm=3)
        zb=bar_c-bar_t/2-.4;zt=pad_base-2.1+.2;zm=(zb+zt)/2
        _loft(o,"arm_upright_cover_%d"%sx,sx*ax,ya,[(zb,5.0,7.4),(zm,4.5,6.2),(zt,3.9,5.2)],SHELL)
        cube(o,"arm_adjust_button_%d"%sx,(2.2,1.2,1.3),(sx*ax,ya-2.6-.3,zt-3.2),"rubber_black",bevel_mm=3)
        cube(o,"arm_pad_carrier_%d"%sx,(7.5,17,1.6),(sx*ax,ya,pad_base-1.3),FR,bevel_mm=5)
        apath=_trace((ya+13.5,pad_base),180,[("line",27)],1.0)
        ahalf=lambda s:5.0*min(1.0,1.04*(.62+.38*max(0.0,1-abs(2*s-1)**3)**.5))
        afr=lambda s,u:1.0+2.5*_Rs(u)**.8*_Es(s)
        V,F,M=_sweep_data(apath,_us(16),ahalf,afr,lambda s,u:1.0,lambda s,u:0,lambda s,u:0,0,shift=(sx*ax,0,0))
        _set(mesh_object(o,"arm_pad_%d"%sx,V,F,[MAIN],face_mats=M,smooth=True),blk)
        acum,aN=_frame(apath);aS=acum[-1]
        for ui in (-.72,.72):
            _set(line(o,"arm_pad_stitch_%d_%d"%(sx,int(ui>0)),
                      [(sx*ax+ui*ahalf(acum[k]/aS),apath[k][0]+aN[k][0]*afr(acum[k]/aS,ui),apath[k][1]+aN[k][1]*afr(acum[k]/aS,ui))
                       for k in range(len(apath)) if .1<acum[k]/aS<.9],1.8,MAIN),red)
    set_dynamic(o,component_rules={"topology":"racing-style gaming chair: five-star base with twin-wheel casters, gas lift in a tapered socket, bucket seat with raised side bolsters and a recessed red centre insert that follows the cushion and waterfall, racing back with raised side bolsters flaring into shoulder wings, a recessed red centre insert with grey piping, red twin stitching and channel tufting, harness slots, strapped headrest and lumbar pillows with piping, side recline brackets, 4D armrests with tapered shrouds and shaped padded tops",
                                   "material_slots":{"upholstery":MAIN,"insert":INS,"shell":SHELL,"frame":FR,"casters":"rubber_black"}},
                support_surfaces=[])
    return o



def install(register):
    w,d,h=71,73,132
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    yf=round(min(w,d)/2-4.5+2.9,3)                 # front caster wheel reach (star radius + wheel)
    metadata={"bbox_cm":{"min":[-w/2,-yf,0],"max":[w/2,d/2,h],"size":[w,round(d/2+yf,3),h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for gaming_chair/office; reference asset only, no safety certification."}
    register("gaming_chair","office",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
