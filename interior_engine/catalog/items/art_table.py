"""S1 ranked new parametric Form 99, distinct mechanism: art_table/drafting.

Form QA round 2 (2026-11-14): standalone generator (previously forwarded to
_win_batch_94_100.art_table). Home-studio drafting table: wooden (or chosen finish)
four-leg frame with aprons, a front-hinged tilting board on two visible brass barrel
hinges, two rear prop arms that land on an underside cleat, a pencil ledge fixed to the
board edge, a parallel rule and a sheet of paper lying on the board. No pins penetrate
the board; every part touches the part that carries it.
"""
import math
import bpy,bmesh
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._casework import set_dynamic

# Same choices as the former shared builder (_win_batch_94_100.FIN); kept identical.
FIN=("jute_rug","wool_rug","oak","walnut","lacquer_sage","metal_dark","stainless","terracotta","lacquer_cream")
TILT_DEG=18.0

def _hexa(o,part,pts,mat,bevel_mm=1.0):
    """Closed 8-corner block from explicit cm corners (bottom ring 0-3, top ring 4-7)."""
    me=bpy.data.meshes.new(part)
    me.from_pydata([(x/100,y/100,z/100) for x,y,z in pts],[],
        [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,o,part)
    if bevel_mm:
        b=ob.modifiers.new("real_edge_radius","BEVEL");b.width=bevel_mm/1000;b.segments=2
        ob.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
    me.materials.append(create(mat))
    return ob

def _on_board(P0,u,n,x0,x1,s0,s1,t0,t1):
    """Block lying on the tilted board: s along the slope, t along the board normal (cm)."""
    pts=[]
    for t in (t0,t1):
        for x,s in ((x0,s0),(x1,s0),(x1,s1),(x0,s1)):
            pts.append((x,P0[0]+s*u[0]+t*n[0],P0[1]+s*u[1]+t*n[1]))
    return pts

def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("art_table_drafting")
    wood=m if m in ("oak","walnut") else "oak"
    frame=m if m in ("oak","walnut","metal_dark","stainless","lacquer_sage","lacquer_cream") else "oak"
    a=math.radians(TILT_DEG);ca,sa=math.cos(a),math.sin(a)
    u=(ca,sa);n=(-sa,ca)                       # (y,z) slope direction and board normal
    t=2.6                                       # board thickness
    y0=-d/2+2.8                                 # board front-bottom hinge line
    bd=(d/2-.6-y0)/ca                           # slope length so the board ends inside depth
    base_h=h-1.4-bd*sa-t*ca                     # apron top so the raised rear edge reaches h
    z0=base_h+1.4                               # board front-bottom edge sits on the hinge barrels
    P0=(y0,z0)
    leg=5.0;lx=w/2-leg/2-1.0;ly=d/2-leg/2-1.5
    # Legs, aprons, lower stretchers and shelf (frame finish), all touching.
    for sx in (-1,1):
        for sy in (-1,1):
            cube(o,"leg_%s_%s"%(sx,sy),(leg,leg,base_h),(sx*lx,sy*ly,base_h/2),frame,bevel_mm=2.5)
    ap=8.0
    for side,sy in (("front",-1),("rear",1)):
        cube(o,"apron_"+side,(2*lx-leg,2.2,ap),(0,sy*(ly+leg/2-1.1),base_h-ap/2),frame,bevel_mm=1.5)
        cube(o,"stretcher_"+side,(2*lx-leg,2.2,4),(0,sy*ly,base_h*.22),frame,bevel_mm=1.2)
    for side,sx in (("left",-1),("right",1)):
        cube(o,"apron_"+side,(2.2,2*ly-leg,ap),(sx*(lx+leg/2-1.1),0,base_h-ap/2),frame,bevel_mm=1.5)
        cube(o,"stretcher_"+side,(2.2,2*ly-leg,4),(sx*lx,0,base_h*.22),frame,bevel_mm=1.2)
    cube(o,"lower_shelf",(2*lx,2*ly,2.2),(0,0,base_h*.22+3.1),wood,bevel_mm=2)
    # Shallow paper drawer in the front apron with a brass pull.
    dw=w*.42
    cube(o,"paper_drawer_front",(dw,1.0,ap-1.6),(0,-(ly+leg/2)+.2,base_h-ap/2),"lacquer_cream" if frame!="lacquer_cream" else wood,bevel_mm=1.5)
    line(o,"drawer_pull",[(-dw*.18,-(ly+leg/2)-.9,base_h-ap/2),(dw*.18,-(ly+leg/2)-.9,base_h-ap/2)],4,"brass")
    for sx in (-1,1):
        cube(o,"drawer_pull_post_%s"%sx,(.8,1.2,.8),(sx*dw*.18,-(ly+leg/2)-.4,base_h-ap/2),"brass",bevel_mm=.3)
    # Tilting board, front-hinged.
    bw=w-.4
    _hexa(o,"tilting_board",_on_board(P0,u,n,-bw/2,bw/2,0,bd,0,t),wood,2.0)
    # Two brass barrel hinges: barrel touches the apron top and the board underside.
    for sx in (-1,1):
        x=sx*w*.30
        c=cylinder(o,"board_hinge_barrel_%s"%sx,.9,9,(x,y0+.8,base_h+.9),"brass",vertices=24,bevel_mm=.3)
        c.rotation_euler[1]=math.pi/2
        cube(o,"hinge_leaf_apron_%s"%sx,(9,1.6,.3),(x,y0+.8,base_h+.15),"brass",bevel_mm=.2)
        _hexa(o,"hinge_leaf_board_%s"%sx,_on_board(P0,u,n,x-4.5,x+4.5,.4,2.6,-.3,0),"brass",.2)
    # Pencil ledge fixed to the board front edge, standing proud of the drawing surface.
    _hexa(o,"pencil_ledge",_on_board(P0,u,n,-bw/2+3,bw/2-3,-1.6,0,-.4,t+1.2),"walnut" if wood=="oak" else "oak",.8)
    # Underside cleat + rear prop arms (adjustable strut) landing on the cleat.
    sc=.74
    _hexa(o,"prop_cleat",_on_board(P0,u,n,-bw/2+6,bw/2-6,bd*sc-2,bd*sc+2,-2.4,0),wood,1.0)
    rear_y=ly+leg/2-2.2                          # inner face of the rear apron
    for sx in (-1,1):
        x=sx*(w*.30)
        sy,sz=P0[0]+bd*sc*u[0]-1.4*n[0],P0[1]+bd*sc*u[1]-1.4*n[1]
        pivot=(x,rear_y-.6,base_h-ap/2)
        line(o,"prop_arm_%s"%sx,[pivot,(x,sy,sz)],7,"brass")
        k=cylinder(o,"prop_pivot_%s"%sx,1.3,1.2,(x,rear_y-.6,base_h-ap/2),"brass",vertices=24,bevel_mm=.3)
        k.rotation_euler[0]=math.pi/2
        # Ratchet quadrant on the apron that the arm indexes against.
        cube(o,"ratchet_plate_%s"%sx,(.5,1.0,ap-2),(x+sx*1.2,rear_y-.5,base_h-ap/2),"brass",bevel_mm=.2)
    # Parallel rule with end cord pulleys, and a sheet of drawing paper on the board.
    _hexa(o,"parallel_rule",_on_board(P0,u,n,-bw/2+2,bw/2-2,bd*.30,bd*.30+3.2,t,t+.7),"stainless",.3)
    for sx in (-1,1):
        _hexa(o,"rule_pulley_%s"%sx,_on_board(P0,u,n,sx*(bw/2-2)-1.5,sx*(bw/2-2)+1.5,bd*.30-.4,bd*.30+3.6,t,t+1.0),"metal_dark",.3)
        _hexa(o,"rule_cord_%s"%sx,_on_board(P0,u,n,sx*(bw/2-1.2)-.15,sx*(bw/2-1.2)+.15,1.0,bd-1.0,t,t+.15),"metal_dark",0)
    _hexa(o,"drawing_paper",_on_board(P0,u,n,-w*.24,w*.20,bd*.42,bd*.88,t,t+.12),"book_paper",0)
    set_dynamic(o,support_surfaces=[{"name":"main","kind":"drafting","surface_height_cm":h,
        "size_cm":[w,d],"center_cm":[0,0,h],"max_load_kg":25}],
        component_rules={"mechanism":"front-hinged tilting board on brass barrel hinges with rear prop arms and ratchet",
                         "adjustable":"reference tilt %d degrees"%TILT_DEG,"material_slots":{"board":wood,"frame":frame}})
    return o

def install(register):
    w,d,h=127,78,104
    params={
        "width":number("width",w,round(w*.82,1),round(w*1.18,1),"Physical assembled width in cm"),
        "depth":number("depth",d,round(d*.82,1),round(d*1.18,1),"Physical assembled depth in cm"),
        "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Physical assembled height in cm"),
        "finish":choice("oak",FIN,"Existing PBR finish for primary material")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
       "mount":"floor","role":"accessories",
       "clearance_cm":{"front":40,"side":10,"behind":10},"support_surfaces":[],
       "description":"art_table/drafting, independent functional geometry with component identities and material slots. No building-code/structural certification."}
    register("art_table","drafting",generate,params,metadata,
        [{"relation":"floor","description":"Observe independent mounting and access requirements; reference-scale asset only."}],
        catalog_label_params=["width","depth","height","finish"])
