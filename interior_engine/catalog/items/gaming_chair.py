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
        ramp.color_ramp.elements[0].color=rgba("#17191C")
        ramp.color_ramp.elements[-1].color=rgba("#2D3136")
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


def _pillow(o,part,center,y_dir,length,half_w,thick,mat):
    """Soft oval pillow (rounded outline, domed front) whose flat rear lies on the plane through
    `center` (y,z) with the long axis along the back direction y_dir=(dy,dz) (down the back)."""
    (cy,cz),(ty,tz)=center,y_dir
    start=(cy-ty*length/2,cz-tz*length/2)
    pts=_trace(start,math.degrees(math.atan2(tz,ty)),[("line",length)],.6)
    half=lambda s:half_w*(.45+.55*max(0.0,1-abs(2*s-1)**4)**.5)
    dome=lambda s,u:max(0.0,1-abs(u)**3)**.6*max(0.0,1-abs(2*s-1)**3)**.6
    V,F,M=_sweep_data(pts,_us(24),half,lambda s,u:.5+thick*dome(s,u),
                      lambda s,u:.4,lambda s,u:0,lambda s,u:0,0)
    return _skin(mesh_object(o,part,V,F,[mat],face_mats=M,smooth=True))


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
    # ---- contoured reclined back (built first: it fixes the rear and the top) ----------
    zb0=mech_z+6                                  # back bottom on its path line
    Lb=(h-zb0)/math.cos(TH)
    head=math.degrees(math.atan2(-math.cos(TH),-math.sin(TH)))   # top -> bottom, forward-down
    top0=(Lb*math.sin(TH),zb0+Lb*math.cos(TH))
    bpath=_trace(top0,head,[("line",Lb)],.9)
    # r7 sculpted racing shell. Half width up the back: hips, waist, flared shoulder wings, then
    # one S-curve into the headrest; the top (and the hidden bottom) corners are rounded.
    HB=[(0,26.3),(.14,26.3),(.34,24.5),(.64,28.0),(.86,18.5),(1.0,15.5)]
    WG=[(0,5.0),(.2,8.5),(.5,8.0),(.66,6.0),(.84,3.0),(1.0,2.0)]     # forward bolster depth
    wk=min(1.0,(w/2-7.5)/28.0)                                        # narrower chairs: narrower shell
    def bhalf(s):
        sb=1-s
        top=_ramp(sb,.92,1.0);bot=_ramp(1-sb,.95,1.0)
        return wk*_knots(sb,HB)*(1-.8*top*top)**.5*(1-.5*bot*bot)**.5
    def bedge(sb):return .7+1.3*(1-_ramp(sb,.10,.35))                # rolled edge, deeper at the hips
    def bfront(s,u):
        sb=1-s;au=abs(u)
        lumbar=1.5*math.exp(-((sb-.2)/.1)**2)*(1-u*u)
        wing=_knots(sb,WG)*_ramp(au,.45,.9)
        # r12: no quilting grooves in the geometry (they read as lumps and dents)
        return bedge(sb)+(5.5+lumbar+wing)*_Rs(u)*_Es(s)
    def bback(s,u):
        return bedge(1-s)+(3.0+2.0*(1-u*u))*_Rs(u)*_Es(s)             # plain convex leather shell
    def bow(sb):                                                       # side-view contour (cm, forward)
        return 2.0*math.exp(-((sb-.2)/.16)**2)+3.0*_ramp(sb,.78,1.0)
    def bfmat(s,u):
        sb=1-s
        return 1 if (abs(u)<.34 and .1<sb<.66) else 0     # r12: insert stays inside the bolsters
    bus=_us(96)
    V,F,M=_sweep_data(bpath,bus,bhalf,bfront,bback,bfmat,lambda s,u:0,0)
    bcum,bN=_frame(bpath);bS=bcum[-1]
    nb=len(bus);mb=len(bpath)
    V=[(x,y-bow(1-bcum[(i//nb)%mb]/bS),z) for i,(x,y,z) in enumerate(V)]
    sy_=d/2-max(v[1] for v in V);sz_=h-max(v[2] for v in V)   # rear on +d/2, top exactly h
    V=[(x,y+sy_,z+sz_) for x,y,z in V]
    _skin(mesh_object(o,"contoured_back",V,F,[MAIN,INS],face_mats=M,smooth=True))
    def bpt(sb,u,off):
        """World point on the back: fraction sb from the bottom, lateral u, offset off (+front)."""
        s=1-sb;k=min(range(len(bcum)),key=lambda i:abs(bcum[i]/bS-s))
        a,z=bpath[k];na,nz=bN[k]
        return (u*bhalf(bcum[k]/bS),a+na*off+sy_-bow(sb),z+nz*off+sz_)
    def bfront_sb(sb,u):return bfront(1-sb,u)
    ydir=(-math.sin(TH),-math.cos(TH))           # down the back
    Bt=bpt(0,0,0)                                 # bottom of the back path line
    # harness slots, neck + lumbar pillows sunk into the back surface
    for sx in (-1,1):
        x,y,z=bpt(.715,sx*.3,0)
        c=bfront_sb(.715,sx*.3)-.25
        sl=cube(o,"harness_slot_%d"%sx,(2.8,.8,7),(x,y-math.cos(TH)*c,z+math.sin(TH)*c),"rubber_black",bevel_mm=2)
        sl.rotation_euler[0]=-TH
    # r12: the loose neck / lumbar pillows are gone (they read as blobs); the back's own lumbar
    # contour and integrated headrest carry the shape.
    # ---- contoured bucket seat ------------------------------------------------------
    hw_s=min(27.0,w/2-8.5)
    zs=mech_z+2+1.5                               # seat shell line (underside 1.5 below)
    yr=Bt[1]-2.5                                  # seat rear runs under the back's lower front
    Ls=SEAT_L;Rw,tw=9.0,75.0                      # r7: long soft waterfall
    spath=_trace((yr,zs),180,[("line",Ls-Rw*math.radians(tw)),("arc",Rw,tw)],.9)
    def shalf(s):return hw_s*(1-.05*_ramp(s,.72,1.0))
    def sfront(s,u):
        au=abs(u)
        bol=5.0*_ramp(au,.6,.93)*(1-.55*_ramp(s,.55,.95))                  # crowned, fading forward
        pad=7.0*(1-.5*_ramp(s,.78,1.0))                                     # padding thins over the roll
        return .8+(pad+bol)*_Rs(u)*_Es(s)
    V,F,M=_sweep_data(spath,_us(96),shalf,sfront,lambda s,u:1.5,
                      lambda s,u:1 if (abs(u)<.4 and .1<s<.7) else 0,lambda s,u:2,2)
    _skin(mesh_object(o,"bucket_seat",V,F,[MAIN,INS,SHELL],face_mats=M,smooth=True))
    seat_top=zs+8.0
    ymid=yr-Ls/2
    # under-seat plate on the mechanism; side recline brackets to the back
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
    ax=w/2-5.0;ya=-2.0
    pad_base=seat_top+18.5
    under=plate_z-.7
    tz=under-1.5;rb=4.0                           # support tube centre height, bend radius
    for sx in (-1,1):
        # r12 (review: thin tube bracket floating under the seat): a conventional armrest
        # bracket - a broad flat steel bar (6 x 1.6 cm) bolted flat under the seat plate and the
        # tilt mechanism, a rectangular steel upright rising from its outer end, a black height-
        # adjust cover over the upper half with a button, and the pad carrier on top.
        x0,x1=sx*9.0,sx*(ax+1.6)
        bar_t=1.6;bar_c=under-bar_t/2+.2              # top .2 cm into the seat plate
        cube(o,"arm_bracket_bar_%d"%sx,(abs(x1-x0),6.0,bar_t),((x0+x1)/2,ya,bar_c),FR,bevel_mm=3)
        zb=bar_c-bar_t/2;zt=pad_base-2.1+.2           # upright: bar bottom .. into the carrier
        zm=seat_top-1.0                               # cover starts a little below the seat top
        cube(o,"arm_upright_%d"%sx,(3.2,5.0,zm+.5-zb),(sx*ax,ya,(zb+zm+.5)/2),FR,bevel_mm=3)
        cube(o,"arm_adjust_cover_%d"%sx,(4.4,6.4,zt-zm),(sx*ax,ya,(zm+zt)/2),"rubber_black",bevel_mm=6)
        cube(o,"arm_adjust_button_%d"%sx,(1.0,2.4,1.4),(sx*(ax+2.6),ya+1.0,zt-4.5),"rubber_black",bevel_mm=3)
        cube(o,"arm_pad_carrier_%d"%sx,(7.5,17,1.6),(sx*ax,ya,pad_base-1.3),FR,bevel_mm=5)
        apath=_trace((ya+13.5,pad_base),180,[("line",27)],1.0)
        V,F,M=_sweep_data(apath,_us(16),lambda s:5.0,lambda s,u:1.0+2.6*_R(u)*_E(s),
                          lambda s,u:1.0,lambda s,u:0,lambda s,u:0,0,shift=(sx*ax,0,0))
        _skin(mesh_object(o,"arm_pad_%d"%sx,V,F,[MAIN],face_mats=M,smooth=True))
    set_dynamic(o,component_rules={"topology":"racing-style gaming chair: five-star base with twin-wheel casters, gas lift in a tapered socket, contoured bucket seat with crowned bolsters, a quilted woven centre panel and a long waterfall front, one-piece sculpted racing-shell back with torso bolsters, shoulder wings and a tapered integrated headrest, quilted woven centre panel and harness slots, oval neck and lumbar pillows, side recline brackets, 4D armrests on bent tube supports with adjuster sleeves and domed pads",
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
