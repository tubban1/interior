"""Independent S1 parametric form pet_door/door, Windows slots 101-110.

2026-11-14 form QA r1b (oversized ~10 cm post-and-rail gate frame, flap gaps): standalone
generator (no longer forwards to _win_batch_101_110.pet_door). A real pet door is a slim
tunnel: a thin bevelled surround flange on each wall face, a liner tunnel through the wall
(depth = param depth), and a top-hung flap that fills the tunnel opening with only a 3 mm
clearance, plus a brush/magnet strip at the sill. Same params/defaults/ranges/metadata.
"""
import math
import bmesh
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items.tableware import clear_glass,use_material

FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")  # == _win_batch_101_110.FIN


def _ring(o,part,W,H,iw,ih,y0,y1,zc,mat,bevel,outer1=None):
    """One continuous rectangular frame ring (outer W x H, opening iw x ih) from y0 to y1, centred
    at height zc: a moulded single piece with no corner joints (r13: the four butted flange bars
    showed notches at every corner)."""
    V=[];F=[]
    corners=((-1,-1),(1,-1),(1,1),(-1,1))
    for y,(oW,oH) in ((y0,(W,H)),(y1,outer1 or (W,H))):
        for hw,hh in ((oW/2,oH/2),(iw/2,ih/2)):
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
    """2026-11-19 r15 (review: flap a flat opaque dark slab with no hinge / magnet detail; side view
    showed odd thin flange tabs and an asymmetric tunnel): the liner is now a thick sleeve stepping
    back an even 1.3 cm inside the 1.5 cm flanges on all four sides (symmetric, readable profile);
    the flap is a light smoked see-through vinyl in a black rubber border, hung from a real hinge
    (dark end barrels, rubber hinge sleeve, stainless pivot rod visible in the knuckle gaps and
    stainless pivot caps), with magnet pads on both faces meeting stainless keepers in the sill."""
    w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    o=root("pet_door_door")
    fw=min(3.2,w*.08)      # surround (flange) face width
    ft=1.5                 # flange thickness
    rv=1.3                 # even step from the flange edge back to the liner sleeve
    # Clear tunnel opening inside the liner.
    ow=w-2*fw; oh=h-2*fw; oz0=fw
    for side,sy in (("front",-1),("rear",1)):
        y0,y1=sorted((sy*d/2,sy*(d/2-ft)))
        # moulded architrave profile: full size on the wall face, chamfered back to the sleeve
        fo,bo=(w,h),(w-2*rv+.2,h-2*rv+.2)
        _ring(o,"surround_"+side,*(fo if sy<0 else bo),ow+.6,oh+.6,y0,y1,h/2,m,3,outer1=(bo if sy<0 else fo))
    # Liner sleeve joins the two flanges (its ends sit 2 mm inside each flange).
    tl=d-2*ft+.4
    _ring(o,"tunnel_liner",w-2*rv,h-2*rv,ow,oh,-tl/2,tl/2,h/2,m,1)
    yh=-d/2+ft+1.4           # hinge axis, just behind the front surround
    hz=oz0+oh-1.4
    xe=ow/2+.3               # hinge ends reach 3 mm into the liner jambs
    # Hinge: stainless pivot rod, dark end barrels, stainless pivot caps on the jambs and a rubber
    # hinge sleeve on the flap; the rod shows in the two knuckle gaps.
    line(o,"hinge_pivot_rod",[(-xe,yh,hz),(xe,yh,hz)],3.5,"stainless")
    bl=4.0; gap=.7
    for sx,n in ((-1,"left"),(1,"right")):
        line(o,"hinge_barrel_"+n,[(sx*xe,yh,hz),(sx*(xe-bl),yh,hz)],11,"metal_dark")
        line(o,"hinge_pivot_cap_"+n,[(sx*(ow/2+.2),yh,hz),(sx*(ow/2-.45),yh,hz)],13,"stainless")
    xs=xe-bl-gap
    line(o,"flap_hinge_sleeve",[(-xs,yh,hz),(xs,yh,hz)],9,"rubber_black")
    fw2=ow-1.0
    zt=hz-.8                 # flap top edge (hangs vertically, closed), tucked under the sleeve
    L=zt-(oz0+.5)
    smoke=clear_glass("pet_door_smoked_vinyl_r15",color="#7A6B5C",alpha=.34,rough=.3)
    use_material(cube(o,"swinging_flap",(fw2,.4,L),(0,yh,zt-L/2),"glass",bevel_mm=1.0),smoke)
    cube(o,"flap_border_top",(fw2,.9,1.6),(0,yh,zt-.8),"rubber_black",bevel_mm=.4)
    for sx,n in ((-1,"left"),(1,"right")):
        cube(o,"flap_border_"+n,(1.6,.86,L-.2),(sx*(fw2/2-.8),yh,zt-L/2),"rubber_black",bevel_mm=.4)
    zb=zt-L+1.0
    cube(o,"magnetic_bottom_bar",(fw2,1.1,2.0),(0,yh,zb),"metal_dark",bevel_mm=.6)
    for sx in (-1,1):
        for fy,fn in ((-1,"f"),(1,"r")):
            cube(o,"magnet_pad_%s%d"%(fn,sx>0),(2.4,.3,1.3),(sx*fw2*.3,yh+fy*.65,zb),"stainless",bevel_mm=.5)
        # stainless keeper set into the sill under each magnet pad
        cube(o,"sill_magnet_keeper_%d"%(sx>0),(3.0,2.4,.9),(sx*fw2*.3,yh,oz0+.35),"stainless",bevel_mm=.4)
    cube(o,"flap_pull_tab",(3.0,.5,1.4),(0,yh-.75,zb+.2),"rubber_black",bevel_mm=.5)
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
