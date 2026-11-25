"""Wood dining and fabric-upholstered chairs, per-item generation."""
import math
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.modeling import root,cube,tapered_leg,soft,line,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._soft import puffed

def legs(o,p,material):
    w,d,sh=p["width"],p["depth"],p["seat_height"]
    for i,x in enumerate((-w/2+5.5,w/2-5.5)):
        for j,y in enumerate((-d/2+6,d/2-7)):
            tapered_leg(o,"leg_%d_%d"%(i,j),4.4,2.6,sh-4,(x,y,(sh-4)/2),material,12)

def _lerp_y(z,pts):
    """y of a (y,z) polyline at height z (z increasing along pts)."""
    for (y0,z0),(y1,z1) in zip(pts,pts[1:]):
        if z0<=z<=z1:return y0+(y1-y0)*(z-z0)/max(1e-6,z1-z0)
    return pts[-1][0] if z>pts[-1][1] else pts[0][0]

def dining_wood(p):
    """Form QA r2: rear legs now run on as the back posts (one continuous raked member), the
    seat sits on a real apron frame with side stretchers, and nothing rises above back_height."""
    o=root("chair_dining_wood")
    w,d,sh,bh=p["width"],p["depth"],p["seat_height"],p["back_height"];wood=p["wood"]
    X=w/2-2.4
    rear=[(d/2-2.4,.15),(d/2-4.4,sh-4),(d/2-4.0,sh+10),(d/2-3.2,bh-3.2)]
    for x,name in ((-X,"left"),(X,"right")):
        tapered_leg(o,name+"_front_leg",4.0,2.8,sh-3.6,(x,-d/2+2.4,(sh-3.6)/2),wood,16)
        line(o,name+"_rear_leg_back_post",[(x,y,z) for y,z in rear],17,wood)
        line(o,name+"_side_stretcher",[(x,-d/2+2.4,14),(x,_lerp_y(14,rear),14)],9,wood)
        cube(o,name+"_side_apron",(2.0,d-7.5,7),(x*.97,-1.6,sh-3.6-3.5),wood,1.5)
    cube(o,"front_apron",(2*X-2,2.0,7),(0,-d/2+3.4,sh-3.6-3.5),wood,1.5)
    cube(o,"back_apron",(2*X-2,2.0,7),(0,d/2-5.2,sh-3.6-3.5),wood,1.5)
    # Seat board with a rolled front edge, running back to the post centrelines.
    cube(o,"shaped_wood_seat",(w-1.2,d-5.6,3.6),(0,-1.6,sh-1.8),wood,7)
    # Curved crest rail across the post tops, bowed back; its top stays at back_height.
    yt=_lerp_y(bh-1.8,rear+[(d/2-2.6,bh)])
    line(o,"bent_back_crest",[(-X,yt,bh-1.8),(-X/2,yt+.9,bh-1.7),(0,yt+1.2,bh-1.7),(X/2,yt+.9,bh-1.7),(X,yt,bh-1.8)],16,wood)
    for n,z in enumerate((sh+14,sh+27)):
        cube(o,"spindle_%d"%n,(2*X,1.8,4),(0,_lerp_y(z,rear),z),wood,3)
    return o

def upholstered(p):
    o=root("chair_upholstered")
    w,d,sh,bh=p["width"],p["depth"],p["seat_height"],p["back_height"];wood=p["wood"];fabric=p["fabric"]
    legs(o,p,wood)
    cube(o,"seat_support",(w-6,d-10,3),(0,-1,sh-4),wood,2.5)
    # 2026-11-11 P2 (audit: seat too regular, no compression): domed pad that dips where it is sat
    # on, with a sewn self-fabric welt around the top edge (same construction as the armchairs).
    puffed(o,"cushioned_seat",(w-4,d-8,8),(0,-1,sh),fabric,.12,1.7,welts=(21,))
    soft(o,"curved_back_pad",(w-5,10,bh-sh+11),(0,d/2-7,(bh+sh)/2+2),fabric,4.8)
    for x,name in ((-w/2+5,"left"),(w/2-5,"right")):
        cube(o,name+"_rear_upright",(3,4,bh-sh+4),(x,d/2-6,(bh+sh)/2-2),wood,2)
        line(o,name+"_piping",[(x,d/2-12,sh+12),(x,d/2-12,bh-7)],1.4,fabric)  # self-fabric welt, not wood
    line(o,"top_back_seam",[(-w/2+9,d/2-12,bh-3),(w/2-9,d/2-12,bh-3)],1.4,fabric)
    return o

def _cross(p0,p1,q0,q1):
    """Intersection of 2D segments p0p1 and q0q1 in (y,z)."""
    (ax,ay),(bx,by),(cx,cy),(dx,dy)=p0,p1,q0,q1
    den=(bx-ax)*(dy-cy)-(by-ay)*(dx-cx)
    t=((cx-ax)*(dy-cy)-(cy-ay)*(dx-cx))/den
    return (ax+(bx-ax)*t,ay+(by-ay)*t)

