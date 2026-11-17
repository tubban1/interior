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
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_111_120 as base
from interior_engine.catalog.items.lamp import rod
from interior_engine.catalog.items._decor import mesh_object,add_sweep
from interior_engine.catalog.items._casework import set_dynamic

FR="metal_dark";SHELL="vinyl_charcoal";UPH="leather_black";MESH_FAB="wool_knit_charcoal"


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
    # aluminium seat rail, carriage, pop-pin
    rail_z=zb+4+1.5-.2
    cube(o,"seat_rail",(56,5,3),(xs-6,0,rail_z),"metal_light",bevel_mm=3)
    cube(o,"seat_slider_sleeve",(18,9.5,7),(xs,0,rail_z),FR,bevel_mm=6)
    _cyl_y(o,"seat_pop_pin",1.6,3,(xs+5,-(4.75+1.2),rail_z),"rubber_black",24,3)
    # ---- flywheel housing, cranks, pedals -----------------------------------------
    xa,za=w*.25,max(32.0,h*.30)                 # crank axle
    shr=min(21.0,za-zb+9)                       # housing radius around the flywheel
    hw_y=7.5                                    # housing half thickness
    hull=_hull([(xa,za,shr),(beam_end-4,zb+2,7.5)])
    V,F=_extrude_data(hull,-hw_y,hw_y)
    hs=mesh_object(o,"flywheel_housing",V,F,[SHELL],smooth=True)
    bv=hs.modifiers.new("moulded_round_edges","BEVEL");bv.width=.02;bv.segments=5
    bv.limit_method="ANGLE";bv.angle_limit=math.radians(40);hs.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
    inner=[(xa+(x-xa)*.8,za+(z-za)*.8) for x,z in hull]
    for sy in (-1,1):
        y0,y1=(hw_y-.1,hw_y+.7) if sy>0 else (-hw_y-.7,-hw_y+.1)
        V,F=_extrude_data(inner,y0,y1)
        mesh_object(o,"housing_side_panel_%d"%sy,V,F,[m],smooth=True,bevel_mm=3)
        _cyl_y(o,"flywheel_hub_cap_%d"%sy,4.5,.8,(xa,sy*(hw_y+1.0),za),"metal_light",48,2)
    # 2026-11-17 repair r5 (housing read as a plain cream disc): each side panel carries a dark
    # moulded ring, a bright bearing ring round the hub cap and three cooling slots on the tail.
    tdx,tdz=beam_end-4-xa,zb+2-za;tl=math.hypot(tdx,tdz);tdx/=tl;tdz/=tl
    slot_t=math.atan2(-tdx,-tdz)                  # slot long axis (local X) = (-tdz, tdx)
    for sy in (-1,1):
        yo=sy*(hw_y+.7)                         # panel outer face
        _annulus_y(o,"housing_trim_ring_%d"%sy,xa,za,shr*.62,shr*.69,*sorted((yo-sy*.2,yo+sy*.3)),SHELL)
        _annulus_y(o,"hub_bearing_ring_%d"%sy,xa,za,5.1,6.0,*sorted((yo-sy*.2,yo+sy*.22)),"stainless",48)
        for k,(L,sl) in enumerate(((shr*.90,7.0),(shr*1.02,6.4),(shr*1.14,5.0))):
            sc_=cube(o,"housing_vent_slot_%d_%d"%(sy,k),(sl,.4,.9),(xa+tdx*L,yo,za+tdz*L),"rubber_black",bevel_mm=1.5)
            sc_.rotation_euler[1]=slot_t
    _cyl_y(o,"crank_axle",1.6,2*(hw_y+3),(xa,0,za),"stainless",24,1)
    # 2026-11-17 repair r5 (cranks/pedals stubby and unclear): dark forged crank arms with a boss
    # at the axle and an eye at the pedal end, a visible spindle, and reclined recumbent
    # footplates (toe up-forward, sole facing the rider) with ribbed tread, heel lip and an
    # arched foot strap, all built in one tilted frame per pedal.
    crank=17.5;ang=math.radians(35);yc=hw_y+2.1;pt=math.radians(-60)
    for sy,sg in ((-1,1),(1,-1)):
        px,pz=xa+sg*crank*math.cos(ang),za+sg*crank*math.sin(ang)
        y=sy*yc
        _cyl_y(o,"crank_boss_%d"%sy,3.4,2.2,(xa,y,za),FR,32,3)
        _cyl_y(o,"crank_boss_cap_%d"%sy,1.9,.8,(xa,sy*(yc+1.2),za),"stainless",32,2)
        _beam(o,"crank_arm_%d"%sy,(xa,y,za),(px,y,pz),(1.8,3.4),FR,6)
        _cyl_y(o,"crank_eye_%d"%sy,2.5,2.0,(px,y,pz),FR,32,3)
        _cyl_y(o,"pedal_spindle_%d"%sy,.9,3.6,(px,sy*(yc+1.5),pz),"stainless",16,.5)
        py=sy*(yc+2.9+5.25);P=(px,py,pz)
        _framed(o,"pedal_%d"%sy,(14,10.5,2.4),P,pt,0,0,0,SHELL,5)
        for k in range(5):
            _framed(o,"pedal_tread_%d_%d"%(sy,k),(1.3,9.4,.5),P,pt,-3.6+k*2.1,0,1.35,"rubber_black",1.5)
        _framed(o,"pedal_heel_cup_%d"%sy,(1.6,10.0,4.6),P,pt,-6.0,0,2.9,SHELL,4)
        _framed(o,"pedal_strap_%d"%sy,(3.8,11.0,.6),P,pt,2.6,0,5.2,"rubber_black",2)
        for sx in (-1,1):
            _framed(o,"pedal_strap_side_%d_%d"%(sy,sx),(4.0,.6,6.0),P,pt,2.6,sx*5.3,2.4,"rubber_black",2)
    _beam(o,"front_leg",(xa+shr*.4,0,za-shr*.6),(xf,0,cap+rs-1),(7,6),FR)
    # ---- one-piece contoured recumbent seat -----------------------------------------
    seat_top=max(48.0,h*.46)
    zp=seat_top-8                               # shell line under the pan (cushion 1+7 above)
    Lp,Ra,turn,Lb=30.0,16.0,-66.0,40.0
    path=_trace((xs+18,zp),180,[("line",Lp),("arc",Ra,turn),("line",Lb)],.6)
    S=Lp+Ra*math.radians(abs(turn))+Lb
    s_pan=Lp/S;s_back=(Lp+Ra*math.radians(abs(turn)))/S
    def blend(s,a,b,v0,v1):
        t=min(1.0,max(0.0,(s-a)/(b-a)));t=t*t*(3-2*t);return v0+(v1-v0)*t
    def half(s):
        return blend(s,s_back,1.0,blend(s,s_pan,s_back,23.0,22.0),19.0)
    a0=Lp+Ra*math.radians(abs(turn))
    seams=[8.5,15.0,21.5,28.0]+[a0+4.5+6.3*k for k in range(5)]
    def front(s,u):
        au=abs(u);R=(1-au**8)**.5;E=(1-abs(2*s-1)**14)**.5
        base_t=blend(s,s_pan,s_back,7.0,5.5)
        sb=(s-s_back)/(1-s_back)
        lumbar=2.2*math.exp(-((sb-.22)/.13)**2)*(1-u*u) if s>s_back else 0.0
        bol=blend(au,.55,.9,0,1)*blend(s,s_pan,s_back,2.0,3.2)
        # 2026-11-17 repair r5 (plain bucket with a flat grey inset): the centre field of the pan
        # and the backrest is channel-stitched leather (real grooves between padded channels)
        # between the raised side bolsters; no flat contrast panel.
        g=0.0
        if au<.7:
            for q in seams:
                g=max(g,math.exp(-((s*S-q)/.7)**2))
            g*=blend(au,.50,.68,1.0,0.0)
        return 1.0+(base_t+lumbar+bol)*R*E-.75*g*E
    def back(s,u):
        E=(1-abs(2*s-1)**14)**.5
        return 1.5+1.2*(1-u*u)*E
    def fmat(s,u):
        return 0
    us=[-math.cos(math.pi*j/26) for j in range(27)]
    V,F,M=_sweep_data(path,us,half,front,back,fmat,1)
    mesh_object(o,"seat_shell_and_cushion",V,F,[UPH,SHELL],face_mats=M,smooth=True)
    cum,N=_frame(path)
    def on_path(s_cm,off):
        k=min(range(len(cum)),key=lambda i:abs(cum[i]-s_cm))
        return path[k][0]-N[k][0]*off,path[k][1]-N[k][1]*off
    # seat post + mounting plate, back strut
    plate_z=zp-2.5-.7
    cube(o,"seat_mount_plate",(24,20,1.4),(xs-1,0,plate_z),FR,bevel_mm=3)
    cube(o,"seat_post",(7,7,plate_z-(rail_z+3)),(xs-2,0,(plate_z+rail_z+3)/2),FR,bevel_mm=3)
    sx_,sz_=on_path(Lp+Ra*math.radians(abs(turn))+16,2.0)
    _beam(o,"backrest_strut",(xs-8,0,rail_z+2),(sx_,0,sz_),(6,7),FR)
    # side grab handles bent out of the mounting plate
    for sy in (-1,1):
        pts=[(xs+4,sy*8,plate_z),(xs+4,sy*27.5,plate_z),(xs+6,sy*27.5,plate_z-4),(xs+24,sy*27.5,plate_z-4)]
        _tube(o,"side_handle_%d"%sy,pts,1.4,FR,fillet=3.5)
        rod(o,"side_grip_%d"%sy,(xs+12,sy*27.5,plate_z-4),(xs+27,sy*27.5,plate_z-4),2.0,2.0,"rubber_black",24,.8)
    # ---- console mast, console, handlebar ------------------------------------------
    # 2026-11-17 repair r5 (undersized console on a thin stem, no resistance control): a stouter
    # mast, a 30 x 19 cm console with a framed display (workout-profile bars), a key row, and a
    # resistance knob on the rider side of the mast.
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
    K=M0+(M1-M0)*.42;kt=math.atan2(kn.x,kn.z)
    for part,r_,ln,off,mat_ in (("resistance_knob_stem",1.3,2.6,4.5+1.0,FR),("resistance_knob_collar",3.3,.5,4.5+1.9,"stainless"),
                               ("resistance_knob",2.9,2.4,4.5+3.3,"rubber_black")):
        kb=cylinder(o,part,r_,ln,tuple(K+kn*off),mat_,vertices=40,bevel_mm=2 if ln>1 else 1)
        kb.rotation_euler[1]=kt
    H=M0+(M1-M0)*.72;hx,hz=H.x,H.z
    cube(o,"handlebar_clamp",(11.5,10.5,7),(hx,0,hz),FR,bevel_mm=6)
    bar=[(hx-10,-21,hz-13),(hx,-21,hz),(hx,21,hz),(hx-10,21,hz-13)]
    _tube(o,"handlebar",bar,1.5,FR,fillet=5.0)
    for sy in (-1,1):
        rod(o,"handlebar_grip_%d"%sy,(hx-3,sy*21,hz-3.9),(hx-10.4,sy*21,hz-13.5),2.0,2.0,"rubber_black",24,.8)
    set_dynamic(o,component_rules={"topology":"connected recumbent cycle: stabiliser feet, main beam, seat rail and carriage, one-piece contoured seat on post and strut, teardrop flywheel housing, crank bosses, crank arms and strapped reclined pedals, console mast with resistance knob and U handlebar, console with display and keys, side grab handles",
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
