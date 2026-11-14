"""Independent S1 parametric form exercise_mat/fitness, Windows slots 121-130.

2026-11-14 form QA round 2: the mat was a flat slab with painted lines, loose dark end strips and
a stray disc lying on it. It is now one foam body with a deep rounded edge (soft roundover on all
edges and corners) and a real embossed grip texture: a field of low transverse ribs (one joined
mesh, 2.2 mm relief) inset from the edge, plus a raised centre alignment band. Strips and disc
are removed. Material colour unchanged (lacquer_sage). Deterministic.
"""
from interior_engine.catalog.modeling import root,soft
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_121_130 as base
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items._casework import set_dynamic

MAT="lacquer_sage"


def _box(V,F,c,s):
    x,y,z=c;a,b,e=s[0]/2,s[1]/2,s[2]/2
    k=len(V)
    V+=[(x-a,y-b,z-e),(x+a,y-b,z-e),(x+a,y+b,z-e),(x-a,y+b,z-e),
        (x-a,y-b,z+e),(x+a,y-b,z+e),(x+a,y+b,z+e),(x-a,y+b,z+e)]
    F+=[(k+0,k+3,k+2,k+1),(k+4,k+5,k+6,k+7),(k+0,k+1,k+5,k+4),
        (k+1,k+2,k+6,k+5),(k+2,k+3,k+7,k+6),(k+3,k+0,k+4,k+7)]


def generate(p):
    w,d,h=p["width"],p["depth"],p["height"]
    o=root("exercise_mat_fitness")
    relief=min(.22,h*.12)
    t=h-relief                                  # foam body thickness
    soft(o,"foam_body",(w,d,t),(0,0,t/2),MAT,round_cm=t*.45)
    inset=max(3.0,t*2.5)
    V=[];F=[]
    pitch=1.6;rw=.75
    n=int((w-2*inset)/pitch)
    x0=-(n-1)*pitch/2
    band=d*.06                                   # centre alignment band (no ribs under it)
    for i in range(n):
        x=x0+i*pitch
        for sy in (-1,1):
            yl=(d/2-inset+band/2+.6)/2*sy
            ln=d/2-inset-band/2-.6
            _box(V,F,(x,yl,t+relief/2-.05),(rw,ln,relief+.1))
    _box(V,F,(0,0,t+relief/2-.05),(w-2*inset,band,relief+.1))
    mesh_object(o,"embossed_grip_texture",V,F,[MAT],smooth=False,bevel_mm=.6)
    set_dynamic(o,component_rules={"topology":"rounded foam exercise mat with embossed transverse grip ribs and centre alignment band",
                                   "material_slots":{"main":MAT}},
                support_surfaces=[])
    return o


def install(register):
    w,d,h=180,65,2
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for exercise_mat/fitness; reference asset only, no safety certification."}
    register("exercise_mat","fitness",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
