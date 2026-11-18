"""Independent S1 parametric form mosquito_net/door, Windows slots 121-130.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to _win_batch_121_130).
Double-leaf insect-screen door in a closed outer frame: two jambs, header and a low bottom
threshold rail. Each leaf is a complete frame (stiles, top / kick / bottom rails, finish
selectable) that runs from the threshold to the header, so the two meeting stiles close the
centre; a fine dark fibreglass fly-screen (one coverage surface per leaf) fills
each opening top to bottom. Magnetic meeting strip, pull handles and jamb hinges.

2026-11-17 repair round 5 (review: screen read as an opaque flat grey panel, heavy near-black
jamb frame, hinges / handles too small to see). Now:
- the fixed frame is a slim 3 cm door lining in the selected timber / lacquer finish (no black
  box); only the low sill is dark metal; a stop bead runs round the lining behind the leaves;
- the fly screen is more open (2 mm pitch, 26 % cover instead of 32 %) and sits in a rebate on
  the front face of each leaf, IN FRONT of the mid rail and two slim guard bars, so those are
  seen dimmed through the mesh from the front and clear from the back: the screen reads as a
  see-through net, not a panel;
- deeper kick rail (14 cm), three 10 cm brass butt-hinge knuckles per leaf on the front face,
  and real D-pull handles (24 cm brass bar on two posts) on both faces of each meeting stile.
"""
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items._casework import set_dynamic

FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")
SILL="metal_dark"; SCREEN="rubber_black"


def _screen(o, part, x0, x1, z0, z1, y):
    # Real open cells: an alpha-only plane vanished in exported/rendered views.
    # Keep strand thickness and pitch fixed in centimetres when the door changes.
    pitch, strand = .2, .028
    vertices, faces = [], []
    def thread(a,b,c,d,e,f):
        n=len(vertices)
        vertices.extend([(a,c,e),(b,c,e),(b,d,e),(a,d,e),
                         (a,c,f),(b,c,f),(b,d,f),(a,d,f)])
        faces.extend(tuple(n+i for i in face) for face in
                     [(3,2,1,0),(4,5,6,7),(0,1,5,4),
                      (1,2,6,5),(2,3,7,6),(3,0,4,7)])
    for i in range(int((x1-x0)/pitch)+1):
        x=x0+i*pitch
        if x1-x < strand*.1:continue
        thread(x,min(x+strand,x1),y-strand,y,z0,z1)
    for i in range(int((z1-z0)/pitch)+1):
        z=z0+i*pitch
        if z1-z < strand*.1:continue
        thread(x0,x1,y,y+strand,z,min(z+strand,z1))
    ob=mesh_object(o,part,vertices,faces,[SCREEN],smooth=False)
    ob['screen_pitch_cm']=pitch
    ob['screen_strand_cm']=strand
    return ob


