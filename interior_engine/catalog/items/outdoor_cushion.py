"""S1 slot 62: outdoor bench cushion with segmented foam and tie straps.

2026-11-14 form QA r1b: the pad is three separately filled, crowned channels (closed
superellipsoid upholstery from _soft.puffed with self-fabric welts on both seams), so the
channels read as real stitched compartments, corners are soft and the top is domed. The
four ties are thin fabric ribbons that leave the rear seam, fold down over the edge and lie
on the bench in soft curls, never rigid sticks.
"""
import math
import bmesh
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._soft import puffed
from interior_engine.catalog.items._decor import mesh_object

def _fix_normals(ob):
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    return ob

def _ribbon(V,F,pts,width,thick):
    """Flat fabric tape along pts (cm, path mostly in a vertical plane), closed box section."""
    n=len(pts);base=len(V)
    for i,(x,y,z) in enumerate(pts):
        a=pts[max(i-1,0)];b=pts[min(i+1,n-1)]
        tx,ty,tz=b[0]-a[0],b[1]-a[1],b[2]-a[2]
        L=math.sqrt(tx*tx+ty*ty+tz*tz) or 1.0
        tx,ty,tz=tx/L,ty/L,tz/L
        # width along X (horizontal, across the tape); thickness normal = t x X
        nx,ny,nz=0.0,tz,-ty
        nl=math.sqrt(ny*ny+nz*nz) or 1.0;ny,nz=ny/nl,nz/nl
        for sx,sn in ((-1,-1),(1,-1),(1,1),(-1,1)):
            V.append((x+sx*width/2,y+sn*ny*thick/2,z+sn*nz*thick/2))
    for i in range(n-1):
        a,b=base+4*i,base+4*(i+1)
        for k in range(4):
            F.append((a+k,a+(k+1)%4,b+(k+1)%4,b+k))
    F.append((base+3,base+2,base+1,base));e=base+4*(n-1);F.append((e,e+1,e+2,e+3))

def generate(p):
    w,d,h=float(p["width"]),float(p["depth"]),float(p["height"])
    o=root("outdoor_cushion_bench")
    m=p["fabric"]
    gap=.6;n=3
    cw=(w-(n-1)*gap)/n
    for i in range(n):
        x=-w/2+cw/2+i*(cw+gap)
        puffed(o,"channel_%d"%i,(cw,d,h),(x,0,h/2),m,.07,i*2.3+.7,welts=(7,21),welt_r=.38)
    # Stitched seam between channels: a slim self-fabric bridge low in the gap (one piece pad).
    V,F=[],[]
    for i in range(1,n):
        x=-w/2+i*(cw+gap)-gap/2
        _ribbon(V,F,[(x,-d/2+3,h*.22),(x,d/2-3,h*.22)],gap+.9,h*.35)
    _fix_normals(mesh_object(o,"channel_stitch_bridges",V,F,[m],smooth=False))
    # Four soft ties: two at each rear corner, folding over the rear edge and lying on the bench.
    V,F=[],[]
    for side in (-1,1):
        for k,(L,curl) in enumerate(((16,5.0),(13,-4.0))):
            x0=side*(w/2-6.5)+(k-.5)*3.2
            y0=d/2-1.5;z0=h*.48
            pts=[(x0,y0,z0),(x0,y0+1.6,z0-.3),(x0,y0+2.6,z0*.55),(x0,y0+3.0,.9),(x0,y0+3.6,.25)]
            for j in range(1,7):
                t=j/6
                pts.append((x0+side*curl*math.sin(t*math.pi*.8)*t,y0+3.6+L*t,.18+.05*math.sin(t*math.pi)))
            _ribbon(V,F,pts,2.2,.22)
    _fix_normals(mesh_object(o,"tie_ribbons",V,F,[m],smooth=False))
    set_dynamic(o,component_rules={"topology":"three crowned welted channels, stitched bridges, four soft fabric ties",
        "material_slots":{"shell":m,"welts":m,"ties":m},"stretch_zone":["width","depth"]})
    return o

def install(register):
    w,d,h=130,45,8
    ps={"width":number("width",w,90,180,"Bench pad width cm"),
        "depth":number("depth",d,35,65,"Bench pad depth cm"),
        "height":number("height",h,5,13,"Foam and shell thickness cm"),
        "fabric":choice("linen",["linen","cotton","velvet"],"Outdoor-look upholstery finish")}
    md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"surface","role":"seating_accessory","clearance_cm":{"front":0,"side":0,"behind":0},
        "support_surfaces":[],"description":"Three-channel bench pad with four independent securing ties and contrast edge piping; no weather certification."}
    register("outdoor_cushion","bench",generate,ps,md,
        [{"relation":"surface","description":"Rest on bench seat and tie to its frame."}],
        catalog_label_params=["width","depth","height","fabric"])
