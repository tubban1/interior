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
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_101_110 as base
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items._casework import set_dynamic

MAIN="leather_black";INS="wool_knit_charcoal";FR="metal_dark";SHELL="vinyl_charcoal"
TH=math.radians(6)                       # back recline (top toward +Y)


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
            F.append((Fi(k,j),Fi(k,j+1),Fi(k+1,j+1),Fi(k+1,j)));M.append(front_mat(sm,um))
            F.append((Bi(k,j),Bi(k+1,j),Bi(k+1,j+1),Bi(k,j+1)));M.append(back_mat(sm,um))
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
def _us(n):return [-math.cos(math.pi*j/n) for j in range(n+1)]


def _pillow(o,part,center,y_dir,length,half_w,thick,mat):
    """Domed contoured pillow whose flat rear lies on the plane through `center` (y,z) with the
    long axis along the back direction y_dir=(dy,dz) (pointing down the back)."""
    (cy,cz),(ty,tz)=center,y_dir
    start=(cy-ty*length/2,cz-tz*length/2)
    pts=_trace(start,math.degrees(math.atan2(tz,ty)),[("line",length)],1.0)
    V,F,M=_sweep_data(pts,_us(20),lambda s:half_w,lambda s,u:1.0+thick*_R(u)*_E(s),
                      lambda s,u:.5,lambda s,u:0,lambda s,u:0,0)
    return mesh_object(o,part,V,F,[mat],face_mats=M,smooth=True)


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
    cube(o,"tilt_mechanism",(26,24,4),(0,-2,mech_z),FR,bevel_mm=4)
    cube(o,"tilt_lever",(12,1.4,1.4),(w*.17+4,-8,mech_z-.5),FR,bevel_mm=4)
    # ---- contoured reclined back (built first: it fixes the rear and the top) ----------
    zb0=mech_z+6                                  # back bottom on its path line
    Lb=(h-zb0)/math.cos(TH)
    head=math.degrees(math.atan2(-math.cos(TH),-math.sin(TH)))   # top -> bottom, forward-down
    top0=(Lb*math.sin(TH),zb0+Lb*math.cos(TH))
    bpath=_trace(top0,head,[("line",Lb)],1.2)
    HB=[(0,26.6),(.30,26.0),(.55,27.5),(.68,27.0),(.76,17.0),(.82,15.5),(.90,16.5),(1.0,15.0)]
    WG=[(0,8.0),(.52,8.0),(.66,6.5),(.73,6.0),(.79,2.0),(.86,2.0),(.92,3.5),(1.0,3.5)]
    def bhalf(s):return _knots(1-s,HB)
    def bfront(s,u):
        sb=1-s;au=abs(u)
        lumbar=1.8*math.exp(-((sb-.2)/.1)**2)*(1-u*u)
        wing=_knots(sb,WG)*_ramp(au,.5,.88)
        return 1.0+(6.0+lumbar+wing)*_R(u)*_E(s)
    def bback(s,u):return 2.0+2.0*(1-u*u)*_E(s)
    def bfmat(s,u):
        sb=1-s;au=abs(u)
        return 1 if ((au<.5 and .05<sb<.70) or (au<.42 and .86<sb<.97)) else 0
    def bbmat(s,u):
        sb=1-s
        return 1 if (abs(u)<.55 and .14<sb<.68) else 0
    bus=_us(32)
    V,F,M=_sweep_data(bpath,bus,bhalf,bfront,bback,bfmat,bbmat,0)
    sy_=d/2-max(v[1] for v in V);sz_=h-max(v[2] for v in V)   # rear on +d/2, top exactly h
    V=[(x,y+sy_,z+sz_) for x,y,z in V]
    mesh_object(o,"contoured_back",V,F,[MAIN,INS],face_mats=M,smooth=True)
    bcum,bN=_frame(bpath);bS=bcum[-1]
    def bpt(sb,u,off):
        """World point on the back: fraction sb from the bottom, lateral u, offset off (+front)."""
        s=1-sb;k=min(range(len(bcum)),key=lambda i:abs(bcum[i]/bS-s))
        a,z=bpath[k];na,nz=bN[k]
        return (u*bhalf(bcum[k]/bS),a+na*off+sy_,z+nz*off+sz_)
    def bfront_sb(sb,u):return bfront(1-sb,u)
    ydir=(-math.sin(TH),-math.cos(TH))           # down the back
    Bt=bpt(0,0,0)                                 # bottom of the back path line
    # harness slots, neck + lumbar pillows sunk into the back surface
    for sx in (-1,1):
        x,y,z=bpt(.715,sx*.3,0)
        c=bfront_sb(.715,sx*.3)-.25
        sl=cube(o,"harness_slot_%d"%sx,(2.8,.8,7),(x,y-math.cos(TH)*c,z+math.sin(TH)*c),"rubber_black",bevel_mm=2)
        sl.rotation_euler[0]=-TH
    for name,sb,ln,hw,tk in (("neck_pillow",.80,12,12,5.0),("lumbar_pillow",.21,15,15,5.5)):
        off=bfront_sb(sb,0)-1.7
        _,y,z=bpt(sb,0,off)
        _pillow(o,name,(y,z),ydir,ln,hw,tk,MAIN)
    # ---- contoured bucket seat ------------------------------------------------------
    hw_s=min(27.0,w/2-8.5)
    zs=mech_z+2+1.5                               # seat shell line (underside 1.5 below)
    yr=Bt[1]-2.5                                  # seat rear runs under the back's lower front
    Ls=50.0;Rw,tw=7.0,55.0
    spath=_trace((yr,zs),180,[("line",Ls-Rw*math.radians(tw)),("arc",Rw,tw)],1.2)
    def sfront(s,u):
        bol=6.0*_ramp(abs(u),.55,.92)
        return 1.0+(7.0+bol)*_R(u)*_E(s)
    V,F,M=_sweep_data(spath,_us(32),lambda s:hw_s,sfront,lambda s,u:1.5,
                      lambda s,u:1 if abs(u)<.55 else 0,lambda s,u:2,2)
    mesh_object(o,"bucket_seat",V,F,[MAIN,INS,SHELL],face_mats=M,smooth=True)
    seat_top=zs+8.0
    ymid=yr-Ls/2
    # under-seat plate on the mechanism; side recline brackets to the back
    plate_z=zs-1.5-.7+.4
    cube(o,"under_seat_plate",(2*(hw_s-1),38,1.4),(0,ymid+2,plate_z),FR,bevel_mm=4)
    bx=hw_s-1+.8
    for sx in (-1,1):
        y0=yr-24;y1=Bt[1]+1.5
        cube(o,"recline_bracket_arm_%d"%sx,(1.6,y1-y0,4),(sx*bx,(y0+y1)/2,zs-1),FR,bevel_mm=4)
        _,uy,uz=bpt(.10,0,0)
        up=cube(o,"recline_bracket_upright_%d"%sx,(1.6,4.5,26),(sx*bx,uy,uz-1.5),FR,bevel_mm=4)
        up.rotation_euler[0]=-TH
        cv=cylinder(o,"recline_pivot_cover_%d"%sx,4.2,1.8,(sx*(bx+1.7),Bt[1],zs+.5),FR,vertices=48,bevel_mm=5)
        cv.rotation_euler[1]=math.pi/2
    cube(o,"recline_lever",(1.2,14,2),(bx+2.4,Bt[1]-8,zs-.5),"rubber_black",bevel_mm=4)
    # ---- 4D armrests ----------------------------------------------------------------
    ax=w/2-5.0;ya=-2.0
    pad_base=seat_top+18.5
    under=plate_z-.7
    for sx in (-1,1):
        cube(o,"arm_bracket_%d"%sx,(ax+2.2-20,7,2.5),(sx*(20+(ax+2.2-20)/2),ya,under-1.25),FR,bevel_mm=5)
        post_h=pad_base-.5-(under-2.5)
        cube(o,"arm_post_%d"%sx,(4.4,7,post_h),(sx*ax,ya,under-2.5+post_h/2),FR,bevel_mm=8)
        cube(o,"arm_adjust_sleeve_%d"%sx,(5.2,8,13),(sx*ax,ya,pad_base-1-6.5),"rubber_black",bevel_mm=10)
        cube(o,"arm_adjust_button_%d"%sx,(1.2,2.4,1.4),(sx*(ax+2.9),ya-1.5,pad_base-9),"rubber_black",bevel_mm=3)
        apath=_trace((ya+13.5,pad_base),180,[("line",27)],1.0)
        V,F,M=_sweep_data(apath,_us(16),lambda s:5.0,lambda s,u:1.0+2.6*_R(u)*_E(s),
                          lambda s,u:1.0,lambda s,u:0,lambda s,u:0,0,shift=(sx*ax,0,0))
        mesh_object(o,"arm_pad_%d"%sx,V,F,[MAIN],face_mats=M,smooth=True)
    set_dynamic(o,component_rules={"topology":"racing-style gaming chair: five-star base with twin-wheel casters, gas lift, contoured bucket seat with bolsters and waterfall front, one-piece contoured winged back with integrated headrest and harness slots, sunk neck and lumbar pillows, side recline brackets, 4D armrests with domed pads",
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
