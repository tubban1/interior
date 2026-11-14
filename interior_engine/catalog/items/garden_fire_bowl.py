"""Windows S1 #88 garden_fire_bowl/rect, physically distinct assembly; all geometry in cm.

2026-11-14 form QA round 2: parallel grate rods with discs across an open box read as a foosball
table, there was no fire bed and the bent-rod handles looked detached. Now a rectangular fire
table: four square legs with a low stretcher frame carry a wide flat rim ledge (concrete, or the
wood finish); under the rim hangs a tapered steel fire pan (one closed solid with sunken bed),
filled with a lava-rock bed around a stainless burner ring with a centre gas inlet; an ash pan
hangs under the pan floor; a gas control knob and igniter button sit on the front of the pan;
two solid U handles are welded to the pan ends under the rim overhang. Unlit, cold geometry.
"""
import math,random
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_84_93 as base
from interior_engine.catalog.items._decor import mesh_object

WOOD=("oak","walnut")


def _pan(o,n,w0,d0,w1,d1,wi,di,z_bot,z_top,z_bed,mat):
    """Closed tapered pan: outer bottom w1 x d1 at z_bot, outer top w0 x d0 at z_top, opening
    wi x di at z_top, sunken bed (flat) at z_bed with the opening's footprint."""
    def rect(a,b,z):return [(-a/2,-b/2,z),(a/2,-b/2,z),(a/2,b/2,z),(-a/2,b/2,z)]
    V=rect(w1,d1,z_bot)+rect(w0,d0,z_top)+rect(wi,di,z_top)+rect(wi*.92,di*.9,z_bed)
    F=[(3,2,1,0)]                                            # bottom (down)
    for i in range(4):
        j=(i+1)%4
        F.append((i,j,4+j,4+i))                              # outer walls
        F.append((4+i,4+j,8+j,8+i))                          # top ring
        F.append((8+i,8+j,12+j,12+i))                        # inner walls
    F.append((12,13,14,15))                                  # bed (up)
    return mesh_object(o,n,V,F,[mat],smooth=False,bevel_mm=6)


def _rocks(o,n,a,b,z,seed):
    r=random.Random(seed)
    V=[];F=[];FM=[]
    nx,ny=max(6,int(a/3.2)),max(4,int(b/3.2))
    for i in range(nx):
        for j in range(ny):
            cx=-a/2+(i+.5)*a/nx+r.uniform(-.6,.6)
            cy=-b/2+(j+.5)*b/ny+r.uniform(-.6,.6)
            rr=r.uniform(1.3,1.9);hz=r.uniform(.7,1.3)
            k=len(V)
            ring=[]
            for t in range(7):
                ang=t*2*math.pi/7+r.uniform(-.25,.25);rad=rr*r.uniform(.75,1.1)
                ring.append((cx+rad*math.cos(ang),cy+rad*math.sin(ang),z+hz*.45))
            V+=ring+[(cx,cy,z+hz),(cx,cy,z-.3)]
            top,bot=k+7,k+8
            mi=0 if r.random()<.75 else 1
            for t in range(7):
                u=(t+1)%7
                F.append((k+t,k+u,top));FM.append(mi)
                F.append((k+u,k+t,bot));FM.append(mi)
    return mesh_object(o,n,V,F,["ceramic_charcoal","terracotta"],FM,smooth=False)


