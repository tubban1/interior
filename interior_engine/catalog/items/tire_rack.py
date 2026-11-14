"""S1 new distinct Form: tire_rack/four_wheel; Windows candidate S3 implementation.

2026-11-14 form-QA r2: standalone generator (no longer forwards to _win_night_20261113).
A welded square-tube frame: four corner posts, end frames with bottom / middle / top rails,
two round cradle tubes along the width that sit ON the bottom end rails, a top deck of slats on
a closed top frame and an X-brace across the back - every rail ends inside a post, nothing floats.
Four real tyres stand tread-down side by side in the cradle: turned tyre section (~20 cm tread
with grooves, rounded shoulders, sidewalls) on a recessed steel rim with a dished centre.
Front = -Y. Deterministic.
"""
import math
from mathutils import Matrix
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._festive import lathe_into
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items import _win_night_20261113 as base

POST=4.0      # square tube (cm)
RAIL=3.0


def _tyre_profile(Rt,Rr,tw):
    """Open tyre section (r,z), bead -> sidewall -> grooved tread -> sidewall -> bead (the loop is
    closed by _lathe_closed); z runs across the tread."""
    hw=tw/2
    p=[(Rr+.2,-hw*.78),(Rr+1.6,-hw*.86),(Rr+(Rt-Rr)*.55,-hw*1.0),(Rt-2.0,-hw*.98),(Rt-.7,-hw*.88),(Rt,-hw*.68)]
    for gz in (-.40,0.0,.40):                       # three circumferential tread grooves
        p+=[(Rt,(gz-.06)*hw),(Rt-.9,(gz-.035)*hw),(Rt-.9,(gz+.035)*hw),(Rt,(gz+.06)*hw)]
    p+=[(Rt,hw*.68),(Rt-.7,hw*.88),(Rt-2.0,hw*.98),(Rr+(Rt-Rr)*.55,hw*1.0),(Rr+1.6,hw*.86),(Rr+.2,hw*.78)]
    return p


def _lathe_closed(V,F,FM,profile,center,seg,rot):
    """lathe_into a closed loop profile and weld the last ring back to the first (no seam)."""
    b=len(V)
    lathe_into(V,F,FM,0,profile,center,seg,rot)
    n=len(profile)
    a0=b+(n-1)*seg;b0=b
    for k in range(seg):
        F.append((a0+k,a0+(k+1)%seg,b0+(k+1)%seg,b0+k));FM.append(0)


def _rim_profile(Rr,tw):
    """Steel rim, pole to pole: flanges inside the tyre bead, a dished (recessed) centre disc."""
    hw=tw/2
    return [(0,-hw*.30),(Rr*.22,-hw*.30),(Rr*.30,-hw*.42),(Rr*.80,-hw*.52),(Rr*.95,-hw*.70),(Rr+.6,-hw*.80),
            (Rr+.6,hw*.80),(Rr*.95,hw*.70),(Rr*.80,hw*.52),(Rr*.30,hw*.42),(Rr*.22,hw*.30),(0,hw*.30)]


def _tube(o,name,size,center,mat):
    return cube(o,name,size,center,mat,bevel_mm=3.0)


