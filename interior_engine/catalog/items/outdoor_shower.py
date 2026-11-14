"""S1 ranked new parametric Form 95, distinct mechanism: outdoor_shower/free_standing.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to _win_batch_94_100).
Square brushed-steel column (bevelled edges catch real metal highlights) on a floor flange,
a gooseneck arm (one continuous bent tube) over to a turned rain head with a real 3 cm rose
body, ball joint and dark nozzle face; a mixer valve with a proper lever handle and a foot
rinse tap with its own handle. Travertine deck with a slatted steel drain grate.
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items.lamp import lathe,tube,_round
from interior_engine.catalog.items._casework import set_dynamic

FIN=("jute_rug","wool_rug","oak","walnut","lacquer_sage","metal_dark","stainless","terracotta","lacquer_cream")

def generate(p):
    w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    o=root("outdoor_shower_free_standing")
    deck=8.0
    cube(o,"deck_base",(w,d,deck),(0,0,deck/2),"travertine",bevel_mm=3)
    for i in range(9):
        x=-w*.38+i*w*.095
        cube(o,"drain_grate_%02d"%i,(1.5,d*.52,1.2),(x,-d*.06,deck),"stainless",bevel_mm=.4)
    # Column.
    yc=d*.31;cs=6.5
    ra=13.0                      # gooseneck bend radius
    zt=h-ra-2.0                  # top of the straight column
    lathe(o,"floor_flange",_round([(0,deck),(7.5,deck),(7.5,deck+1.2),(4.6,deck+2.4),(0,deck+2.4)],.4),"stainless",48).location=(0,yc/100,0)
    cube(o,"column",(cs,cs,zt-deck),(0,yc,deck+(zt-deck)/2),m,bevel_mm=6)
    cube(o,"column_cap",(cs+.6,cs+.6,1.6),(0,yc,zt-.8),m,bevel_mm=4)
    # Gooseneck: rises out of the cap, bends over 180 degrees towards the front (-Y).
    pts=[(0,yc,zt-1.0),(0,yc,zt+.5)]
    for k in range(1,25):
        a=math.pi*k/24
        pts.append((0,yc-ra*(1-math.cos(a)),zt+.5+ra*math.sin(a)))
    yh=yc-2*ra
    pts.append((0,yh,zt-1.5))
    tube(o,"gooseneck_arm",pts,11.0,"stainless")
    # Ball joint + rain head (turned rose with a domed back, flat nozzle face).
    zj=zt-2.6
    ball=[(0,zj-1.6)]+[(1.6*math.sin(t*math.pi/10),zj-1.6*math.cos(t*math.pi/10)) for t in range(1,10)]+[(0,zj+1.6)]
    lathe(o,"ball_joint",ball,"stainless",32).location=(0,yh/100,0)
    R=min(13.0,w*.17)
    zf=zj-4.6                    # nozzle face
    prof=_round([(0,zf),(R,zf),(R,zf+1.4),(R*.82,zf+2.6),(R*.35,zf+3.2),(1.4,zf+3.4),(0,zf+3.4)],.5)
    lathe(o,"rain_head_rose",prof,m,96).location=(0,yh/100,0)
    lathe(o,"nozzle_face",_round([(0,zf-.25),(R*.86,zf-.25),(R*.86,zf+.05),(0,zf+.05)],.15),"rubber_black",96).location=(0,yh/100,0)
    for ring,(n,rr) in enumerate(((1,0),(8,R*.28),(14,R*.55),(20,R*.78))):
        for j in range(n):
            a=j*2*math.pi/n+ring*.2
            cylinder(o,"nozzle_%d_%02d"%(ring,j),.38,.4,(rr*math.cos(a),yh+rr*math.sin(a),zf-.35),"stainless",vertices=12,bevel_mm=.15)
    # Mixer valve on the column front with a lever handle.
    zv=h*.48;yf=yc-cs/2
    v=cylinder(o,"mixer_valve_body",3.4,2.6,(0,yf-1.2,zv),"brass",vertices=48,bevel_mm=1.2)
    v.rotation_euler[0]=math.pi/2
    hub=cylinder(o,"lever_hub",1.6,2.0,(0,yf-3.4,zv),"brass",vertices=32,bevel_mm=.8)
    hub.rotation_euler[0]=math.pi/2
    cube(o,"lever_handle",(10.0,1.3,1.6),(4.2,yf-3.9,zv),"brass",bevel_mm=5)
    cube(o,"mixer_escutcheon",(cs+.4,.4,9.0),(0,yf-.1,zv),"stainless",bevel_mm=1.5)
    # Foot rinse tap: short spout and its own small cross handle.
    zr=30.0
    tube(o,"foot_rinse_spout",[(0,yf+.5,zr),(0,yf-5.0,zr),(0,yf-6.5,zr-1.5),(0,yf-6.5,zr-3.2)],7.0,"stainless")
    k=cylinder(o,"foot_rinse_valve",1.8,2.0,(0,yf-1.0,zr+5.5),"brass",vertices=32,bevel_mm=.8)
    k.rotation_euler[0]=math.pi/2
    cube(o,"foot_rinse_handle",(6.0,1.0,1.2),(0,yf-2.3,zr+5.5),"brass",bevel_mm=4)
    set_dynamic(o,support_surfaces=[],component_rules={"supply":"square column + gooseneck arm + rain head with ball joint",
        "controls":"lever mixer valve, foot rinse tap","drain":"separated slatted floor grate","wet_area":"no plumbing connection",
        "material_slots":{"column_and_head":m,"valves":"brass","deck":"travertine"}})
    return o

def install(register):
    w,d,h=78,78,214
    params={
        "width":number("width",w,round(w*.82,1),round(w*1.18,1),"Physical assembled width in cm"),
        "depth":number("depth",d,round(d*.82,1),round(d*1.18,1),"Physical assembled depth in cm"),
        "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Physical assembled height in cm"),
        "finish":choice("stainless",FIN,"Existing PBR finish for primary material")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
       "mount":"floor","role":"outdoor_garden",
       "clearance_cm":{"front":40,"side":10,"behind":10},"support_surfaces":[],
       "description":"outdoor_shower/free_standing, independent functional geometry with component identities and material slots. No building-code/structural certification."}
    register("outdoor_shower","free_standing",generate,params,metadata,
        [{"relation":"floor","description":"Observe independent mounting and access requirements; reference-scale asset only."}],
        catalog_label_params=["width","depth","height","finish"])
