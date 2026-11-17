"""Independent S1 parametric form exercise_mat/fitness, Windows slots 121-130.

2026-11-17 repair round 5 (review: flat sage board, no foam texture or pattern, sharp
rectangular edges, 1 cm slab not readable as a yoga mat). Now a two-layer TPE mat shown the way
mats are sold, with the far end partly rolled up:
- ONE closed foam body swept along a path: flat on the floor, then 2.25 turns of a spiral roll
  at the +x end (0.12 cm air gap between wraps, nothing below z=0);
- two-tone construction: matte sage top layer (felt_sage) with the grip emboss, charcoal bottom
  layer (vinyl_charcoal) that shows as the edge stripe and as the outside of the roll;
- grip emboss: transverse rounded ribs, 2 cm pitch, 2.2 mm deep, cut exactly on mesh lines and
  fading out into a smooth margin;
- plan corners rounded (3.5 cm radius) and the top edge rolled off on all sides.
`width` is the assembled footprint length including the roll; `height` is the foam thickness.
Deterministic, cm.
"""
import math
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_121_130 as base
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items._casework import set_dynamic

MAT="felt_sage"          # top (grip) layer
MAT_BASE="vinyl_charcoal" # bottom layer
RIB_PITCH=2.0     # nominal transverse grip rib pitch
CORNER=3.5        # plan corner radius
TURNS=2.25        # wraps of the rolled end
WRAP_GAP=.12      # air gap between wraps


def _roll(t):
    """Spiral geometry for foam thickness t: (R0, pitch per turn, theta_max)."""
    p=t+WRAP_GAP
    r_in=1.1+.5*t                               # centreline radius of the innermost wrap
    return r_in+TURNS*p,p,2*math.pi*TURNS


def _spiral_point(th,R0,p,t):
    """Centreline point (x from the roll start, z) and unit normal towards the mat top."""
    r=R0-p*th/(2*math.pi);dr=-p/(2*math.pi)
    x=r*math.sin(th);z=t/2+R0-r*math.cos(th)
    tx=r*math.cos(th)+dr*math.sin(th);tz=r*math.sin(th)-dr*math.cos(th)
    L=math.hypot(tx,tz)
    return x,z,-tz/L,tx/L