def four_wheel(p):
    o=root("tire_rack_four_wheel");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    px,py=w/2-POST/2,d/2-POST/2
    for sx in (-1,1):
        for sy in (-1,1):
            _tube(o,"floor_post_%s_%s"%(sx,sy),(POST,POST,h),(sx*px,sy*py,h/2),m)
    # end frames: rails along Y between the posts at three heights
    zb=16.0;zm=zb+(h-zb)*.5;ztop=h-RAIL/2
    for sx in (-1,1):
        for z,k in ((zb,"low"),(zm,"mid"),(ztop,"top")):
            _tube(o,"end_rail_%s_%s"%(k,"l" if sx<0 else "r"),(RAIL,d-2*POST+.4,RAIL),(sx*px,0,z),m)
    # closed top frame along X and a slat deck on it
    for sy in (-1,1):
        _tube(o,"top_long_rail_%s"%("f" if sy<0 else "b"),(w-2*POST+.4,RAIL,RAIL),(0,sy*py,ztop),m)
        _tube(o,"low_long_rail_%s"%("f" if sy<0 else "b"),(w-2*POST+.4,RAIL,RAIL),(0,sy*py,zb),m)
    nsl=max(5,int((w-2*POST)/9))
    for i in range(nsl):
        x=-(w/2-POST-4)+i*(w-2*POST-8)/(nsl-1)
        _tube(o,"deck_slat_%02d"%i,(4.5,d-2*POST+2.4,1.2),(x,0,h-.6),m)
    # back X-brace (flat bar) between the rear posts
    zb2=zb+RAIL;zt2=ztop-RAIL
    for k,(a,b) in enumerate((((-px+2,zb2),(px-2,zt2)),((-px+2,zt2),(px-2,zb2)))):
        line(o,"back_x_brace_%d"%k,[(a[0],py+.6,a[1]),(b[0],py+.6,b[1])],6,m)
    # cradle tubes: two round tubes along X resting on the low end rails
    rc=1.7;zc=zb+RAIL/2+rc
    Rt0=min(d*.47,33.0)
    ycr=min(d/2-POST-6.0,(Rt0+rc)*.72)       # cradle spacing: the tyre sits well down between the tubes
    for sy in (-1,1):
        line(o,"tyre_cradle_tube_%s"%("f" if sy<0 else "b"),[(-px,sy*ycr,zc),(px,sy*ycr,zc)],rc*10,"stainless")
    # four tyres, tread down, side by side along X (wheel axis = X)
    tw=min(20.0,(w-2*POST-8)/4-4)
    Rt=min(Rt0,(zm-zc)*1.15)
    Rr=Rt*.62
    zt=zc+math.sqrt(max(1.0,(Rt+rc)**2-ycr**2))       # tyre centre resting on both cradle tubes
    pitch=(w-2*POST-tw-6)/3.0
    rot=Matrix.Rotation(math.pi/2,3,"Y")
    TV,TF,TM=[],[],[];RV,RF,RM=[],[],[]
    for i in range(4):
        x=-(w/2-POST-3-tw/2)+i*pitch
        _lathe_closed(TV,TF,TM,_tyre_profile(Rt,Rr,tw),(x,0,zt),56,rot)
        lathe_into(RV,RF,RM,0,_rim_profile(Rr,tw),(x,0,zt),40,rot)
    tyres=mesh_object(o,"tyres",TV,TF,["rubber_black"],TM)
    tyres.data.set_sharp_from_angle(angle=math.radians(50))
    rims=mesh_object(o,"rims",RV,RF,["stainless"],RM)
    rims.data.set_sharp_from_angle(angle=math.radians(40))
    base.support(o,w-9,d-12,22,load=80)
    return o


def generate(p):
    return four_wheel(p)

def install(register):
    spec=base.SPECS["tire_rack"]
    _,w,d,h,role,mount=spec
    from interior_engine.catalog.registry import number,choice
    ps={"width":number("width",w,round(w*.78,1),round(w*1.28,1),"Overall assembled outside width in cm"),"depth":number("depth",d,round(d*.78,1),round(d*1.25,1),"Outside front-to-back depth in cm"),"height":number("height",h,round(h*.80,1),round(h*1.20,1),"Overall model height in cm"),"finish":choice("metal_dark",base.MATS,"Main PBR finish")}
    md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":mount,"role":role,"clearance_cm":{"front":40,"side":10,"behind":5},"support_surfaces":[],"description":"Parametric distinct tire_rack/four_wheel topology; illustrative geometry, not structural or electrical certification."}
    register("tire_rack","four_wheel",generate,ps,md,[{"relation":"floor" if mount=="floor" else "wall","description":"Keep access space and verify real installation dimensions."}],catalog_label_params=["width","depth","height","finish"])
