"""Independent S1 parametric form child_bed/low, Windows slots 101-110.

2026-11-14 form QA round 2: standalone generator (no longer forwards to the shared batch
builder). The previous build had tall panels on both long sides, low ends (trough/daybed
look), a floor foot detached from the frame and a flat slab mattress. Now the bed runs along X:
a full-height headboard at -X and a lower footboard at +X, each between two corner posts that
are also the legs; two low side rails join the posts, ledger cleats and cross slats carry a
rounded mattress with piping, a pillow sits at the head and a short spindle guard rail on the
back long side (+Y) is fixed to the head post and the side rail. Front long side (-Y) is open
for getting in. All parts inside the declared bbox. Visual reference only, no safety claim.
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,line,soft
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items import _win_batch_101_110 as base


def _board(o,n,size,center,mat):
    return cube(o,n,size,center,mat,bevel_mm=2.0)


def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("child_bed_low")
    post=5.0
    hf=max(h*.62,32.0)                 # footboard post height
    rail_t=2.5;rail_h=12.0;rail_z0=8.0
    rail_top=rail_z0+rail_h
    xh=-w/2+post/2;xf=w/2-post/2
    ys=d/2-post/2
    # corner posts (also the legs) and post caps
    for x,ph,tag in ((xh,h,"head"),(xf,hf,"foot")):
        for y in (-ys,ys):
            side="front" if y<0 else "back"
            _board(o,"%s_post_%s"%(tag,side),(post,post,ph),(x,y,ph/2),m)
    # headboard / footboard panels between their posts, with top rails
    pan_t=2.2
    _board(o,"headboard_panel",(pan_t,d-2*post+.4,h-3-rail_z0),(xh,0,rail_z0+(h-3-rail_z0)/2),m)
    _board(o,"headboard_top_rail",(post-.6,d-2*post+.4,4.0),(xh,0,h-2.0),m)
    _board(o,"footboard_panel",(pan_t,d-2*post+.4,hf-3-rail_z0),(xf,0,rail_z0+(hf-3-rail_z0)/2),m)
    _board(o,"footboard_top_rail",(post-.6,d-2*post+.4,4.0),(xf,0,hf-2.0),m)
    # low side rails joining head and foot posts on both long sides
    rl=w-2*post+.4
    yr=d/2-rail_t/2
    for y in (-yr,yr):
        _board(o,"side_rail_%s"%("front" if y<0 else "back"),(rl,rail_t,rail_h),(0,y,rail_z0+rail_h/2),m)
    # ledger cleats on the inner faces and cross slats resting on them
    cl=2.0
    yc=d/2-rail_t-cl/2
    cleat_top=rail_z0+4.0
    for y in (-yc,yc):
        _board(o,"slat_ledger_%s"%("front" if y<0 else "back"),(rl,cl,cl),(0,y,cleat_top-cl/2),m)
    slat_len=d-2*rail_t
    n=max(8,int((w-2*post)/12))
    pitch=(w-2*post-6)/(n-1)
    for i in range(n):
        x=-w/2+post+3+i*pitch
        cube(o,"bed_slat_%02d"%i,(6.0,slat_len,1.6),(x,0,cleat_top+.8),"oak" if m!="oak" else "walnut",bevel_mm=1.0)
    # rounded mattress with piping, sitting on the slats between the posts and rails
    mz0=cleat_top+1.6
    mt=12.0
    mw=w-2*post-.8
    md=d-2*rail_t-.8
    soft(o,"mattress",(mw,md,mt),(0,0,mz0+mt/2),"linen_oat",round_cm=4.0)
    # piping follows the soft-bevel cross-section: 1.4 cm below the top / above the bottom the
    # 4 cm roundover is inset ~0.96 cm with ~3 cm plan-corner radius; piping sits just proud.
    rb=4.0;dz=1.4
    e=rb-math.sqrt(rb*rb-(rb-dz)**2)-.15
    rc=rb-e
    for zz,tag in ((mz0+mt-dz,"top"),(mz0+dz,"bottom")):
        pts=[]
        for cx,cy,a0 in ((mw/2-rb,md/2-rb,0.0),(-mw/2+rb,md/2-rb,90.0),(-mw/2+rb,-md/2+rb,180.0),(mw/2-rb,-md/2+rb,270.0)):
            for j in range(7):
                a=math.radians(a0+j*15.0)
                pts.append((cx+rc*math.cos(a),cy+rc*math.sin(a),zz))
        pts.append(pts[0])
        line(o,"mattress_piping_%s"%tag,pts,3,"linen")
    soft(o,"pillow",(min(30.0,mw*.24),md*.62,8.0),(-w/2+post+.5+min(30.0,mw*.24)/2+2,0,mz0+mt+3.6),"cotton_white",round_cm=3.5)
    # short spindle guard rail on the back long side near the head
    gl=min(w*.42,70.0)
    gx0=xh+post/2-.2
    gx1=gx0+gl
    g_top=min(h-6.0,mz0+mt+16.0)
    _board(o,"guard_top_rail",(gl,2.5,3.0),((gx0+gx1)/2,yr,g_top-1.5),m)
    _board(o,"guard_end_post",(3.0,2.5,g_top-rail_top+.4),(gx1-1.5,yr,rail_top-.2+(g_top-rail_top+.4)/2),m)
    k=max(4,int(gl/11))
    for i in range(1,k):
        x=gx0+i*gl/k
        if x>gx1-4.0:break
        line(o,"guard_spindle_%02d"%i,[(x,yr,rail_top-.3),(x,yr,g_top-2.7)],8,m)
    set_dynamic(o,component_rules={"topology":"low child's bed: head/foot boards on corner-post legs, low side rails, ledger-borne slats, piped mattress, pillow and partial guard rail",
                                   "material_slots":{"frame":m,"mattress":"linen_oat","pillow":"cotton_white"}},support_surfaces=[])
    return o


def install(register):
    w,d,h=155,83,64
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for child_bed/low; reference asset only, no safety certification."}
    register("child_bed","low",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