def _mat_mesh(w,d,t):
    """Vertices (cm), faces, face material indices and number of smooth-shaded faces."""
    R0,p,thmax=_roll(t)
    # arc-length table of the spiral and its +x reach (outer face = centreline - normal*t/2)
    n_tab=int(TURNS*1440);ths=[thmax*k/n_tab for k in range(n_tab+1)]
    cum=[0.0];reach=0.0;prev=_spiral_point(0,R0,p,t)
    for th in ths[1:]:
        cur=_spiral_point(th,R0,p,t)
        cum.append(cum[-1]+math.hypot(cur[0]-prev[0],cur[1]-prev[1]));prev=cur
        reach=max(reach,cur[0]-cur[2]*t/2)
    Lf=w-reach                                  # flat length, so the roll ends at +w/2
    L=Lf+cum[-1]
    rc=min(CORNER,d*.2)
    r=min(1.2,max(.5,t*.85))                    # rounded top-edge band width
    depth=min(.25,t*.22)                        # emboss depth
    margin=1.6                                  # smooth margin before the emboss fades in
    n_mid=max(6,int(round((L-2*rc)/(RIB_PITCH/6))))
    step=(L-2*rc)/n_mid;pitch=6*step            # six mesh lines per rib
    end=[rc*(1-math.cos(math.pi/2*k/10)) for k in range(11)]
    ss=end+[rc+step*k for k in range(1,n_mid)]+[L-v for v in reversed(end)]
    band=[0,.06,.16,.30,.48,.70,1.0]
    lo=[-d/2+r*f for f in band]
    n_y=max(2,int(math.ceil((d-2*r)/6.0)))
    ys=lo+[-d/2+r+(d-2*r)*k/n_y for k in range(1,n_y)]+[-v for v in reversed(lo)]

    def frame(s):
        if s<=Lf:return -w/2+s,t/2,0.0,1.0
        q=s-Lf;a,b=0,n_tab
        while b-a>1:
            m=(a+b)//2
            if cum[m]<=q:a=m
            else:b=m
        f=(q-cum[a])/((cum[b]-cum[a]) or 1.0)
        x,z,nx,nz=_spiral_point(ths[a]+(ths[b]-ths[a])*f,R0,p,t)
        return -w/2+Lf+x,z,nx,nz

    def half_width(s):
        e=min(s,L-s)
        if e>=rc:return d/2
        return d/2-rc+math.sqrt(max(0.0,rc*rc-(rc-e)**2))

    def top_offset(s,y,hw):
        e=min(s,L-s,hw-abs(y))
        if e<r:                                 # quarter-round roll-off down to mid thickness
            q=1-max(0.0,e)/r
            return t/2*math.sqrt(max(0.0,1-q*q))
        f=min(1.0,(e-r)/margin);f=f*f*(3-2*f)
        groove=(.5+.5*math.cos(2*math.pi*(s-rc)/pitch))**3
        return t/2-depth*f*groove

    ns,ny=len(ss)-1,len(ys)-1
    top=[];bot=[]
    for s in ss:
        cx,cz,nx,nz=frame(s);hw=half_width(s);k=hw/(d/2)
        for y0 in ys:
            y=y0*k;o=top_offset(s,y,hw)
            top.append((cx+nx*o,y,cz+nz*o))
            bot.append((cx-nx*t/2,y,cz-nz*t/2))
    V=top+bot;N=len(top)
    T=lambda i,j:i*(ny+1)+j
    B=lambda i,j:N+i*(ny+1)+j
    F=[(T(i,j),T(i+1,j),T(i+1,j+1),T(i,j+1)) for i in range(ns) for j in range(ny)]
    FM=[0]*len(F)
    F+=[(B(i,j),B(i,j+1),B(i+1,j+1),B(i+1,j)) for i in range(ns) for j in range(ny)]
    smooth=len(F)
    for i in range(ns):
        F.append((T(i,0),B(i,0),B(i+1,0),T(i+1,0)))
        F.append((T(i,ny),T(i+1,ny),B(i+1,ny),B(i,ny)))
    for j in range(ny):
        F.append((T(0,j),T(0,j+1),B(0,j+1),B(0,j)))
        F.append((T(ns,j),B(ns,j),B(ns,j+1),T(ns,j+1)))
    FM+=[1]*(len(F)-len(FM))
    return V,F,FM,smooth,{"rib_pitch":pitch,"depth":depth,"margin":margin,"flat_length":Lf}


def generate(p):
    w,d,h=p["width"],p["depth"],p["height"]
    o=root("exercise_mat_fitness")
    V,F,FM,smooth,info=_mat_mesh(w,d,h)
    ob=mesh_object(o,"foam_body",V,F,[MAT,MAT_BASE],FM,smooth=True)
    for k,poly in enumerate(ob.data.polygons):
        if k>=smooth:poly.use_smooth=False     # the cut edge band stays crisp
    set_dynamic(o,component_rules={"topology":"single closed two-layer TPE foam mat, far end partly rolled, rounded corners and top edges, integral transverse grip ribs",
                                   "emboss":{"rib_pitch_cm":round(info["rib_pitch"],3),"depth_cm":round(info["depth"],3),"smooth_margin_cm":info["margin"]},
                                   "roll":{"turns":TURNS,"flat_length_cm":round(info["flat_length"],2)},
                                   "material_slots":{"main":MAT,"base_layer":MAT_BASE}},
                support_surfaces=[])
    return o


def install(register):
    w,d,h=180,65,1.0
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,.6,1.5,"Foam thickness cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    top=8.68  # measured default build: rolled end = 2.25 wraps of 1 cm foam (flat part stays 1.0 cm)
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,top],"size":[w,d,top]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Two-layer TPE fitness / yoga mat, sage grip face with transverse ribs over a charcoal base, shown with the far end partly rolled; reference asset only, no safety certification."}
    register("exercise_mat","fitness",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