def _y_at(z,a,b):
    return a[0]+(b[0]-a[0])*(z-a[1])/(b[1]-a[1])

def _x_bolt(o,part,x0,x1,y,z,r,mat):
    c=cylinder(o,part,r,abs(x1-x0),((x0+x1)/2,y,z),mat,24,.3)
    c.rotation_euler[1]=math.pi/2
    return c

def folding(p):
    """Form QA r2: real scissor (X) folding frame. Per side, the front leg runs up behind the
    seat and on into the back post (one bent member); the rear leg crosses it to the seat front.
    A brass bolt with washers is the X pivot, a second brass hub carries the hinged seat."""
    o=root("chair_folding")
    w,d,sh,bh=p["width"],p["depth"],p["seat_height"],p["back_height"]
    wood=p["wood"]
    XA=w/2-2.5;XC=w/2-6.0
    P0,P1,P2=(-d/2+3,1.2),(d/2-7,sh-3),(d/2-2.5,bh-.5)
    Q0,Q1=(d/2-3,1.2),(-d/2+6,sh-3.2)
    yc,zc=_cross(P0,P1,Q0,Q1)
    for i,sg in enumerate((-1,1)):
        xa,xc=sg*XA,sg*XC
        line(o,"front_leg_back_post_%d"%i,[(xa,P0[0],P0[1]),(xa,P1[0],P1[1]),(xa,P2[0],P2[1])],15,wood)
        line(o,"rear_crossed_leg_%d"%i,[(xc,Q0[0],Q0[1]),(xc,Q1[0],Q1[1])],15,wood)
        cube(o,"front_foot_%d"%i,(3.2,4.5,1.2),(xa,P0[0],.6),wood,1.5)
        cube(o,"rear_foot_%d"%i,(3.2,4.5,1.2),(xc,Q0[0],.6),wood,1.5)
        # X pivot: through-bolt across both members + brass washers on the outer / inner faces.
        _x_bolt(o,"cross_pivot_bolt_%d"%i,sg*(XC-1.4),sg*(XA+1.55),yc,zc,.5,"brass")
        _x_bolt(o,"cross_pivot_washer_out_%d"%i,sg*(XA+1.4),sg*(XA+1.8),yc,zc,1.3,"brass")
        _x_bolt(o,"cross_pivot_washer_in_%d"%i,sg*(XC-1.4),sg*(XC-1.75),yc,zc,1.3,"brass")
        # Seat hinge hub where the seat's rear edge pivots on the leg / back-post member.
        _x_bolt(o,"seat_pivot_hub_%d"%i,sg*(XA-1.6),sg*(XA+1.8),P1[0]-1.2,P1[1]+.3,1.0,"brass")
    cube(o,"hinged_seat",(w-4,d-11.5,2.8),(0,-2.25,sh-1.4),wood,3)
    cube(o,"seat_front_rail",(2*XC,2.4,3),(0,Q1[0]+.5,sh-4.3),wood,1.2)
    # Stretchers end at the member centrelines (nothing pokes out past a leg).
    line(o,"front_stretcher",[(-XA,_y_at(10,P0,P1),10),(XA,_y_at(10,P0,P1),10)],10,wood)
    line(o,"rear_stretcher",[(-XC,_y_at(10,Q0,Q1),10),(XC,_y_at(10,Q0,Q1),10)],10,wood)
    zt=bh-5.5;cube(o,"back_slat",(2*XA,2.0,7),(0,_y_at(zt,P1,P2),zt),wood,2.0)
    zl=sh+16;cube(o,"lower_back_slat",(2*XA,1.8,4),(0,_y_at(zl,P1,P2),zl),wood,1.5)
    return o

def _rocker(o,part,x,d,mat,wid=2.6,hgt=4.6,lift=5.0):
    """Solid curved runner (flat-sided board, not a dowel): bottom z=lift*(y/half)^2, ends taper.
    Returns top-of-runner height as a function of y."""
    V=[];F=[];N=28;half=d/2-1.0
    for k in range(N+1):
        y=-half+2*half*k/N;u=y/half
        zb=lift*u*u;zt=zb+hgt*(1-.4*u**6)
        V+=[(x-wid/2,y,zb),(x+wid/2,y,zb),(x+wid/2,y,zt),(x-wid/2,y,zt)]
    for k in range(N):
        a=4*k;b=a+4
        F+=[(b,b+1,a+1,a),(b+1,b+2,a+2,a+1),(b+2,b+3,a+3,a+2),(b+3,b,a,a+3)]
    F+=[(0,1,2,3),(4*N+3,4*N+2,4*N+1,4*N)]
    mesh_object(o,part,V,F,[mat],smooth=False,bevel_mm=6)
    return lambda y:lift*(y/half)**2+hgt*(1-.4*(y/half)**6)

