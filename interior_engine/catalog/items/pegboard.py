"""S1 new distinct Form: pegboard/freestanding; Windows candidate S3 implementation.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to _win_night_20261113;
its SPECS/MATS are still read for the unchanged schema). A real perforated pegboard: one
solid board in the selected finish with a regular 4 cm grid of dark peg holes on both faces,
fixed between two steel uprights by visible bolt brackets, an oak cap rail resting on the
upright tops, a ledge shelf under the board, splayed foot bars, and readable accessories
(J-hooks, a double hook, a hanging tool bin and a small shelf) in contrasting materials.
"""
from interior_engine.catalog.items import _win_night_20261113 as base
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items._casework import set_dynamic
import math
import bmesh

def _holes(o,part,x0,x1,z0,z1,y_front,y_back,pitch=4.0,r=.42):
    V,F=[],[]
    nx=int((x1-x0)//pitch);nz=int((z1-z0)//pitch)
    ox=x0+((x1-x0)-nx*pitch)/2;oz=z0+((z1-z0)-nz*pitch)/2
    sides=8
    for i in range(nx+1):
        for j in range(nz+1):
            cx=ox+i*pitch;cz=oz+j*pitch
            for yf,yb in ((y_front-.04,y_front+.06),(y_back-.06,y_back+.04)):
                b=len(V)
                for y in (yf,yb):
                    for k in range(sides):
                        a=2*math.pi*k/sides
                        V.append((cx+r*math.cos(a),y,cz+r*math.sin(a)))
                F.append(tuple(b+k for k in range(sides)))
                F.append(tuple(b+sides+k for k in reversed(range(sides))))
                for k in range(sides):
                    kk=(k+1)%sides
                    F.append((b+k,b+kk,b+sides+kk,b+sides+k))
    ob=mesh_object(o,part,V,F,["cable_dark"],smooth=False)
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    return ob

def generate(p):
    w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    o=root("pegboard_freestanding")
    up=3.5; cap=4.0
    ux=w/2-6.0                         # upright centre x
    for s in (-1,1):
        x=s*ux
        cube(o,"upright_%s"%s,(up,up,h-cap-4.0),(x,0,4.0+(h-cap-4.0)/2),"metal_dark",bevel_mm=1.4)
        cube(o,"foot_%s"%s,(7,d,4),(x,0,2),"metal_dark",bevel_mm=1.4)
        for sy in (-1,1):
            cylinder(o,"foot_glide_%s_%d"%(s,sy),1.6,.6,(x,sy*(d/2-3),.3),"rubber_black",vertices=20,bevel_mm=.2)
    # Cap rail resting on top of both uprights (no gap).
    cube(o,"top_cap_rail",(w-7,5.0,cap),(0,0,h-cap/2),m,bevel_mm=2.5)
    # The perforated board fills the space between the uprights' inner faces.
    bx0,bx1=-ux+up/2,ux-up/2
    bz0,bz1=34.0,h-cap
    bt=1.6
    cube(o,"perforated_board",(bx1-bx0,bt,bz1-bz0),(0,0,(bz0+bz1)/2),m,bevel_mm=1.5)
    _holes(o,"peg_holes",bx0+2.5,bx1-2.5,bz0+2.5,bz1-2.5,-bt/2,bt/2)
    # Bolted angle brackets fixing the board to each upright (front and back).
    for s in (-1,1):
        for z in (bz0+6,(bz0+bz1)/2,bz1-6):
            for sy in (-1,1):
                cube(o,"bracket_%s_%d_%d"%(s,int(z),sy),(4.6,.4,4.0),(s*(ux-up/2-.5),sy*(bt/2+.2),z),"stainless",bevel_mm=.6)
                b=cylinder(o,"bolt_%s_%d_%d"%(s,int(z),sy),.5,.5,(s*(ux-up/2-1.4),sy*(bt/2+.65),z),"stainless",vertices=12,bevel_mm=.15)
                b.rotation_euler[0]=math.pi/2
    # Ledge shelf under the board with a front lip, carried by the uprights.
    sd=min(14.0,d*.42)
    cube(o,"ledge_shelf",(bx1-bx0,sd,2.0),(0,-sd/2+bt/2,bz0-1.0),m,bevel_mm=2)
    cube(o,"ledge_lip",(bx1-bx0,1.2,3.2),(0,-sd+bt/2+.6,bz0-.4),m,bevel_mm=1.5)
    cube(o,"lower_stretcher",(bx1-bx0,2.5,5.0),(0,0,14.0),"metal_dark",bevel_mm=1.2)
    # Accessories on the front face (contrasting dark steel / cream / sage).
    yf=-bt/2
    def jhook(name,x,z,L=9.0):
        line(o,name,[(x,yf+.6,z),(x,yf-.6,z),(x,yf-L,z+.4),(x,yf-L-.4,z+2.6)],4.5,"metal_dark")
    cols=5
    for i in range(cols):
        x=bx0+(bx1-bx0)*(i+.5)/cols
        jhook("j_hook_%d"%i,x,bz1-14.0,8.0+(i%2)*3.0)
    for k,x in enumerate((bx0+(bx1-bx0)*.25,bx0+(bx1-bx0)*.25+4.0)):
        jhook("double_hook_%d"%k,x,bz0+(bz1-bz0)*.55,12.0)
    # Hanging tool bin (open box) and a small hanging shelf.
    binx=bx0+(bx1-bx0)*.70;binz=bz0+(bz1-bz0)*.30
    bw,bd_,bh=18.0,9.0,9.0;cy=yf-bd_/2-.1
    cube(o,"tool_bin_bottom",(bw,bd_,.8),(binx,cy,binz-bh/2+.4),"lacquer_sage",bevel_mm=1)
    cube(o,"tool_bin_front",(bw,.8,bh),(binx,cy-bd_/2+.4,binz),"lacquer_sage",bevel_mm=1)
    cube(o,"tool_bin_back",(bw,.8,bh+2.5),(binx,cy+bd_/2-.4,binz+1.25),"lacquer_sage",bevel_mm=1)
    for s in (-1,1):
        cube(o,"tool_bin_side_%d"%s,(.8,bd_,bh),(binx+s*(bw/2-.4),cy,binz),"lacquer_sage",bevel_mm=1)
    shx=bx0+(bx1-bx0)*.30;shz=bz0+(bz1-bz0)*.80
    cube(o,"hanging_shelf",(24.0,8.0,1.2),(shx,yf-4.0,shz),"lacquer_cream",bevel_mm=1.5)
    for s in (-1,1):
        cube(o,"hanging_shelf_bracket_%d"%s,(.8,7.0,5.0),(shx+s*10.0,yf-3.5,shz-3.1),"metal_dark",bevel_mm=.8)
    set_dynamic(o,support_surfaces=[{"name":"ledge","kind":"shelf","surface_height_cm":round(bz0,2),
        "size_cm":[round(bx1-bx0,2),round(sd,2)],"center_cm":[0,round(-sd/2+bt/2,2),round(bz0,2)],"max_load_kg":10}],
        component_rules={"topology":"perforated pegboard between steel uprights, cap rail, ledge shelf, hooks, bin, hanging shelf",
            "material_slots":{"board_and_rails":m,"frame":"metal_dark","holes":"cable_dark"},
            "anchor_rules":{"floor_contact":[0,0,0]}})
    return o

def install(register):
    spec=base.SPECS["pegboard"]
    _,w,d,h,role,mount=spec
    from interior_engine.catalog.registry import number,choice
    ps={"width":number("width",w,round(w*.78,1),round(w*1.28,1),"Overall assembled outside width in cm"),"depth":number("depth",d,round(d*.78,1),round(d*1.25,1),"Outside front-to-back depth in cm"),"height":number("height",h,round(h*.80,1),round(h*1.20,1),"Overall model height in cm"),"finish":choice("oak",base.MATS,"Main PBR finish")}
    md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":mount,"role":role,"clearance_cm":{"front":40,"side":10,"behind":5},"support_surfaces":[],"description":"Parametric distinct pegboard/freestanding topology; illustrative geometry, not structural or electrical certification."}
    register("pegboard","freestanding",generate,ps,md,[{"relation":"floor" if mount=="floor" else "wall","description":"Keep access space and verify real installation dimensions."}],catalog_label_params=["width","depth","height","finish"])
