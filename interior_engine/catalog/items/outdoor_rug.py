"""S1 ranked new parametric Form 94, distinct mechanism: outdoor_rug/rect.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to _win_batch_94_100).
Flat-woven jute-look outdoor rug: a thin backing body whose whole field is covered by a
real basket-weave relief (alternating 7.5 cm blocks of horizontal / vertical cords, one mesh),
cream bound edges on the long sides with a clay accent stripe, whipped cord ends and dense
knotted tassel fringe lying flat on the floor along both short ends (inside the bbox).
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.items._decor import mesh_object,add_sweep
from interior_engine.catalog.items._casework import set_dynamic

FIN=("jute_rug","wool_rug","oak","walnut","lacquer_sage","metal_dark","stainless","terracotta","lacquer_cream")

def generate(p):
    w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    o=root("outdoor_rug_rect")
    fl=min(6.0,w*.035)            # fringe length (inside the declared width)
    bw=w-2*fl                     # woven body length
    base_t=h*.45
    cube(o,"woven_backing",(bw,d,base_t),(0,0,base_t/2),m,bevel_mm=2.0)
    # Basket weave relief: blocks alternate cord direction like a checkerboard.
    border=5.0
    fx0,fx1=-bw/2+2.0,bw/2-2.0
    fy0,fy1=-d/2+border,d/2-border
    blk=7.5
    nbx=max(1,int(round((fx1-fx0)/blk)));nby=max(1,int(round((fy1-fy0)/blk)))
    bx=(fx1-fx0)/nbx;by=(fy1-fy0)/nby
    cords=6
    rc=min(.62,(h-base_t)*.5+.05)
    zc=h-rc-.04
    V,F,FM=[],[],[]
    for i in range(nbx):
        for j in range(nby):
            x0=fx0+i*bx;y0=fy0+j*by
            if (i+j)%2==0:   # cords along X
                pitch=by/cords
                for k in range(cords):
                    y=y0+pitch*(k+.5)
                    add_sweep(V,F,FM,0,[(x0+.15,y,zc),(x0+bx*.5,y,zc+.04),(x0+bx-.15,y,zc)],[rc*.85,rc,rc*.85],sides=5)
            else:            # cords along Y
                pitch=bx/cords
                for k in range(cords):
                    x=x0+pitch*(k+.5)
                    add_sweep(V,F,FM,0,[(x,y0+.15,zc),(x,y0+by*.5,zc+.04),(x,y0+by-.15,zc)],[rc*.85,rc,rc*.85],sides=5)
    mesh_object(o,"basket_weave_field",V,F,[m],smooth=True)
    # Long-side bound edges (cream) with a clay accent stripe inside them.
    for s in (-1,1):
        cube(o,"bound_edge_%s"%("f" if s<0 else "b"),(bw,border-1.2,h*.9),(0,s*(d/2-(border-1.2)/2),h*.45),"wool_rug",bevel_mm=2.5)
        cube(o,"accent_stripe_%s"%("f" if s<0 else "b"),(bw-4,1.2,h*.85),(0,s*(d/2-border+.6),h*.425),"wool_rug_clay",bevel_mm=1.5)
    # Whipped short ends and dense knotted fringe: tassels every ~1.5 cm, 3 strands each, lying flat.
    V,F,FM=[],[],[]
    nt=max(8,int(d/1.5))
    for s in (-1,1):
        xe=s*bw/2
        add_sweep(V,F,FM,0,[(xe,-d/2+.6,h*.5),(xe,d/2-.6,h*.5)],[h*.5,h*.5],sides=8)
        for t in range(nt):
            y=-d/2+1.0+(d-2.0)*(t+.5)/nt
            knot=(xe+s*.9,y,.42)
            add_sweep(V,F,FM,0,[(xe-s*.2,y,h*.45),knot],[.28,.36],sides=6)
            for q in (-1,0,1):
                wob=.25*math.sin(t*1.7+q*2.1)
                tip=(xe+s*(fl-.3),y+q*.35+wob,.2)
                mid=(xe+s*fl*.55,y+q*.22+wob*.5,.24)
                add_sweep(V,F,FM,0,[knot,mid,tip],[.2,.17,.13],sides=5)
    mesh_object(o,"whipped_ends_and_fringe",V,F,["linen_oat"],smooth=True)
    set_dynamic(o,support_surfaces=[],component_rules={"textile":"basket-weave relief field, bound long edges, knotted fringe on short ends",
        "material_slots":{"field":m,"edges":"wool_rug","accent":"wool_rug_clay","fringe":"linen_oat"},"usage":"outdoor rug, visual only"})
    return o

def install(register):
    w,d,h=180,122,1.9
    params={
        "width":number("width",w,round(w*.82,1),round(w*1.18,1),"Physical assembled width in cm"),
        "depth":number("depth",d,round(d*.82,1),round(d*1.18,1),"Physical assembled depth in cm"),
        "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Physical assembled height in cm"),
        "finish":choice("jute_rug",FIN,"Existing PBR finish for primary material")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
       "mount":"floor","role":"outdoor_garden",
       "clearance_cm":{"front":40,"side":10,"behind":10},"support_surfaces":[],
       "description":"outdoor_rug/rect, independent functional geometry with component identities and material slots. No building-code/structural certification."}
    register("outdoor_rug","rect",generate,params,metadata,
        [{"relation":"floor","description":"Observe independent mounting and access requirements; reference-scale asset only."}],
        catalog_label_params=["width","depth","height","finish"])