def _y_rear(z,rear):
    for (y0,z0),(y1,z1) in zip(rear,rear[1:]):
        if z0<=z<=z1:return y0+(y1-y0)*(z-z0)/(z1-z0)
    return rear[-1][0]

def rocking(p):
    """Form QA r2: turned round posts, continuous rear-leg/back uprights, solid flat runners
    (2.6 x 4.6 cm) with joint blocks, shaped seat on aprons, spindle back under a curved crest;
    footprint now stays inside width x depth."""
    o=root("chair_rocking")
    w,d,sh,bh=p["width"],p["depth"],p["seat_height"],p["back_height"]
    wood=p["wood"]
    X=w/2-2.4;yf=-d*.25;yr=d*.22;za=sh+18
    rear=[(yr,0),(d*.24,sh),(d*.36,bh-1)]
    ya=_y_rear(za,rear)
    for i,x in enumerate((-X,X)):
        top=_rocker(o,"curved_rocker_%d"%i,x,d,wood)
        zf=top(yf)-1.2
        tapered_leg(o,"front_post_%d"%i,3.4,4.2,za-1-zf,(x,yf,zf+(za-1-zf)/2),wood,16)
        zr=top(yr)-1.2
        line(o,"rear_leg_upright_%d"%i,[(x,yr,zr),(x,rear[1][0],sh),(x,rear[2][0],bh-1)],21,wood)
        for n,yy in enumerate((yf,yr)):
            cube(o,"rocker_joint_block_%d_%d"%(i,n),(3.4,7,2.2),(x,yy,top(yy)+.6),wood,6)
        cube(o,"side_apron_%d"%i,(2.2,yr-yf,6),(x*.96,(yf+yr)/2,sh-6.5),wood,1.5)
        cube(o,"wooden_arm_%d"%i,(5.5,ya-yf+6,2.6),(x-math.copysign(.4,x),(yf-6+ya)/2,za),wood,9)
    cube(o,"front_apron",(2*X,2.2,6),(0,yf,sh-6.5),wood,1.5)
    cube(o,"wide_rocking_seat",(w-3.5,yr-yf+7,3.6),(0,(yf+yr)/2-2.5,sh-1.8),wood,9)
    # Spindle back: bowed lower rail + curved crest between the raked uprights.
    zl=sh+9;zc=bh-3.4;yl=_y_rear(zl,rear);yc=_y_rear(zc,rear)
    line(o,"lower_back_rail",[(-X,yl,zl),(0,yl+1.0,zl),(X,yl,zl)],14,wood)
    line(o,"curved_crest_rail",[(-X,yc,zc),(-X/2,yc+1.2,zc+.4),(0,yc+1.6,zc+.6),(X/2,yc+1.2,zc+.4),(X,yc,zc)],22,wood)
    ns=5
    for j in range(ns):
        x=-X+2*X*(j+1)/(ns+1);u=abs(x)/X
        yb=yl+1.0*(1-u)
        ytp=yc+(1.6-.8*u if u<=.5 else 2.4*(1-u))
        line(o,"back_spindle_%d"%j,[(x,yb,zl),(x,ytp,zc)],9,wood)
    return o

def install(register):
    def meta(w,d,h):
        return {"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":"floor","clearance_cm":{"pullback":75,"behind":55},"support_surfaces":[],"role":"seating","description":"Dining chair sized for seated adult"}
    params={"width":number("width",48,42,60,"Overall width"),"depth":number("depth",53,46,66,"Overall depth"),"seat_height":number("seat_height",45,40,51,"Seat height"),"back_height":number("back_height",84,75,99,"Backrest highest point"),"wood":choice("oak",["oak","walnut"],"Chair frame wood")}
    rule=[{"relation":"beside","description":"Near a table, front faces the table edge; keep chair pullback clearance","room_functions":["dining","living","multi_use"]},{"relation":"floor","description":"Feet must rest on floor"}]
    register("chair","dining_wood",dining_wood,params,meta(48,53,85),rule)
    register("chair","upholstered",upholstered,{**params,"fabric":choice("linen",["linen","sofa_fabric","fabric_clay"],"Upholstery")},meta(48,53,85),rule,catalog_label_params=["width","seat_height","back_height","fabric"])
    register("chair","folding",folding,{**params,"width":number("width",46,40,54,"Foldable chair width"),"depth":number("depth",53,44,60,"Depth while open")},meta(46,53,84),rule)
    register("chair","rocking",rocking,{**params,"width":number("width",62,54,78,"Rocker width"),"depth":number("depth",83,70,98,"Rocking runner depth"),"seat_height":number("seat_height",42,38,47,"Rocking seat height"),"back_height":number("back_height",93,82,106,"Back height")},meta(62,83,93),rule)

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_standard(params):
    return _group05_create(353, params)
