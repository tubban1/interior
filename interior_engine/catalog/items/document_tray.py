"""Independent S1 parametric form document_tray/desktop, Windows slots 111-120.

2026-11-14 form QA round 2: three stacked letter trays. Each tray is a real open box: floor,
side walls that slope down toward the front (paper access), full rear wall and a low front lip.
A thin felt liner covers each floor, and the label holder is a recessed brass frame with a card
insert set into the front lip (no loose slabs). The trays stand on four 12 mm riser posts that run
from the floor to the top tray and touch the outside of the side walls. Deterministic.
"""
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_111_120 as base
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items._casework import set_dynamic


def _side_wall(o,name,x,t,y0,y1,z0,hr,hf,run,mat):
    """Side wall prism (thickness t along X) in the YZ plane: full height hr at the rear (y1),
    sloping down to hf at y0+run and staying hf to the front edge y0."""
    poly=[(y0,z0),(y1,z0),(y1,z0+hr),(y0+run,z0+hf),(y0,z0+hf)]
    n=len(poly);V=[];F=[]
    for xx in (x-t/2,x+t/2):
        for y,z in poly:V.append((xx,y,z))
    F.append(tuple(reversed(range(n))))           # -X face
    F.append(tuple(range(n,2*n)))                 # +X face
    for i in range(n):
        j=(i+1)%n
        F.append((i,j,n+j,n+i))
    return mesh_object(o,name,V,F,[mat],smooth=False,bevel_mm=.8)


def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("document_tray_desktop")
    pr=.6                                  # riser post radius
    tw=w-4*pr                              # tray outer width (posts outside the side walls)
    td=d-.4                                # tray depth (label frame stays inside bbox)
    y0,y1=-td/2,td/2
    t=1.0                                  # wall thickness
    hw=min(6.0,h*.26)                      # rear wall height
    hf=2.2                                 # front lip height
    pitch=(h-hw)/2
    for lv in range(3):
        z=lv*pitch
        cube(o,"tray_floor_%d"%lv,(tw,td,.8),(0,0,z+.4),m,bevel_mm=1)
        cube(o,"felt_liner_%d"%lv,(tw-2*t-.2,td-2*t-.2,.12),(0,0,z+.86),"book_cloth_sage",bevel_mm=0)
        for side,x in (("l",-(tw-t)/2),("r",(tw-t)/2)):
            _side_wall(o,"tray_side_%d_%s"%(lv,side),x,t,y0,y1,z+.8,hw-.8,hf-.8,td*.45,m)
        cube(o,"tray_rear_%d"%lv,(tw-2*t,t,hw-.8),(0,y1-t/2,z+.8+(hw-.8)/2),m,bevel_mm=1)
        cube(o,"tray_front_lip_%d"%lv,(tw-2*t,t,hf-.8),(0,y0+t/2,z+.8+(hf-.8)/2),m,bevel_mm=1)
        # Recessed label holder: card insert flush in the lip, brass frame strips proud by 1 mm.
        lw,lh=tw*.28,1.1
        zc=z+.8+(hf-.8)/2
        cube(o,"label_card_%d"%lv,(lw,.15,lh),(0,y0-.02,zc),"book_paper",bevel_mm=0)
        for k,dz in (("top",lh/2+.1),("bottom",-lh/2-.1)):
            cube(o,"label_frame_%s_%d"%(k,lv),(lw+.4,.2,.2),(0,y0-.1,zc+dz),"brass",bevel_mm=0)
        for k,dx in (("left",-lw/2-.1),("right",lw/2+.1)):
            cube(o,"label_frame_%s_%d"%(k,lv),(.2,.2,lh+.4),(dx,y0-.1,zc),"brass",bevel_mm=0)
    top=2*pitch+.8
    for sx in (-1,1):
        for sy in (-1,1):
            x=sx*(tw/2+pr);y=sy*(td/2-3)
            cylinder(o,"riser_post_%s_%s"%(sx,sy),pr,top,(x,y,top/2),"stainless",vertices=24,bevel_mm=.8)
            cylinder(o,"post_cap_%s_%s"%(sx,sy),pr*1.05,.6,(x,y,top+.3),"stainless",vertices=24,bevel_mm=1)
            for lv in (1,2):  # bracket tab under each upper tray floor, touching wall and post
                cube(o,"post_bracket_%d_%s_%s"%(lv,sx,sy),(pr*2+.4,1.6,.5),(x-sx*.2,y,lv*pitch-.25),"stainless",bevel_mm=.5)
    set_dynamic(o,component_rules={"topology":"three open letter trays with sloped sides, felt liners and recessed label holders on four riser posts",
                                   "material_slots":{"main":m,"liner":"book_cloth_sage","posts":"stainless","label":"brass"}},
                support_surfaces=[])
    return o


def install(register):
    w,d,h=35,27,24
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for document_tray/desktop; reference asset only, no safety certification."}
    register("document_tray","desktop",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
