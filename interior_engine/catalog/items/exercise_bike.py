"""Independent S1 parametric form exercise_bike/recumbent, Windows slots 111-120.

2026-11-17 repair round 3 (review: oak disc + flat cover read as a wooden wheel prop; pedals
were small blocks floating beside it on tiny cranks; mast/console/handlebar looked flimsy; seat
and back were two slabs on thin struts; side handles were stubs hanging in air). Now one
connected recumbent frame (bike runs along X, rider faces +X):
- stabilisers whose rubber end caps are the feet, main beam welded onto both, aluminium seat
  rail on the beam with a sliding seat carriage and pop-pin;
- ONE moulded, contoured recumbent seat: pan and reclined backrest are a single swept cushion
  (waterfall front, raised side bolsters, lumbar bulge, mesh-fabric back insert) on a moulded
  charcoal shell, carried by a seat post + mounting plate and a box-section back strut;
- a teardrop flywheel housing (convex hull of the flywheel and the beam joint, extruded with
  large rounded edges) in charcoal moulded plastic, with finish-coloured side panels and hub
  caps; it swallows the beam end, the front leg and the console mast base;
- visible crank bosses, 3.6 cm crank arms, spindles into recumbent pedals (platform, rubber
  tread, heel cup and toe strap cage);
- a box-section console mast with a base boot, a tilted console with display, a U handlebar
  tube with rounded bends and foam grips clamped to the mast;
- side grab handles bent out of the seat mounting plate (rounded tube bends, foam grips).
Everything touches its neighbour; all in cm, deterministic.

2026-11-17 repair round 7 (review: the one-piece bucket read as a plastic chair floating on a
short post with a thin back strut; the flywheel housing was oversized with tiny, ambiguous
pedals; the handlebar was a thin loop stuck on near the console). Simplified to what a real
recumbent bike is made of:
- a real recumbent seat: a wide, separate padded seat cushion (pear-shaped, soft roll front) and
  a separate tall reclined backrest pad (lumbar swell, side wings, channel seams, rounded top),
  each on its own moulded base;
- a welded steel seat frame that visibly carries them: long carriage on the rail, a stout
  column and a rear brace under a seat base plate, a box-section back upright rising behind the
  backrest with a wide mounting plate; hip-height side handles with foam grips come out of the
  base plate;
- a compact teardrop drive housing (33 cm) with a teardrop finish inset; 17 cm cranks now swing
  clear of it and carry large, near-level platform pedals (ribbed tread, heel lip, strap arch);
- a bull-horn front handlebar through a clamp block at mid-mast (crossbar, ends turned toward
  the rider, foam grips), well below the console; resistance knob lower on the mast.
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_111_120 as base
from interior_engine.catalog.items.lamp import rod
from interior_engine.catalog.items._decor import mesh_object,add_sweep
from interior_engine.catalog.items._casework import set_dynamic

FR="metal_dark";SHELL="vinyl_charcoal";UPH="leather_black"


def _beam(o,n,a,b,sec,mat,bevel=3):
    """Rectangular tube from a to b (in the XZ plane), sec=(across Y, across the other axis)."""
    a=Vector(a);b=Vector(b);v=b-a
    ob=cube(o,n,(sec[1],sec[0],v.length),tuple((a+b)/2),mat,bevel_mm=bevel)
    ob.rotation_euler[1]=math.atan2(v.x,v.z)           # tilt local Z toward +/-X
    return ob


def _cyl_y(o,n,r,length,c,mat,verts=48,bevel=1.5):
    ob=cylinder(o,n,r,length,c,mat,vertices=verts,bevel_mm=bevel)
    ob.rotation_euler[0]=math.pi/2
    return ob


# ---------------------------------------------------------------- pure mesh builders
def _orient(V,F):
    """Make a closed, consistently wound mesh face outward (positive signed volume)."""
    vol=0.0
    for f in F:
        a=V[f[0]]
        for i in range(1,len(f)-1):
            b,c=V[f[i]],V[f[i+1]]
            vol+=(a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]))
    return F if vol>0 else [tuple(reversed(f)) for f in F]


def _trace(start,heading_deg,segs,step=1.0):
    """Planar (a,z) path: ("line",L) / ("arc",R,turn_deg; + = counter-clockwise)."""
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
    """Arc length, unit tangent and the normal N=(tz,-ta) (left of a path heading -a = up)."""
    cum=[0.0]
    for p,q in zip(pts,pts[1:]):cum.append(cum[-1]+math.hypot(q[0]-p[0],q[1]-p[1]))
    N=[]
    for k in range(len(pts)):
        p=pts[max(k-1,0)];q=pts[min(k+1,len(pts)-1)]
        ta,tz=q[0]-p[0],q[1]-p[1];l=math.hypot(ta,tz)
        N.append((tz/l,-ta/l))
    return cum,N


def _sweep_data(pts,us,half,front,back,front_mat,back_mat=1):
    """Closed upholstered body swept along the (a,z) path, lateral axis b=u*half(s).
    front(s,u)/back(s,u): offsets (cm, >0) along +N / -N. Returns V (a,b,z), F, face mats."""
    cum,N=_frame(pts);S=cum[-1]
    m,n=len(pts),len(us)
    V=[]
    for k,(a,z) in enumerate(pts):
        s=cum[k]/S;hw=half(s);na,nz=N[k]
        for u in us:
            c=front(s,u);V.append((a+na*c,u*hw,z+nz*c))
    for k,(a,z) in enumerate(pts):
        s=cum[k]/S;hw=half(s);na,nz=N[k]
        for u in us:
            c=back(s,u);V.append((a-na*c,u*hw,z-nz*c))
    Fi=lambda k,j:k*n+j
    Bi=lambda k,j:m*n+k*n+j
    F=[];M=[]
    for k in range(m-1):
        sm=(cum[k]+cum[k+1])/2/S
        for j in range(n-1):
            F.append((Fi(k,j),Fi(k,j+1),Fi(k+1,j+1),Fi(k+1,j)));M.append(front_mat(sm,(us[j]+us[j+1])/2))
            F.append((Bi(k,j),Bi(k+1,j),Bi(k+1,j+1),Bi(k,j+1)));M.append(back_mat)
        F.append((Fi(k,0),Fi(k+1,0),Bi(k+1,0),Bi(k,0)));M.append(back_mat)
        F.append((Fi(k,n-1),Bi(k,n-1),Bi(k+1,n-1),Fi(k+1,n-1)));M.append(back_mat)
    for j in range(n-1):
        F.append((Fi(0,j),Bi(0,j),Bi(0,j+1),Fi(0,j+1)));M.append(back_mat)
        F.append((Fi(m-1,j),Fi(m-1,j+1),Bi(m-1,j+1),Bi(m-1,j)));M.append(back_mat)
    return V,_orient(V,F),M


def _extrude_data(outline,y0,y1):
    """Closed prism from a convex (x,z) outline between y0 and y1 (fan caps from the centroid)."""
    n=len(outline);cx=sum(p[0] for p in outline)/n;cz=sum(p[1] for p in outline)/n
    V=[(x,y0,z) for x,z in outline]+[(x,y1,z) for x,z in outline]+[(cx,y0,cz),(cx,y1,cz)]
    F=[]
    for k in range(n):
        k2=(k+1)%n
        F.append((k,k2,n+k2,n+k))
        F.append((2*n,k2,k))
        F.append((2*n+1,n+k,n+k2))
    return V,_orient(V,F)


def _hull(circles,seg=48):
    """Convex hull (counter-clockwise) of sampled circles [(x,z,r),...]."""
    P=sorted({(round(x+r*math.cos(2*math.pi*k/seg),6),round(z+r*math.sin(2*math.pi*k/seg),6))
              for x,z,r in circles for k in range(seg)})
    def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[];hi=[]
    for p in P:
        while len(lo)>=2 and cross(lo[-2],lo[-1],p)<=1e-9:lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(hi)>=2 and cross(hi[-2],hi[-1],p)<=1e-9:hi.pop()
        hi.append(p)
    return lo[:-1]+hi[:-1]


def _fillet(pts,r,steps=6):
    """Round the interior corners of a 3D polyline with quadratic fillets of radius ~r."""
    out=[pts[0]]
    for i in range(1,len(pts)-1):
        A,P,B=Vector(pts[i-1]),Vector(pts[i]),Vector(pts[i+1])
        da,db=(A-P),(B-P);la,lb=da.length,db.length
        rr=min(r,la/2.1,lb/2.1);p1=P+da/la*rr;p2=P+db/lb*rr
        for k in range(steps+1):
            t=k/steps;q=p1*(1-t)**2+P*(2*(1-t)*t)+p2*(t*t)
            out.append((q.x,q.y,q.z))
    out.append(pts[-1])
    return out


def _tube(o,part,pts,radius,mat,fillet=4.0):
    V=[];F=[];FM=[];path=_fillet(pts,fillet)
    add_sweep(V,F,FM,0,path,[radius]*len(path),sides=16,cap=True)
    return mesh_object(o,part,V,F,[mat],face_mats=FM,smooth=True)


def _annulus_y(o,part,cx,cz,r0,r1,y0,y1,mat,seg=64):
    """Closed flat ring (rectangular section r0..r1, y0..y1) around the Y axis through (cx,cz)."""
    V=[]
    for r,y in ((r0,y0),(r1,y0),(r1,y1),(r0,y1)):
        V+=[(cx+r*math.cos(2*math.pi*k/seg),y,cz+r*math.sin(2*math.pi*k/seg)) for k in range(seg)]
    F=[]
    for b in range(4):
        b2=(b+1)%4
        for k in range(seg):
            k2=(k+1)%seg;F.append((b*seg+k,b*seg+k2,b2*seg+k2,b2*seg+k))
    ob=mesh_object(o,part,V,_orient(V,F),[mat],smooth=False)
    for poly in ob.data.polygons:poly.use_smooth=abs(poly.normal.y)<.5
    return ob


def _framed(o,part,size,origin,theta,du,dy,dn,mat,bevel=2):
    """Box in a frame turned by theta about Y around origin: size/offsets are (u, y, n) with
    u = local X = (cos t, 0, -sin t) and n = local Z = (sin t, 0, cos t)."""
    c,s_=math.cos(theta),math.sin(theta)
    ob=cube(o,part,size,(origin[0]+du*c+dn*s_,origin[1]+dy,origin[2]-du*s_+dn*c),mat,bevel_mm=bevel)
    ob.rotation_euler[1]=theta
    return ob


def _Rs(u):return max(0.0,1-abs(u)**4)**.5            # soft upholstered cross-section
def _Es(s):return max(0.0,1-abs(2*s-1)**8)**.5        # soft run-out at both ends
def _ramp(x,a,b):
    t=min(1.0,max(0.0,(x-a)/(b-a)));return t*t*(3-2*t)


def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("exercise_bike_recumbent")
    rs=3.5;cap=rs+.3                            # stabiliser tube radius; end caps are the feet
    xr,xf=-w/2+cap,w/2-cap
    for k,x in (("rear",xr),("front",xf)):
        _cyl_y(o,"%s_stabiliser"%k,rs,d-4,(x,0,cap),FR)
        for sy in (-1,1):
            _cyl_y(o,"%s_end_cap_%d"%(k,sy),cap,2,(x,sy*(d/2-1),cap),"rubber_black",32,3)
    # main beam sits on both stabilisers (0.4 cm weld overlap)
    zb=cap+rs+4-.4
    beam_end=xr+w*.62
    cube(o,"main_beam",(beam_end-xr,7,8),((xr+beam_end)/2,0,zb),FR,bevel_mm=4)
    xs=-w*.17                                   # seat carriage x
    # aluminium seat rail, long carriage, pop-pin
    rail_z=zb+4+1.5-.2
    cube(o,"seat_rail",(56,5,3),(xs-6,0,rail_z),"metal_light",bevel_mm=3)
    cube(o,"seat_slider_sleeve",(24,10.5,8),(xs-3,0,rail_z),FR,bevel_mm=6)
    _cyl_y(o,"seat_pop_pin",1.6,3,(xs+5,-(5.25+1.2),rail_z),"rubber_black",24,3)
    # ---- compact drive housing, cranks, pedals --------------------------------------
    xa,za=w*.25,max(32.0,h*.30)                 # crank axle
    shr=min(16.5,za-zb+4)                       # housing radius around the flywheel
    hw_y=6.5                                    # housing half thickness
    hull=_hull([(xa,za,shr),(beam_end-4,zb+2,7.5)])
    V,F=_extrude_data(hull,-hw_y,hw_y)
    hs=mesh_object(o,"flywheel_housing",V,F,[SHELL],smooth=True)
    bv=hs.modifiers.new("moulded_round_edges","BEVEL");bv.width=.02;bv.segments=5
    bv.limit_method="ANGLE";bv.angle_limit=math.radians(40);hs.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
    inner=[(xa+(x-xa)*.7,za+(z-za)*.7) for x,z in hull]
    tdx,tdz=beam_end-4-xa,zb+2-za;tl=math.hypot(tdx,tdz);tdx/=tl;tdz/=tl
    slot_t=math.atan2(-tdx,-tdz)                  # slot long axis (local X) = (-tdz, tdx)
    for sy in (-1,1):
        y0,y1=(hw_y-.1,hw_y+.7) if sy>0 else (-hw_y-.7,-hw_y+.1)
        V,F=_extrude_data(inner,y0,y1)
        mesh_object(o,"housing_side_panel_%d"%sy,V,F,[m],smooth=True,bevel_mm=3)
        _cyl_y(o,"flywheel_hub_cap_%d"%sy,4.5,.8,(xa,sy*(hw_y+1.0),za),"metal_light",48,2)
        yo=sy*(hw_y+.7)                         # panel outer face
        _annulus_y(o,"hub_bearing_ring_%d"%sy,xa,za,5.1,6.0,*sorted((yo-sy*.2,yo+sy*.22)),"stainless",48)
        for k,(L,sl) in enumerate(((shr*.92,5.6),(shr*1.06,5.0),(shr*1.20,4.0))):
            sc_=cube(o,"housing_vent_slot_%d_%d"%(sy,k),(sl,.4,.9),(xa+tdx*L,yo,za+tdz*L),"rubber_black",bevel_mm=1.5)
            sc_.rotation_euler[1]=slot_t
    _cyl_y(o,"crank_axle",1.6,2*(hw_y+3),(xa,0,za),"stainless",24,1)
    # forged crank arms (boss at the axle, eye at the pedal end), spindles, and large near-level
    # platform pedals: ribbed tread, heel lip and a strap arch, built in one tilted frame each.
    crank=17.0;ang=math.radians(35);yc=hw_y+2.1;pt=math.radians(-18)
    for sy,sg in ((-1,1),(1,-1)):
        px,pz=xa+sg*crank*math.cos(ang),za+sg*crank*math.sin(ang)
        y=sy*yc
        _cyl_y(o,"crank_boss_%d"%sy,3.4,2.2,(xa,y,za),FR,32,3)
        _cyl_y(o,"crank_boss_cap_%d"%sy,1.9,.8,(xa,sy*(yc+1.2),za),"stainless",32,2)
        _beam(o,"crank_arm_%d"%sy,(xa,y,za),(px,y,pz),(1.8,3.4),FR,6)
        _cyl_y(o,"crank_eye_%d"%sy,2.5,2.0,(px,y,pz),FR,32,3)
        _cyl_y(o,"pedal_spindle_%d"%sy,.9,3.6,(px,sy*(yc+1.5),pz),"stainless",16,.5)
        py=sy*(yc+2.3+6.0);P=(px,py,pz)
        _framed(o,"pedal_%d"%sy,(15,12,3.0),P,pt,0,0,0,SHELL,6)
        for k in range(5):
            _framed(o,"pedal_tread_%d_%d"%(sy,k),(1.4,10.6,.5),P,pt,-4.4+k*2.2,0,1.65,"rubber_black",1.5)
        _framed(o,"pedal_heel_lip_%d"%sy,(1.6,11.4,3.6),P,pt,-6.7,0,2.2,SHELL,4)
        _framed(o,"pedal_strap_%d"%sy,(4.6,13.0,.7),P,pt,2.0,0,6.3,"rubber_black",2)
        for sx in (-1,1):
            _framed(o,"pedal_strap_side_%d_%d"%(sy,sx),(4.6,.7,6.4),P,pt,2.0,sx*6.15,3.3,"rubber_black",2)
    _beam(o,"front_leg",(xa+shr*.4,0,za-shr*.6),(xf,0,cap+rs-1),(7,6),FR)
    # ---- recumbent seat: cushion + backrest on a welded seat frame ---------------------
    seat_top=max(48.0,h*.46)
    us=[-math.cos(math.pi*j/30) for j in range(31)]
    # seat cushion: 44 cm wide at the hips, narrower soft roll at the front, on a moulded base
    zc=seat_top-8.8                             # cushion base line (moulded base 1.5 below)
    cpath=_trace((xs+20,zc),180,[("line",40.0)],.8)            # front -> rear
    def chalf(s):return 22.0*(1-.13*(1-_ramp(s,0.0,.55)))
    def cfront(s,u):
        pad=8.0*(1-.3*(1-_ramp(s,0.0,.25)))                    # thinner soft front roll
        side=1.4*_ramp(abs(u),.6,.95)*_ramp(s,.2,.6)           # gentle hip support at the rear
        return .8+(pad+side)*_Rs(u)*_Es(s)
    V,F,M=_sweep_data(cpath,us,chalf,cfront,lambda s,u:1.5,lambda s,u:0,1)
    mesh_object(o,"seat_cushion",V,F,[UPH,SHELL],face_mats=M,smooth=True)
    # backrest pad: 42 x 50 cm, reclined 18 deg, lumbar swell, side wings, channel seams
    rec=math.radians(18);bl=50.0
    B0=(xs-19.0,seat_top+3.5)                   # bottom of the backrest line (4 cm above the cushion)
    bpath=_trace(B0,90+18,[("line",bl)],.8)     # bottom -> top; +N faces the rider
    def bhalf(s):
        top=_ramp(s,.86,1.0);bot=_ramp(1-s,.90,1.0)
        return 21.0*(1-.75*top*top)**.5*(1-.4*bot*bot)**.5
    seams=(11.0,20.5,30.0,39.5)
    def bfront(s,u):
        au=abs(u)
        lumbar=2.0*math.exp(-((s-.25)/.15)**2)*(1-u*u)
        wing=1.6*_ramp(au,.6,.95)
        g=0.0
        for q in seams:g=max(g,math.exp(-((s*bl-q)/.7)**2))
        g*=1-_ramp(au,.55,.72)
        return .8+(4.5+lumbar+wing)*_Rs(u)*_Es(s)-.6*g
    def bback(s,u):return 1.2+1.3*(1-u*u)*_Es(s)
    V,F,M=_sweep_data(bpath,us,bhalf,bfront,bback,lambda s,u:0,1)
    mesh_object(o,"backrest_pad",V,F,[UPH,SHELL],face_mats=M,smooth=True)
    bt=(math.cos(math.radians(108)),math.sin(math.radians(108)))    # up the backrest
    bn=(bt[1],-bt[0])                                              # toward the rider
    def bpt(s_cm,off):                                             # point behind the backrest line
        return (B0[0]+bt[0]*s_cm-bn[0]*off,0,B0[1]+bt[1]*s_cm-bn[1]*off)
    # welded seat frame: base plate, column + rear brace on the carriage, back upright + plate
    plate_z=zc-1.5-1.0+.2                       # 2 cm plate, 0.2 into the cushion base
    cube(o,"seat_base_plate",(37,28,2.0),(xs-3.5,0,plate_z),FR,bevel_mm=4)
    col_b=rail_z+3.5;col_t=plate_z-.8
    cube(o,"seat_column",(10,9,col_t-col_b),(xs-1,0,(col_t+col_b)/2),FR,bevel_mm=5)
    _beam(o,"seat_rear_brace",(xs-11,0,rail_z+1.5),(xs-19.5,0,plate_z-.6),(6,5),FR)
    _beam(o,"backrest_mount_plate",bpt(6,2.6),bpt(40,2.6),(24,1.2),FR,3)
    up_off=3.2+2.5-.3
    s_b=(plate_z-B0[1]+bn[1]*up_off)/bt[1]                         # where the upright meets the plate
    _beam(o,"backrest_upright",bpt(s_b,up_off),bpt(36,up_off),(7,5),FR,5)
    # hip-height side handles out of the base plate, foam grips
    for sy in (-1,1):
        P2=Vector((xs-2,sy*28.5,seat_top+2));P3=Vector((xs+13,sy*28.5,seat_top+8))
        pts=[(xs-2,sy*13,plate_z),(xs-2,sy*28.5,plate_z),tuple(P2),tuple(P3)]
        _tube(o,"side_handle_%d"%sy,pts,1.5,FR,fillet=4.0)
        gd=(P3-P2).normalized()
        rod(o,"side_grip_%d"%sy,tuple(P2+gd*5.5),tuple(P2+gd*16.5),2.1,2.1,"rubber_black",24,.8)
    # ---- console mast, console, handlebar ------------------------------------------
    tilt=math.radians(30);ct,ch_=7.0,19.0
    cx=xa-10;cz=h-((ch_/2-.8)*math.cos(tilt)+(ct/2-.8)*math.sin(tilt)+.8)
    M0=Vector((xa-2,0,za+shr-3));M1=Vector((cx,0,cz-2))
    _beam(o,"console_mast",tuple(M0),tuple(M1),(8,9),FR,6)
    _beam(o,"console_mast_boot",tuple(M0),tuple(M0+(M1-M0)*.16),(11,12),"rubber_black",8)
    C=(cx,0,cz);ft=tilt-math.pi/2               # face frame: n = face normal (rider side, up), u = up the face
    con=cube(o,"console_housing",(ct,30,ch_),C,SHELL,bevel_mm=8)
    con.rotation_euler[1]=tilt
    _framed(o,"console_display",(11.0,22,.5),C,ft,2.4,0,ct/2+.1,"display_gloss_black",1)
    for k,bh in enumerate((2.2,3.4,4.6,6.0,7.2,6.0,4.4,5.4,3.2,2.0)):
        _framed(o,"console_profile_bar_%d"%k,(bh,1.2,.2),C,ft,-1.6+bh/2,-8.1+k*1.8,ct/2+.4,"ceramic_white",.4)
    for k in range(5):
        _framed(o,"console_key_%d"%k,(1.8,3.0,.6),C,ft,-6.3,-8.0+k*4.0,ct/2+.2,"stainless" if k==2 else "metal_light",2)
    mt=(M1-M0).normalized();kn=Vector((-mt.z,0,mt.x))    # mast normal toward the rider
    K=M0+(M1-M0)*.34;kt=math.atan2(kn.x,kn.z)
    for part,r_,ln,off,mat_ in (("resistance_knob_stem",1.3,2.6,4.5+1.0,FR),("resistance_knob_collar",3.3,.5,4.5+1.9,"stainless"),
                               ("resistance_knob",2.9,2.4,4.5+3.3,"rubber_black")):
        kb=cylinder(o,part,r_,ln,tuple(K+kn*off),mat_,vertices=40,bevel_mm=2 if ln>1 else 1)
        kb.rotation_euler[1]=kt
    # bull-horn handlebar: crossbar through a clamp block at mid-mast, ends turned to the rider
    H=M0+(M1-M0)*.62;hx,hz=H.x,H.z
    cl=cube(o,"handlebar_clamp",(11.5,11,7),(hx,0,hz),FR,bevel_mm=6)
    cl.rotation_euler[1]=math.atan2(mt.x,mt.z)
    bar=[(hx-13,-22,hz+5),(hx,-22,hz),(hx,22,hz),(hx-13,22,hz+5)]
    _tube(o,"handlebar",bar,1.6,FR,fillet=4.5)
    hd=Vector((-13,0,5)).normalized()
    for sy in (-1,1):
        E=Vector((hx,sy*22,hz))
        rod(o,"handlebar_grip_%d"%sy,tuple(E+hd*5.0),tuple(E+hd*14.3),2.2,2.2,"rubber_black",24,.8)
    set_dynamic(o,component_rules={"topology":"connected recumbent cycle: stabiliser feet, main beam, seat rail and carriage, welded seat frame (base plate, column, rear brace, back upright with mounting plate) carrying a separate padded seat cushion and a tall reclined backrest pad, hip-height side handles, compact teardrop drive housing, crank bosses, crank arms and strapped platform pedals, console mast with resistance knob and clamped bull-horn handlebar, console with display and keys",
                                   "material_slots":{"frame":FR,"housing":SHELL,"housing_panels":m,"upholstery":UPH,"grips":"rubber_black"}},
                support_surfaces=[])
    return o


def install(register):
    w,d,h=145,65,110
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("lacquer_cream",base.FIN,"Housing side-panel finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for exercise_bike/recumbent; reference asset only, no safety certification."}
    register("exercise_bike","recumbent",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
