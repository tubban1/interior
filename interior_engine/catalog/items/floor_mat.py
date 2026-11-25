"""Doorway coir floor mat: a brushed fibre pile inside a low rounded rubber binding.

2026-11-17 repair round 5 (review: light notches at the inner corners where the pile met the
border, and a moire-like grid on the pile). Now:
- the binding is ONE closed ring mesh (constant-width bead swept round a rounded rectangle), so
  there are no butt joints or gaps at the corners; the pile tucks 0.25 cm under its inner lip
  everywhere, including the small inner corner radius;
- the pile relief is no longer periodic on the mesh grid: soft rows at ridge_pitch whose phase
  wanders, under two octaves of smooth fibre-clump noise (no per-vertex jitter, no braid
  modulation), so it reads as brushed coir instead of a repeated dot grid;
- the default pile stays coir (jute_rug); the binding still sits BELOW the pile top (1.0 cm vs
  1.66 cm); the non-slip backing is hidden under binding and pile (no coplanar outer faces).
Total height stays 1.66 cm for the default parameters.
"""
import math
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items._casework import set_dynamic

FIBERS=("jute_rug","linen_oat","fabric_clay","fabric_ink","sofa_fabric")
EDGES=("rubber_black","vinyl_charcoal","woven_binding_ink")

EDGE_H=1.0        # binding bead height
PILE_BASE=1.30    # pile level in the hollows
ROW_AMP=.36       # pile relief -> pile top 1.66 cm
EDGE_Z=.90        # pile height where it tucks under the binding
BOTTOM=.35        # pile underside (inside the backing)
INNER_R=.6        # inner corner radius of the binding ring
# binding section: (fraction of the border width from the inner lip, fraction of EDGE_H)
BEAD=((0,0),(0,.82),(.03,.93),(.10,1.0),(.45,1.0),(.62,.96),(.78,.84),(.90,.64),(.97,.40),(1.0,.18),(1.0,0))


def _hash(i,j):
    v=math.sin(i*127.1+j*311.7)*43758.5453
    return v-math.floor(v)


def _noise(x,y,cell):
    """Smooth value noise 0..1 on a `cell` cm lattice (no randomness, platform-stable)."""
    gx,gy=x/cell,y/cell
    i,j=math.floor(gx),math.floor(gy)
    fx,fy=gx-i,gy-j
    fx,fy=fx*fx*(3-2*fx),fy*fy*(3-2*fy)
    a,b=_hash(i,j),_hash(i+1,j)
    c,d=_hash(i,j+1),_hash(i+1,j+1)
    return (a+(b-a)*fx)*(1-fy)+(c+(d-c)*fx)*fy


def _binding_ring(o,part,w,d,border,mat):
    """Closed bead of width `border` round a rounded rectangle (outer size w x d)."""
    hx,hy=w/2-border-INNER_R,d/2-border-INNER_R
    path=[]
    for cx,cy,a0 in ((hx,-hy,-90),(hx,hy,0),(-hx,hy,90),(-hx,-hy,180)):
        for k in range(13):
            a=math.radians(a0+90*k/12)
            path.append((cx+INNER_R*math.cos(a),cy+INNER_R*math.sin(a),math.cos(a),math.sin(a)))
    n,m=len(path),len(BEAD)
    V=[(x+nx*u*border,y+ny*u*border,z*EDGE_H) for x,y,nx,ny in path for u,z in BEAD]
    F=[];flat=[]
    for i in range(n):
        j=(i+1)%n
        for k in range(m):
            kk=(k+1)%m
            F.append((i*m+k,i*m+kk,j*m+kk,j*m+k))
            flat.append(k in (0,m-1))           # inner lip wall and underside stay crisp
    ob=mesh_object(o,part,V,F,[mat],smooth=True)
    for poly,f in zip(ob.data.polygons,flat):
        if f:poly.use_smooth=False
    return ob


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
    # hidden non-slip backing: under the pile, 0.5 cm under the binding lip, clear of the floor plane
    cube(r,"non_slip_backing",(w-2*border+1.0,d-2*border+1.0,.36),(0,0,.22),"rubber_black",bevel_mm=1)
    # one-piece low rounded rubber binding
    _binding_ring(r,"bound_edge",w,d,border,edge)
    # brushed coir pile: tucks 0.25 cm under the binding lip on every side
    fw=w-2*border+.5;fd=d-2*border+.5
    count=max(3,int(round(fd/pitch)))
    pa=fd/count                                   # actual row pitch (whole rows edge to edge)
    xs=_axis(-fw/2,fw/2,.4);ys=_axis(-fd/2,fd/2,.4)
    ramp=1.6
    def raw(x,y):
        e=min(fw/2-abs(x),fd/2-abs(y))
        s=min(1.0,max(0.0,e/ramp));s=s*s*(3-2*s)
        wander=.22*(2*_noise(x,y,7.0)-1)          # rows drift, they are not ruled lines
        row=.5+.5*math.cos(2*math.pi*((y+fd/2)/pa-.5+wander))
        clump=.55*_noise(x+31.7,y-12.3,1.3)+.45*_noise(x-8.9,y+47.1,2.9)
        return s,s*(.30*row+.70*clump)
    field=[[raw(x,y) for y in ys] for x in xs]
    peak=max(v for col in field for _,v in col)
    def top(i,j,x,y):
        s,v=field[i][j]
        return EDGE_Z+(PILE_BASE-EDGE_Z)*s+ROW_AMP*v/peak
    _pile_block(r,"fiber_field",xs,ys,top,BOTTOM,fabric)
    set_dynamic(r,component_rules={
        "fixed_parts":["non_slip_backing","bound_edge"],
        "stretch_zone":["fiber_field","non_slip_backing","bound_edge"],
        "repeat_modules":["fiber_field"],
        "woven_rows":{"count":count,"pitch_cm":round(pa,3),"edge_to_edge":True,"relief":"soft wandering rows under fibre-clump noise"},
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
        "description":"Thin coir entrance mat: brushed fibre pile with soft rows, one-piece low rounded rubber binding and hidden backing. Slip resistance not certified."}
    register("floor_mat","door",door,p,md,[
      {"relation":"floor","description":"Keep door sweep clearance and avoid tripping hazards; anti-slip requires verified product."},
      {"relation":"near","description":"Place near entry threshold but do not overlap door arc."}],
      catalog_label_params=["width","depth","pile"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_bath(params):
    return _group05_create(366, params)
