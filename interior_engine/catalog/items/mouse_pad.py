"""Independent S1 parametric form mouse_pad/standard, Windows slots 121-130.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to _win_batch_121_130).
One soft cloth pad (no stacked plates): a single rounded-corner body in woven fabric whose
rim is wrapped by a continuous round stitched binding (closed tube, welded ring), so the edge
reads as a soft overlocked cloth border rather than a rigid layered board.
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items._casework import set_dynamic

FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")
# 2026-11-16 batch1 QA (sage tile with a pixelated checker, 0.98 cm cushion slab, thick dark rim):
# dark fine-woven cloth top and a slim overlocked binding.
# 2026-11-17 repair r3 (still a 0.98 cm cushion, 2.3 mm thread weave read as a pixelated checker,
# binding read as a thick rim): this unpublished Form's thickness contract is migrated to a real
# cloth pad (default 0.4 cm, range 0.3-0.5 cm); the top is a dense micro-weave cloth (sub-mm
# fibre noise instead of the 2.3 mm thread bands) and the binding is a ~1.5 mm stitched seam
# whose outer edge is exactly the bbox edge.
TOP="woven_binding_ink"; BIND="cable_dark"

def _rrect(w,d,rc,seg=6):
    pts=[]
    for cx,cy,a0 in ((w/2-rc,d/2-rc,0),(-w/2+rc,d/2-rc,90),(-w/2+rc,-d/2+rc,180),(w/2-rc,-d/2+rc,270)):
        for k in range(seg+1):
            a=math.radians(a0+90*k/seg)
            pts.append((cx+rc*math.cos(a),cy+rc*math.sin(a)))
    return pts

def generate(p):
    w,d,h=float(p["width"]),float(p["depth"]),float(p["height"])
    o=root("mouse_pad_standard")
    rb=min(.16,h*.4)             # binding seam radius (slim overlock seam)
    ro=rb*.45                    # horizontal half-width of the flattened seam
    rc=min(2.0,min(w,d)*.08)     # corner radius
    body_t=h-.03                 # cloth top sits just under the binding crown
    # Body: rounded-rect prism, inset so the binding's outer edge equals the bbox.
    path=_rrect(w-2*ro,d-2*ro,max(.3,rc-ro))
    n=len(path)
    V=[(x,y,0.0) for x,y in path]+[(x,y,body_t) for x,y in path]
    F=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    for i in range(n):
        j=(i+1)%n
        F.append((i,j,n+j,n+i))
    mesh_object(o,"cloth_body",V,F,[TOP],smooth=False,bevel_mm=.6)
    # Stitched binding: welded closed ring tube following the rounded outline (outward normals).
    # The binding wraps the full edge height (floor to crown) so no layer edge is exposed.
    sides=10;BV=[];BF=[]
    zc=h/2;rv=h/2
    for i in range(n):
        x,y=path[i]
        px,py=path[i-1];qx,qy=path[(i+1)%n]
        tx,ty=qx-px,qy-py;L=math.hypot(tx,ty) or 1.0
        nx,ny=ty/L,-tx/L          # outward for a counter-clockwise path
        for k in range(sides):
            a=2*math.pi*k/sides
            BV.append((x+nx*ro*math.cos(a),y+ny*ro*math.cos(a),zc+rv*math.sin(a)))
    for i in range(n):
        j=(i+1)%n
        for k in range(sides):
            kk=(k+1)%sides
            BF.append((i*sides+k,j*sides+k,j*sides+kk,i*sides+kk))
    mesh_object(o,"stitched_binding",BV,BF,[BIND],smooth=True)
    set_dynamic(o,component_rules={"topology":"single woven cloth body with a continuous welded stitched binding",
        "material_slots":{"cloth":TOP,"binding":BIND}},support_surfaces=[])
    return o

def install(register):
    w,d,h=30,24,.4
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,.3,.5,"Cloth pad thickness cm (real cloth pads are 0.3-0.5 cm)"),
            "finish":choice("oak",FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for mouse_pad/standard; reference asset only, no safety certification."}
    register("mouse_pad","standard",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
