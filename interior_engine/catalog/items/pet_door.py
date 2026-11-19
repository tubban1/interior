"""Independent S1 parametric form pet_door/door, Windows slots 101-110.

2026-11-14 form QA r1b (oversized ~10 cm post-and-rail gate frame, flap gaps): standalone
generator (no longer forwards to _win_batch_101_110.pet_door). A real pet door is a slim
tunnel: a thin bevelled surround flange on each wall face, a liner tunnel through the wall
(depth = param depth), and a top-hung flap that fills the tunnel opening with only a 3 mm
clearance, plus a brush/magnet strip at the sill. Same params/defaults/ranges/metadata.
"""
import math
import bmesh
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items.tableware import clear_glass,use_material

FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")  # == _win_batch_101_110.FIN


def _ring(o,part,W,H,iw,ih,y0,y1,zc,mat,bevel):
    """One continuous rectangular frame ring (outer W x H, opening iw x ih) from y0 to y1, centred
    at height zc: a moulded single piece with no corner joints (r13: the four butted flange bars
    showed notches at every corner)."""
    V=[];F=[]
    corners=((-1,-1),(1,-1),(1,1),(-1,1))
    for y in (y0,y1):
        for hw,hh in ((W/2,H/2),(iw/2,ih/2)):
            for sx,sz in corners:
                V.append((sx*hw,y,zc+sz*hh))
    Of,If,Ob,Ib=[0,1,2,3],[4,5,6,7],[8,9,10,11],[12,13,14,15]
    for i in range(4):
        j=(i+1)%4
        F.append((Of[i],Of[j],If[j],If[i]))
        F.append((Ob[j],Ob[i],Ib[i],Ib[j]))
        F.append((Of[j],Of[i],Ob[i],Ob[j]))
        F.append((If[i],If[j],Ib[j],Ib[i]))
    ob=mesh_object(o,part,V,F,[mat],smooth=False,bevel_mm=bevel)
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    return ob


def generate(p):
    """2026-11-19 r13 (review: flap hung ajar / skewed, read as a grey glass pane, deep tunnel
    with a wide notched flange): each surround is ONE moulded ring with a slim 3.2 cm face and
    rounded edges, the liner is one continuous tunnel ring, and the flap hangs straight down,
    closed, in the liner: a smoked tinted vinyl sheet in a black rubber border with a visible
    magnet strip (bar + two magnet pads) along its foot and a pull tab."""
    w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    o=root("pet_door_door")
    fw=min(3.2,w*.08)      # surround (flange) face width
    ft=1.1                 # flange thickness
    lt=.9                  # tunnel liner wall thickness
    # Clear tunnel opening inside the liner.
    ow=w-2*fw; oh=h-2*fw; oz0=fw
    for side,sy in (("front",-1),("rear",1)):
        y0,y1=sorted((sy*d/2,sy*(d/2-ft)))
        _ring(o,"surround_"+side,w,h,ow+.6,oh+.6,y0,y1,h/2,m,3)
    # Liner tunnel joins the two flanges (its ends sit 2 mm inside each flange).
    tl=d-2*ft+.4
    _ring(o,"tunnel_liner",ow+2*lt,oh+2*lt,ow,oh,-tl/2,tl/2,oz0+oh/2,m,1)
    yh=-d/2+ft+1.4           # hinge axis, just behind the front surround
    hz=oz0+oh-1.4
    cube(o,"hinge_housing",(ow+2*lt*.6,2.6,2.6),(0,yh,hz),"metal_dark",bevel_mm=1)
    fw2=ow-1.0
    L=hz-1.0-(oz0+.5)
    zt=hz-1.0                # flap top edge (hangs vertically, closed)
    smoke=clear_glass("pet_door_smoked_vinyl_r13",color="#35302B",alpha=.8,rough=.38)
    use_material(cube(o,"swinging_flap",(fw2,.5,L),(0,yh,zt-L/2),"glass",bevel_mm=1.0),smoke)
    cube(o,"flap_border_top",(fw2,.9,1.6),(0,yh,zt-.8),"rubber_black",bevel_mm=.4)
    for sx,n in ((-1,"left"),(1,"right")):
        cube(o,"flap_border_"+n,(1.6,.86,L-.2),(sx*(fw2/2-.8),yh,zt-L/2),"rubber_black",bevel_mm=.4)
    zb=zt-L+1.0
    cube(o,"magnetic_bottom_bar",(fw2,1.1,2.0),(0,yh,zb),"metal_dark",bevel_mm=.6)
    for sx in (-1,1):
        cube(o,"magnet_pad_%d"%(sx>0),(2.2,.3,1.2),(sx*fw2*.3,yh-.65,zb),"metal_light",bevel_mm=.5)
    cube(o,"flap_pull_tab",(3.0,.5,1.4),(0,yh-.7,zb+.2),"rubber_black",bevel_mm=.5)
    # Brush seals on the jambs and the sill at the closed-flap plane.
    for sx,n in ((-1,"left"),(1,"right")):
        cube(o,"jamb_brush_seal_"+n,(.5,1.2,oh-3.0),(sx*(ow/2-.2),yh,oz0+.3+(oh-3.0)/2),"rubber_black",bevel_mm=.3)
    cube(o,"sill_brush_seal",(ow-.2,1.6,.35),(0,yh,oz0+.17),"rubber_black",bevel_mm=.3)
    set_dynamic(o,component_rules={"topology":"one-piece surround rings, through-wall tunnel liner, closed top-hung vinyl flap with magnet strip",
                                   "opening_cm":[round(ow,2),round(oh,2)]},support_surfaces=[])
    return o


def install(register):
    w,d,h=45,18,65
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for pet_door/door; reference asset only, no safety certification."}
    register("pet_door","door",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
