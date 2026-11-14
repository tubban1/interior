"""Independent S1 parametric form mosquito_net/door, Windows slots 121-130.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to _win_batch_121_130).
Double-leaf insect-screen door in a closed outer frame: two jambs, header and a low bottom
threshold rail. Each leaf is a complete frame (stiles, top / kick / bottom rails, finish
selectable) that runs from the threshold to the header, so the two meeting stiles close the
centre; a fine dark fibreglass fly-screen (0.8 cm pitch strands, one mesh per leaf) fills
each opening top to bottom. Magnetic meeting strip, pull handles and jamb hinges.
"""
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._decor import mesh_object,add_sweep
from interior_engine.catalog.items._casework import set_dynamic

FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")
FRAME="metal_dark"; SCREEN="cable_dark"

def _screen(o,part,x0,x1,z0,z1,y,pitch=.8,r=.05):
    V,F,FM=[],[],[]
    nx=max(2,int(round((x1-x0)/pitch)));nz=max(2,int(round((z1-z0)/pitch)))
    for i in range(nx+1):
        x=x0+(x1-x0)*i/nx
        add_sweep(V,F,FM,0,[(x,y-r*.6,z0),(x,y-r*.6,z1)],[r,r],sides=4)
    for j in range(nz+1):
        z=z0+(z1-z0)*j/nz
        add_sweep(V,F,FM,0,[(x0,y+r*.6,z),(x1,y+r*.6,z)],[r,r],sides=4)
    return mesh_object(o,part,V,F,[SCREEN],smooth=False)

def generate(p):
    w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    o=root("mosquito_net_door")
    jw=4.0; jd=5.0; hh=6.0; th=2.0
    # Outer fixed frame: jambs, header and threshold (closed rectangle).
    for s in (-1,1):
        cube(o,"jamb_%s"%("l" if s<0 else "r"),(jw,jd,h),(s*(w/2-jw/2),0,h/2),FRAME,bevel_mm=1.5)
    cube(o,"header",(w-2*jw+.2,jd,hh),(0,0,h-hh/2),FRAME,bevel_mm=1.5)
    cube(o,"threshold_rail",(w-2*jw+.2,jd,th),(0,0,th/2),FRAME,bevel_mm=1.0)
    # Two leaves filling the opening (3 mm gaps), leaf frame in the selected finish.
    gap=.3
    lx0,lx1=-w/2+jw+gap,w/2-jw-gap
    lz0,lz1=th+gap,h-hh-gap
    lw=(lx1-lx0-gap)/2; lh=lz1-lz0
    st=4.5; rt=6.0; kick_h=8.0; ld=2.6
    for i,s in enumerate((-1,1)):
        tag="l" if s<0 else "r"
        cx=s*(gap/2+lw/2)
        for k,sx in enumerate((-1,1)):
            cube(o,"leaf_%s_stile_%d"%(tag,k),(st,ld,lh),(cx+sx*(lw/2-st/2),0,lz0+lh/2),m,bevel_mm=1.2)
        inner=lw-2*st+.1
        cube(o,"leaf_%s_top_rail"%tag,(inner,ld,rt),(cx,0,lz1-rt/2),m,bevel_mm=1.2)
        cube(o,"leaf_%s_bottom_rail"%tag,(inner,ld,kick_h),(cx,0,lz0+kick_h/2),m,bevel_mm=1.2)
        kz=lz0+lh*.40
        cube(o,"leaf_%s_mid_rail"%tag,(inner,ld*.8,4.0),(cx,0,kz),m,bevel_mm=1.0)
        # Fly screen over the full opening of the leaf (behind the mid rail), fine pitch.
        sx0,sx1=cx-lw/2+st-.3,cx+lw/2-st+.3
        _screen(o,"leaf_%s_fly_screen"%tag,sx0,sx1,lz0+kick_h-.3,lz1-rt+.3,0.0)
        # Pull handle on the meeting stile (both faces).
        hx=cx-s*(lw/2-st/2)
        for face in (-1,1):
            cube(o,"leaf_%s_pull_%d"%(tag,face),(1.4,1.0,12.0),(hx,face*(ld/2+.5),lz0+lh*.47),"brass",bevel_mm=3)
        # Two hinges on the jamb side.
        jx=cx+s*(lw/2+gap/2)
        for k,z in enumerate((lz0+lh*.12,lz1-lh*.12)):
            cylinder(o,"leaf_%s_hinge_%d"%(tag,k),.6,7.0,(jx,ld/2-.2,z),"stainless",vertices=16,bevel_mm=.3)
    # Magnetic meeting strip closing the centre seam, threshold to header.
    cube(o,"magnetic_meeting_strip",(1.2,ld+.6,lh),(0,0,lz0+lh/2),"rubber_black",bevel_mm=.5)
    set_dynamic(o,component_rules={"topology":"closed outer frame with threshold, two framed leaves with full fine fly screens, magnetic centre seam",
        "material_slots":{"leaf_frame":m,"outer_frame":FRAME,"screen":SCREEN}},support_surfaces=[])
    return o

def install(register):
    w,d,h=100,12,210
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for mosquito_net/door; reference asset only, no safety certification."}
    register("mosquito_net","door",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
