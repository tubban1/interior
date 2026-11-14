"""Independent S1 parametric form computer_station/cabinet, Windows slots 111-120.

2026-11-14 form QA round 2: standalone generator (no longer forwards to the shared batch
builder). The previous build was an open bookcase with a hutch box facing backwards, loose
white/black bars spanning the openings and a free-standing divider. Now it is a closed computer
armoire: floor-standing side panels, top, bottom on a recessed plinth and a full back panel;
two upper doors with pulls close the top storage; an open monitor bay sits above a desk-height
work surface with a cable grommet; below it a keyboard tray rides on runners fixed to the left
side panel and a full-height divider; the right bay has a front-facing drawer and a vented CPU
door. Every part touches the carcass. Front faces -Y. All parts inside the declared bbox.
Visual reference only, no safety claim.
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items import _win_batch_111_120 as base


def _board(o,n,size,center,mat,bev=1.5):
    return cube(o,n,size,center,mat,bevel_mm=bev)


def _pull(o,n,x,z,yf,length,vertical=False):
    # bar pull: two posts and a bar; projects 2 cm in front of the door plane yf
    for k,s in enumerate((-1,1)):
        px,pz=(x,z+s*length/2) if vertical else (x+s*length/2,z)
        cube(o,"%s_post_%d"%(n,k),(.9,1.5,.9),(px,yf-.75,pz),"metal_dark",bevel_mm=.8)
    a=(x,yf-1.4,z-length/2-1.0) if vertical else (x-length/2-1.0,yf-1.4,z)
    b=(x,yf-1.4,z+length/2+1.0) if vertical else (x+length/2+1.0,yf-1.4,z)
    line(o,n+"_bar",[a,b],6,"metal_dark")


def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("computer_station_cabinet")
    yf=-d/2+2.0                       # carcass front plane; pulls project to -d/2
    yb=d/2
    cd=yb-yf;cy=(yf+yb)/2
    st=2.2;tt=2.5;bt=2.2;plinth=8.0
    iw=w-2*st
    xl=-w/2+st;xr=w/2-st              # inner faces of the side panels
    for s in (-1,1):
        _board(o,"side_panel_%s"%("left" if s<0 else "right"),(st,cd,h-tt),(s*(w/2-st/2),cy,(h-tt)/2),m)
    _board(o,"top_panel",(w,cd,tt),(0,cy,h-tt/2),m)
    _board(o,"back_panel",(iw+.4,1.2,h-tt-plinth+.2),(0,yb-.6,plinth+(h-tt-plinth+.2)/2),m)
    _board(o,"bottom_panel",(iw+.4,cd-1.2,bt),(0,cy-.6,plinth+bt/2),m)
    _board(o,"recessed_plinth",(iw+.4,2.0,plinth),(0,yf+3.0,plinth/2),m)
    zb=plinth+bt                       # top of the bottom panel
    # desk-height work surface and the monitor shelf / upper storage floor
    z_desk=min(h*.47,76.0)
    dk=2.5
    _board(o,"work_surface",(iw+.4,cd-1.2,dk),(0,cy-.6,z_desk-dk/2),m)
    cylinder(o,"cable_grommet",2.0,.3,(xr-8.0,yb-6.0,z_desk+.1),"cable_dark",vertices=32,bevel_mm=0)
    z_up=max(h*.74,z_desk+40.0)
    _board(o,"upper_storage_floor",(iw+.4,cd-1.2,dk),(0,cy-.6,z_up-dk/2),m)
    _board(o,"monitor_bay_shelf",(iw+.4,cd*.45,2.0),(0,yb-1.2-cd*.45/2,z_desk+(z_up-dk-z_desk)*.62),m)
    # two upper doors
    gap=.3
    dz0=z_up-dk+gap;dz1=h-tt-gap
    dw=(iw-3*gap)/2
    for s in (-1,1):
        x=s*(gap/2+dw/2)
        _board(o,"upper_door_%s"%("left" if s<0 else "right"),(dw,2.0,dz1-dz0),(x,yf+1.0,(dz0+dz1)/2),m)
        _pull(o,"upper_door_pull_%s"%("l" if s<0 else "r"),s*(gap/2+3.5),dz0+(dz1-dz0)*.25,yf,min(14.0,(dz1-dz0)*.3),vertical=True)
    # lower section: full-height divider, keyboard bay (left) and CPU bay (right)
    xd=xr-max(iw*.36,26.0)
    _board(o,"bay_divider",(2.0,cd-1.2,z_desk-dk-zb+.2),(xd,cy-.6,zb-.1+(z_desk-dk-zb+.2)/2),m)
    run_z=z_desk-dk-5.0
    run_d=cd*.70
    for x,tag in ((xl+.6,"left"),(xd-1.0-.6,"right")):
        cube(o,"tray_runner_%s"%tag,(1.2,run_d,2.0),(x,yf+run_d/2+1.0,run_z),"stainless",bevel_mm=.5)
    tray_w=(xd-1.0-1.2)-(xl+1.2)
    tray_x=(xl+1.2+xd-1.0-1.2)/2
    _board(o,"keyboard_tray",(tray_w,run_d,1.8),(tray_x,yf+run_d/2+1.0,run_z),m)
    _board(o,"keyboard_tray_lip",(tray_w,1.6,3.6),(tray_x,yf+1.8,run_z+.9),m)
    # right bay: front drawer under the work surface, vented CPU door below
    rx0=xd+1.0;rx1=xr
    rw=rx1-rx0;rcx=(rx0+rx1)/2
    dr_h=14.0
    shelf_z=z_desk-dk-dr_h-2*gap
    _board(o,"drawer_runner_shelf",(rw+.2,cd-1.2,1.8),(rcx,cy-.6,shelf_z-.9),m)
    _board(o,"drawer_front",(rw-2*gap,2.0,dr_h),(rcx,yf+1.0,shelf_z+gap+dr_h/2),m)
    _pull(o,"drawer_pull",rcx,shelf_z+gap+dr_h*.55,yf,min(12.0,rw*.4))
    cz0=zb+gap;cz1=shelf_z-1.8-gap
    _board(o,"cpu_door",(rw-2*gap,2.0,cz1-cz0),(rcx,yf+1.0,(cz0+cz1)/2),m)
    nv=max(4,int((cz1-cz0)*.35/2.2))
    for i in range(nv):
        cube(o,"cpu_door_vent_%02d"%i,(rw*.62,.12,.9),(rcx,yf-.04,cz1-5.0-i*2.2),"rubber_black",bevel_mm=0)
    _pull(o,"cpu_door_pull",rx0+3.5,(cz0+cz1)/2+6.0,yf,min(12.0,(cz1-cz0)*.25),vertical=True)
    set_dynamic(o,component_rules={"topology":"closed computer armoire: back panel, upper doors, monitor bay, desk-height work surface, keyboard tray on runners, drawer and vented CPU door",
                                   "material_slots":{"main":m,"hardware":"metal_dark","runners":"stainless"}},support_surfaces=[])
    return o


def install(register):
    w,d,h=100,65,155
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for computer_station/cabinet; reference asset only, no safety certification."}
    register("computer_station","cabinet",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