def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("garden_fire_bowl_rect")
    rim_mat=m if m in WOOD+("terracotta",) else "concrete"
    body=m if m in ("metal_dark","metal_light","lacquer_sage","lacquer_cream") else "metal_dark"
    rim_t=3.0;rim_w=min(9.0,w*.10)
    z_rt=h;z_rb=h-rim_t
    # rim ledge: four boards forming a flat frame
    for sy in (-1,1):
        cube(o,"rim_ledge_%s"%("rear" if sy>0 else "front"),(w,rim_w,rim_t),(0,sy*(d/2-rim_w/2),z_rb+rim_t/2),rim_mat,bevel_mm=6)
    for sx in (-1,1):
        cube(o,"rim_ledge_end_%d"%sx,(rim_w,d-2*rim_w,rim_t),(sx*(w/2-rim_w/2),0,z_rb+rim_t/2),rim_mat,bevel_mm=6)
    # legs and stretchers (legs end under the rim)
    ls=4.5;lx,ly=w/2-rim_w/2,d/2-rim_w/2
    for sx in (-1,1):
        for sy in (-1,1):
            cube(o,"leg_%d_%d"%(sx,sy),(ls,ls,z_rb),(sx*lx,sy*ly,z_rb/2),body,bevel_mm=3)
            cube(o,"leg_foot_pad_%d_%d"%(sx,sy),(ls+.6,ls+.6,.8),(sx*lx,sy*ly,.4),"rubber_black",bevel_mm=2)
    sz=7.0
    for sy in (-1,1):
        cube(o,"stretcher_long_%d"%sy,(2*lx-ls,2.5,3),(0,sy*ly,sz),body,bevel_mm=2)
    for sx in (-1,1):
        cube(o,"stretcher_short_%d"%sx,(2.5,2*ly-ls,3),(sx*lx,0,sz),body,bevel_mm=2)
    # tapered fire pan hung from the rim
    wi,di=w-2*rim_w,d-2*rim_w                 # opening = rim inner edge
    w0,d0=wi+4,di+4                            # pan top flange under the rim
    depth=min(15.0,h*.36)
    z_bot=z_rb-depth
    w1,d1=wi*.78,di*.70
    z_bed=z_rb-6.5
    _pan(o,"fire_pan",w0,d0,w1,d1,wi,di,z_bot,z_rb+.05,z_bed,body)
    # lava-rock bed and burner ring with centre gas inlet
    _rocks(o,"lava_rock_bed",wi*.82,di*.74,z_bed,88)
    bw,bd=wi*.56,di*.42
    zb=z_bed+1.6
    pts=[(-bw/2,-bd/2,zb),(bw/2,-bd/2,zb),(bw/2,bd/2,zb),(-bw/2,bd/2,zb),(-bw/2,-bd/2,zb)]
    line(o,"burner_ring",pts,9,"stainless")
    cylinder(o,"gas_inlet_hub",1.6,2.4,(0,-bd/2,zb-.4),"stainless",vertices=24,bevel_mm=1)
    # ash pan under the pan floor, with pull
    cube(o,"ash_pan",(w1*.7,d1*.7,2.4),(0,0,z_bot-1.15),body,bevel_mm=3)
    cube(o,"ash_pan_pull",(6,1.2,1.2),(0,-d1*.35-.5,z_bot-1.2),"stainless",bevel_mm=3)
    # gas control knob + igniter on the front pan wall (below the rim overhang)
    yfw=-(d0/2+(d1/2-d0/2)*.35)                # front wall surface at 35% of the pan depth
    zk=z_rb-depth*.35
    k=cylinder(o,"gas_control_knob",2.0,2.2,(-w*.18,yfw-1.0,zk),"stainless",vertices=32,bevel_mm=3)
    k.rotation_euler[0]=math.pi/2
    b=cylinder(o,"igniter_button",.9,1.2,(-w*.18+5.5,yfw-.5,zk),"rubber_black",vertices=24,bevel_mm=2)
    b.rotation_euler[0]=math.pi/2
    # welded U handles on the pan ends, inside the rim overhang
    for sx in (-1,1):
        xw=sx*(w0/2+(w1/2-w0/2)*.25)          # end wall surface at 25% depth
        zh=z_rb-depth*.25
        xo=sx*(w/2-rim_w*.35)
        line(o,"end_handle_%d"%sx,[(xw-sx*.5,-di*.18,zh),(xo,-di*.18,zh),(xo,di*.18,zh),(xw-sx*.5,di*.18,zh)],7,"stainless")
    return base.meta(o,w,d,h,None,parts={"fire":"unlit cold reference geometry","bowl":"tapered steel pan with lava-rock bed and burner ring",
                                        "ash_pan":"under pan","clearance_warning":"No fire safety certification"})


def install(register):
    w,d,h=87,62,43
    params={
        "width":number("width",w,round(w*.82,1),round(w*1.18,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.82,1),round(d*1.18,1),"Physical overall depth (cm)"),
        "height":number("height",h,round(h*.85,1),round(h*1.15,1),"Physical overall height (cm)"),
        "finish":choice("metal_dark",base.FIN,"Outdoor frame or body native PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
      "mount":"floor","role":"outdoor_garden",
      "clearance_cm":{"front":40,"side":15,"behind":8},"support_surfaces":[],
      "description":"garden_fire_bowl/rect, real assembled structural parts with functional shape and explicit physical constraints. Reference asset not safety/load certified."}
    register("garden_fire_bowl","rect",generate,params,metadata,[{"relation":"floor",
      "description":"Verify real support, anchoring and clearance independently; this is visual outdoor reference only."}],
      catalog_label_params=["width","depth","height","finish"])
