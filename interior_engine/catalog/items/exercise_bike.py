"""Independent S1 parametric form exercise_bike/recumbent, Windows slots 111-120.

2026-11-14 form QA round 2: the bike was a floating office seat, a disc and a console on a stick
over loose floor rods. It is now one connected recumbent frame (bike runs along X, rider faces +X):
front and rear floor stabilisers with rubber end caps, a low main beam welded to both, a seat post
with slider sleeve carrying a padded seat and a reclined backrest on a support strut, side grab
handles under the seat, a flywheel shroud (finish) on the front of the beam with crank axle,
crank arms and strapped pedals, and a console mast rising from the shroud to a tilted console
with handlebar and rubber grips. Everything touches its neighbour; all in cm, deterministic.
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root,cube,cylinder,soft
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_111_120 as base
from interior_engine.catalog.items.lamp import rod
from interior_engine.catalog.items._casework import set_dynamic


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


def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("exercise_bike_recumbent")
    fr="metal_dark"
    rs=3.5                                     # stabiliser tube radius
    xr,xf=-w/2+rs,w/2-rs
    for k,x in (("rear",xr),("front",xf)):
        _cyl_y(o,"%s_stabiliser"%k,rs,d-4,(x,0,rs),fr)
        for sy in (-1,1):
            _cyl_y(o,"%s_end_cap_%d"%(k,sy),rs+.3,2,(x,sy*(d/2-1),rs),"rubber_black",32,3)
    # main beam: rear stabiliser -> under the seat -> shroud
    zb=2*rs+4.0                                 # beam centre height (beam 8 tall sits on stabilisers)
    cube(o,"main_beam",(w*.62,7,8),(xr+w*.31,0,zb),fr,bevel_mm=4)
    xs=-w*.17                                   # seat centre x
    xa,za=w*.25,max(32.0,h*.30)                 # crank axle
    shr=min(21.0,za-zb+2)                       # flywheel shroud radius
    beam_end=xr+w*.62
    _beam(o,"front_riser",(beam_end-6,0,zb),(xa,0,za-shr*.4),(7,8),fr)
    _beam(o,"front_leg",(xa+shr*.5,0,za-shr*.75),(xf,0,2*rs+1),(7,6),fr)
    # flywheel shroud (finish), crank axle, cranks, pedals
    _cyl_y(o,"flywheel_shroud",shr,13,(xa,0,za),m,96,8)
    for sy in (-1,1):
        _cyl_y(o,"shroud_cover_%d"%sy,shr*.55,.8,(xa,sy*6.9,za),"metal_light",64,2)
    _cyl_y(o,"crank_axle",1.6,22,(xa,0,za),"stainless",24,1)
    crank=17.0;ang=math.radians(35)
    for sy,sg in ((-1,1),(1,-1)):
        px,pz=xa+sg*crank*math.cos(ang),za+sg*crank*math.sin(ang)
        y=sy*10
        _beam(o,"crank_arm_%d"%sy,(xa,y,za),(px,y,pz),(1.6,3.2),"stainless",4)
        _cyl_y(o,"pedal_spindle_%d"%sy,.8,5,(px,sy*12.5,pz),"stainless",16,.5)
        cube(o,"pedal_%d"%sy,(11,8,2.4),(px,sy*18.5,pz),"rubber_black",bevel_mm=4)
        cube(o,"pedal_strap_%d"%sy,(5,8.6,3.2),(px+1.5,sy*18.5,pz+2.3),"leather_black",bevel_mm=6)
    # seat post with slider sleeve, seat pan, backrest on a support strut
    seat_top=max(48.0,h*.46)
    cube(o,"seat_slider_sleeve",(18,9,5),(xs,0,zb+6.5),"metal_light",bevel_mm=4)
    cube(o,"seat_post",(7,7,seat_top-9-zb-9),(xs,0,(zb+9+seat_top-9)/2),fr,bevel_mm=3)
    cube(o,"seat_frame",(34,30,2.5),(xs,0,seat_top-9.5),fr,bevel_mm=3)
    soft(o,"seat_cushion",(40,min(48,d*.72),8.5),(xs,0,seat_top-4.25),"leather_black",round_cm=3.5)
    th=math.radians(-24)                        # backrest recline (top toward -X)
    bh=min(54.0,h-seat_top-4)
    bx0,bz0=xs-21,seat_top-2                    # backrest bottom edge (behind the seat)
    ux,uz=-math.sin(-th),math.cos(th)           # backrest up-vector in XZ
    bc=(bx0+ux*bh/2,0,bz0+uz*bh/2)
    back=soft(o,"backrest_cushion",(8,min(46,d*.70),bh),bc,"leather_black",round_cm=3.5)
    back.rotation_euler[1]=th
    shell=cube(o,"backrest_shell",(2,min(42,d*.64),bh-6),(bc[0]-4.5*math.cos(th),0,bc[2]+4.5*math.sin(th)),fr,bevel_mm=6)
    shell.rotation_euler[1]=th
    _beam(o,"backrest_strut",(xs-12,0,zb+4),(bc[0]-5.5*math.cos(th)+ux*2,0,bc[2]+5.5*math.sin(th)+uz*2),(6,5),fr)
    # side grab handles under the seat
    cube(o,"handle_crossbar",(4,min(54,d*.82),4),(xs+4,0,seat_top-12),fr,bevel_mm=3)
    for sy in (-1,1):
        yy=sy*(min(54,d*.82)/2-2)
        cube(o,"handle_arm_%d"%sy,(22,4,4),(xs+13,yy,seat_top-12),fr,bevel_mm=3)
        rod(o,"side_grip_%d"%sy,(xs+16,yy,seat_top-12),(xs+30,yy,seat_top-12),2.1,2.1,"rubber_black",24,.8)
    # console mast, console, handlebar
    top=h
    cx,cz=w*.37,top-8.5
    _beam(o,"console_mast",(xa+shr*.35,0,za+shr*.8),(cx-1,0,cz-6),(5,5),fr)
    tilt=math.radians(30)
    con=cube(o,"console_housing",(6,26,14),(cx,0,cz),fr,bevel_mm=8)
    con.rotation_euler[1]=tilt
    nx,nz=-math.cos(tilt),math.sin(tilt)        # console face normal (toward the rider, up)
    scr=cube(o,"console_display",(.4,18,9),(cx+nx*3.1,0,cz+nz*3.1),"ceramic_charcoal",bevel_mm=1)
    scr.rotation_euler[1]=tilt
    hb_z=cz-12;hb_x=cx-3
    _cyl_y(o,"handlebar",1.6,44,(hb_x,0,hb_z),fr,24,1)
    for sy in (-1,1):
        _beam(o,"handlebar_drop_%d"%sy,(hb_x,sy*21,hb_z),(hb_x-9,sy*21,hb_z-10),(3.2,3.2),fr)
        rod(o,"handlebar_grip_%d"%sy,(hb_x-3,sy*21,hb_z-3.3),(hb_x-9,sy*21,hb_z-10),2.0,2.0,"rubber_black",24,.8)
    set_dynamic(o,component_rules={"topology":"connected recumbent cycle: stabilisers, main beam, seat post, reclined backrest, flywheel shroud, cranks and pedals, console mast and handlebar",
                                   "material_slots":{"frame":"metal_dark","shroud":m,"upholstery":"leather_black","grips":"rubber_black"}},
                support_surfaces=[])
    return o


def install(register):
    w,d,h=145,65,110
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for exercise_bike/recumbent; reference asset only, no safety certification."}
    register("exercise_bike","recumbent",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
