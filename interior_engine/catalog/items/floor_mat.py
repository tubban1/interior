"""Doorway coir floor mat: a woven fibre pile with a low rounded rubber binding.

2026-11-17 repair round 3 (review: field read as smooth blue-grey plastic, ridges were 10 hard
bars like a drain grate stopping 3 cm short of the edges, border was a flat black tray lip
0.8 cm proud of the field). Now:
- the default pile is coir (jute_rug: braided fibre rows with pile bump);
- the fibre field is ONE closed pile mesh whose woven rows run edge to edge: soft rounded rows at
  ridge_pitch with a small braided modulation along each row and a fixed per-vertex fibre
  jitter, and a rounded fall-off where the pile meets the binding;
- the binding is a narrow (2.5 cm default) low rounded rubber bead with rounded corners that
  sits BELOW the pile top (1.0 cm vs 1.66 cm), so it reads as a bound edge, not a tray rim;
- the non-slip backing is hidden under binding and pile (no coplanar outer faces).
Total height stays 1.66 cm for the default parameters.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items._casework import set_dynamic

FIBERS=("jute_rug","linen_oat","fabric_clay","fabric_ink","sofa_fabric")
EDGES=("rubber_black","vinyl_charcoal","woven_binding_ink")

EDGE_H=1.0        # binding bead height
PILE_BASE=1.30    # pile level between rows
ROW_AMP=.36       # woven row relief -> pile top 1.66 cm
EDGE_Z=.90        # pile height where it tucks into the binding
BOTTOM=.35        # pile underside (inside the backing)


def _axis(lo,hi,step):
    n=max(2,int(math.ceil((hi-lo)/step)))
    if n%2:n+=1                                  # even segment count: the centre is a sample
    return [lo+(hi-lo)*k/n for k in range(n+1)]


def _pile_block(o,part,xs,ys,top,z0,mat):
    """Closed heightfield block: top(i,j,x,y) surface over the xs*ys grid, flat bottom z0."""
    nx,ny=len(xs)-1,len(ys)-1
    V=[(x,y,top(i,j,x,y)) for i,x in enumerate(xs) for j,y in enumerate(ys)]
    N=len(V)
    V+=[(x,y,z0) for x in xs for y in ys]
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
        if k>=ntop:poly.use_smooth=False       # crisp underside / tucked side walls
    return ob


def door(p):
    r=root("floor_mat_door")
    w=float(p["width"]);d=float(p["depth"])
    border=float(p["border_width"]); pitch=float(p["ridge_pitch"])
    fabric=p["pile"]; edge=p["edge"]
    # hidden non-slip backing: smaller than the binding outline, so no coplanar outer faces
    cube(r,"non_slip_backing",(w-2*border+1.0,d-2*border+1.0,.4),(0,0,.2),"rubber_black",bevel_mm=1)
    # low rounded rubber binding bead with rounded corners
    for name,side in (("left",-1),("right",1)):
        cube(r,"bound_edge_"+name,(border,d-2*border,EDGE_H),(side*(w-border)/2,0,EDGE_H/2),edge,bevel_mm=4)
    for name,side in (("front",-1),("rear",1)):
        cube(r,"bound_edge_"+name,(w-2*border,border,EDGE_H),(0,side*(d-border)/2,EDGE_H/2),edge,bevel_mm=4)
    for name,sx,sy in (("front_left",-1,-1),("front_right",1,-1),("rear_left",-1,1),("rear_right",1,1)):
        cylinder(r,"bound_edge_corner_"+name,border,EDGE_H,(sx*(w/2-border),sy*(d/2-border),EDGE_H/2),edge,vertices=32,bevel_mm=3)
    # woven coir pile: rows run the full field width and tuck 0.25 cm into the binding
    fw=w-2*border+.5;fd=d-2*border+.5
    count=max(3,int(round(fd/pitch)))
    pa=fd/count                                   # actual row pitch (whole rows edge to edge)
    sub=8                                          # samples per row; the row crest is sample 4
    ys=[-fd/2+pa*k/sub for k in range(count*sub+1)]
    xs=_axis(-fw/2,fw/2,.4)
    braid=1.6;ramp=1.6
    def top(i,j,x,y):
        e=min(fw/2-abs(x),fd/2-abs(y))
        s=min(1.0,max(0.0,e/ramp));s=s*s*(3-2*s)
        row=min(j//sub,count-1);ph=(j-row*sub)/sub
        prof=(.5+.5*math.cos(2*math.pi*(ph-.5)))**1.5
        weave=.88+.12*math.cos(2*math.pi*x/braid+math.pi*(row%2))
        crest=j-row*sub==sub//2
        jitter=0.0 if crest else .07*((math.sin(x*12.9898+y*78.233)*43758.5453)%1.0)
        return EDGE_Z+(PILE_BASE-EDGE_Z)*s+(ROW_AMP*prof*weave-jitter)*s
    _pile_block(r,"fiber_field",xs,ys,top,BOTTOM,fabric)
    set_dynamic(r,component_rules={
        "fixed_parts":["non_slip_backing","bound_edge_left","bound_edge_right","bound_edge_front","bound_edge_rear"],
        "stretch_zone":["fiber_field","non_slip_backing","bound_edge_front","bound_edge_rear"],
        "repeat_modules":["fiber_field"],
        "woven_rows":{"count":count,"pitch_cm":round(pa,3),"edge_to_edge":True},
        "material_slots":{"pile":"coir_or_fabric","binding":"rubber_vinyl_or_woven","backing":"rubber_black_visual_only_not_certified"},
        "anchor_rules":{"ground_contact":[0,0,0],"walkway_clearance_cm":60,
                        "slip_rating_requires_product_test":True}})
    return r

def install(register):
    p={"width":number("width",75,55,100,"Doorway mat length"),
       "depth":number("depth",45,35,65,"Doorway mat front-to-back depth"),
       "border_width":number("border_width",2.5,2.5,5,"Fixed edge binding strip width"),
       "ridge_pitch":number("ridge_pitch",3.4,2.5,5,"Actual woven pile row repeat pitch"),
       "pile":choice("jute_rug",FIBERS,"Coir (jute_rug) or woven fibre pile"),
       "edge":choice("rubber_black",EDGES,"Flexible border binding material; backing remains rubber_black")}
    md={"bbox_cm":{"min":[-37.5,-22.5,0],"max":[37.5,22.5,1.66],"size":[75,45,1.66]},
        "mount":"floor","role":"decor","clearance_cm":{"front":0,"side":0,"behind":0},
        "support_surfaces":[],
        "description":"Thin coir entrance mat: woven fibre pile with edge-to-edge rows, low rounded rubber binding and hidden backing. Slip resistance not certified."}
    register("floor_mat","door",door,p,md,[
      {"relation":"floor","description":"Keep door sweep clearance and avoid tripping hazards; anti-slip requires verified product."},
      {"relation":"near","description":"Place near entry threshold but do not overlap door arc."}],
      catalog_label_params=["width","depth","pile"])
