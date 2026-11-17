"""Independent S1 parametric form exercise_mat/fitness, Windows slots 121-130.

2026-11-17 repair round 3 (review: hard glossy lacquer board, 2 cm squared slab edge, faint line
grid with a hard centre stripe, and a separate inset top panel that read as a lid). Now:
- realistic TPE/foam thickness: default 1.0 cm, range 0.6-1.5 cm;
- matte soft-foam material (felt_sage: fine irregular matte texture with a soft sheen), no
  lacquer coat;
- ONE closed foam body: its top face carries the grip emboss directly (no inset panel, no
  separate stripe): wavy transverse ribs (1.6 cm pitch, 1.8 mm deep for the default thickness)
  that fade out into a narrow smooth margin, and a deep rounded top edge on all four sides.
Deterministic, cm.
"""
import math
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_121_130 as base
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items._casework import set_dynamic

MAT="felt_sage"
RIB_PITCH=1.6     # transverse grip rib pitch
WAVE_LEN=6.0      # along-the-width wavelength of the wavy ribs
WAVE_AMP=.35      # lateral sway of each rib


def _edge_axis(L,r,step):
    """Samples from -L/2 to L/2: dense across the rounded edge band r, uniform inside."""
    band=[0,.06,.16,.30,.48,.70,1.0]
    left=[-L/2+r*f for f in band]
    a,b=-L/2+r,L/2-r
    n=max(2,int(math.ceil((b-a)/step)))
    mid=[a+(b-a)*k/n for k in range(1,n)]
    return left+mid+[-v for v in reversed(left)]


def _foam_block(o,part,xs,ys,top,mat):
    nx,ny=len(xs)-1,len(ys)-1
    V=[(x,y,top(x,y)) for x in xs for y in ys]
    N=len(V)
    V+=[(x,y,0.0) for x in xs for y in ys]
    T=lambda i,j:i*(ny+1)+j
    B=lambda i,j:N+i*(ny+1)+j
    F=[(T(i,j),T(i+1,j),T(i+1,j+1),T(i,j+1)) for i in range(nx) for j in range(ny)]
    ntop=len(F)
    F+=[(B(i,j),B(i,j+1),B(i+1,j+1),B(i+1,j)) for i in range(nx) for j in range(ny)]
    for i in range(nx):
        F.append((T(i,0),B(i,0),B(i+1,0),T(i+1,0)))
        F.append((T(i,ny),T(i+1,ny),B(i+1,ny),B(i,ny)))
    for j in range(ny):
        F.append((T(0,j),T(0,j+1),B(0,j+1),B(0,j)))
        F.append((T(nx,j),B(nx,j),B(nx,j+1),T(nx,j+1)))
    ob=mesh_object(o,part,V,F,[mat],smooth=True)
    for k,poly in enumerate(ob.data.polygons):
        if k>=ntop:poly.use_smooth=False       # the low cut side band and underside stay crisp
    return ob


def generate(p):
    w,d,h=p["width"],p["depth"],p["height"]
    o=root("exercise_mat_fitness")
    t=h
    r=min(1.2,max(.5,t*.85))                   # rounded top-edge band width
    side=t*.35                                  # remaining vertical cut at the very edge
    depth=min(.2,t*.18)                         # emboss depth
    margin=1.4                                  # smooth margin before the emboss fades in
    def top(x,y):
        e=min(w/2-abs(x),d/2-abs(y))
        if e<r:                                 # quarter-round roll-off
            q=1-e/r
            return side+(t-side)*math.sqrt(max(0.0,1-q*q))
        f=min(1.0,(e-r)/margin);f=f*f*(3-2*f)
        xp=x+WAVE_AMP*math.sin(2*math.pi*y/WAVE_LEN)
        groove=(.5-.5*math.cos(2*math.pi*xp/RIB_PITCH))**2
        return t-depth*f*groove
    xs=_edge_axis(w,r,.4)
    ys=_edge_axis(d,r,1.2)
    _foam_block(o,"foam_body",xs,ys,top,MAT)
    set_dynamic(o,component_rules={"topology":"single closed TPE foam mat with rounded top edges and integral wavy transverse grip emboss",
                                   "emboss":{"rib_pitch_cm":RIB_PITCH,"depth_cm":round(depth,3),"smooth_margin_cm":margin},
                                   "material_slots":{"main":MAT}},
                support_surfaces=[])
    return o


def install(register):
    w,d,h=180,65,1.0
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,.6,1.5,"Foam thickness cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for exercise_mat/fitness; reference asset only, no safety certification."}
    register("exercise_mat","fitness",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