def generate(p):
    w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    o=root("mosquito_net_door")
    jw=3.0; jd=d; hh=3.0; th=1.5
    # Fixed door lining: jambs and head in the leaf finish, low metal sill (closed rectangle).
    for s in (-1,1):
        cube(o,"jamb_%s"%("l" if s<0 else "r"),(jw,jd,h),(s*(w/2-jw/2),0,h/2),m,bevel_mm=1.5)
    cube(o,"header",(w-2*jw+.2,jd,hh),(0,0,h-hh/2),m,bevel_mm=1.5)
    cube(o,"threshold_rail",(w-2*jw+.2,jd,th),(0,0,th/2),SILL,bevel_mm=1.0)
    # Two leaves filling the opening (3 mm gaps).
    gap=.3
    lx0,lx1=-w/2+jw+gap,w/2-jw-gap
    lz0,lz1=th+gap,h-hh-gap
    lw=(lx1-lx0-gap)/2; lh=lz1-lz0
    st=4.5; rt=6.0; kick_h=14.0; ld=2.6
    # Stop bead on the lining, just behind the closed leaves (sunk 1 mm into the lining).
    sb=1.2; sy=ld/2+.15+sb/2
    for s in (-1,1):
        cube(o,"stop_bead_%s"%("l" if s<0 else "r"),(sb+.1,sb,lz1-th+.2),(s*(w/2-jw-sb/2+.05),sy,(lz1+.2+th)/2),m,bevel_mm=1.0)
    cube(o,"stop_bead_head",(w-2*jw-2*sb+.2,sb,sb+.1),(0,sy,h-hh-sb/2+.05),m,bevel_mm=1.0)
    ys=-ld/2+.5                                  # screen plane: rebate on the front face
    for i,s in enumerate((-1,1)):
        tag="l" if s<0 else "r"
        cx=s*(gap/2+lw/2)
        for k,sx in enumerate((-1,1)):
            cube(o,"leaf_%s_stile_%d"%(tag,k),(st,ld,lh),(cx+sx*(lw/2-st/2),0,lz0+lh/2),m,bevel_mm=1.2)
        inner=lw-2*st+.1
        cube(o,"leaf_%s_top_rail"%tag,(inner,ld,rt),(cx,0,lz1-rt/2),m,bevel_mm=1.2)
        cube(o,"leaf_%s_bottom_rail"%tag,(inner,ld,kick_h),(cx,0,lz0+kick_h/2),m,bevel_mm=1.2)
        # Mid rail and guard bars stand behind the screen (seen through it from the front).
        back_d=1.6; back_y=ld/2-back_d/2-.1    # 1 mm shy of the stile backs (no coplanar faces)
        kz=lz0+lh*.40
        cube(o,"leaf_%s_mid_rail"%tag,(inner,back_d,5.0),(cx,back_y,kz),m,bevel_mm=1.0)
        for k,f in enumerate((.60,.80)):
            cube(o,"leaf_%s_guard_bar_%d"%(tag,k),(inner,1.2,2.0),(cx,ld/2-.75,lz0+lh*f),m,bevel_mm=1.0)
        # Fly screen over the full opening of the leaf, let 3 mm into the frame members.
        sx0,sx1=cx-lw/2+st-.3,cx+lw/2-st+.3
        _screen(o,"leaf_%s_fly_screen"%tag,sx0,sx1,lz0+kick_h-.3,lz1-rt+.3,ys)
        # D-pull handle on the meeting stile, both faces: bar on two posts.
        hx=cx-s*(lw/2-st/2); hz=lz0+lh*.47
        for face in (-1,1):
            ft="front" if face<0 else "back"
            cylinder(o,"leaf_%s_pull_%s_bar"%(tag,ft),.8,24.0,(hx,face*(ld/2+3.2),hz),"brass",vertices=24,bevel_mm=2)
            for k,dz in enumerate((-9.0,9.0)):
                cube(o,"leaf_%s_pull_%s_post_%d"%(tag,ft,k),(1.2,3.5,1.2),(hx,face*(ld/2+1.55),hz+dz),"brass",bevel_mm=2)
        # Three butt-hinge knuckles in the leaf / lining joint, proud of the front face.
        jx=cx+s*(lw/2+gap/2)
        for k,f in enumerate((.10,.50,.90)):
            cylinder(o,"leaf_%s_hinge_%d"%(tag,k),.75,10.0,(jx,-ld/2-.35,lz0+lh*f),"brass",vertices=20,bevel_mm=.5)
    # Magnetic meeting strip closing the centre seam, threshold to header.
    cube(o,"magnetic_meeting_strip",(1.0,ld+.4,lh),(0,0,lz0+lh/2),"rubber_black",bevel_mm=.5)
    set_dynamic(o,component_rules={"topology":"slim door lining with sill and stop bead, two framed leaves with full fine fly screens in front of mid rail and guard bars, magnetic centre seam",
        "material_slots":{"leaf_frame":m,"outer_frame":m,"sill":SILL,"screen":SCREEN,"hardware":"brass"}},support_surfaces=[])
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
              "description":"Double-leaf insect-screen door: slim timber lining, two framed leaves with see-through fly screen, brass pulls and hinges; reference asset only, no safety certification."}
    register("mosquito_net","door",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
