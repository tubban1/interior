"""Windows S1 #92 garden_table/dining, physically distinct assembly; all geometry in cm.

2026-11-14 form QA round 2 (standalone generator, no longer forwards to _win_batch_84_93):
two loose round rods hung below the top outside the leg frame, the aprons floated 0.5 cm under
the slats and a raised steel disc in the centre read as a loose cap. Now: eight gapped oak slats
sit directly on a closed steel apron frame, two hidden slat bearers run across the frame, the
four square legs carry an H-stretcher (end stretchers between front/back legs joined by a long
centre stretcher) at low height, and the parasol cap is removed (no umbrella hole modelled).
All parts are inside the declared bbox and touch their neighbours.
"""
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.items import _win_batch_84_93 as base


def _b(o,n,s,c,m,bev=1.6):
    return cube(o,n,s,c,m,bevel_mm=bev)


def generate(p):
    o=root("garden_table_dining");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    st=3.0                          # slat thickness
    zu=h-st                         # underside of slats = top of frame
    leg=7.0;li=9.0                  # leg section and inset of leg centres from the top edge
    lx,ly=w/2-li,d/2-li
    # eight gapped weatherproof slats (running front-to-back)
    n=8;gap=1.2
    sw=(w-gap*(n-1))/n
    for j in range(n):
        x=-w/2+sw/2+j*(sw+gap)
        _b(o,"top_slat_%d"%j,(sw,d,st),(x,0,h-st/2),m,2)
    # four square legs, top touching the slats' underside
    for sx in (-1,1):
        for sy in (-1,1):
            _b(o,"corner_leg_%d_%d"%(sx,sy),(leg,leg,zu),(sx*lx,sy*ly,zu/2),"metal_dark",2)
    # closed apron frame flush with the leg outer faces, top touching the slats
    ah=8.0;at=3.0
    for side,y in (("front",-(ly+leg/2-at/2)),("back",ly+leg/2-at/2)):
        _b(o,"long_apron_"+side,(2*lx,at,ah),(0,y,zu-ah/2),"metal_dark",1)
    for side,x in (("left",-(lx+leg/2-at/2)),("right",lx+leg/2-at/2)):
        _b(o,"short_apron_"+side,(at,2*ly,ah),(x,0,zu-ah/2),"metal_dark",1)
    # two slat bearers across the frame (under the slats, between the long aprons)
    for side,x in (("left",-w*.22),("right",w*.22)):
        _b(o,"slat_bearer_"+side,(4.0,2*ly,3.0),(x,0,zu-1.5),"metal_dark",.8)
    # H-stretcher: end stretchers between front/back legs, centre stretcher joining them
    sz=h*.20;ss=4.0
    for side,x in (("left",-lx),("right",lx)):
        _b(o,"end_stretcher_"+side,(ss,2*ly,ss),(x,0,sz),"metal_dark",1)
    _b(o,"centre_stretcher",(2*lx,ss,ss),(0,0,sz),"metal_dark",1)
    return base.meta(o,w,d,h,"top",80,{"legs":4,"top":"8 individually gapped weatherproof slats on a closed apron frame",
        "stretcher":"H-frame between the legs","umbrella":"no parasol hole"})


def install(register):
    w,d,h=154,91,77
    params={
        "width":number("width",w,round(w*.82,1),round(w*1.18,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.82,1),round(d*1.18,1),"Physical overall depth (cm)"),
        "height":number("height",h,round(h*.85,1),round(h*1.15,1),"Physical overall height (cm)"),
        "finish":choice("oak",base.FIN,"Outdoor frame or body native PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
      "mount":"floor","role":"outdoor_garden",
      "clearance_cm":{"front":40,"side":15,"behind":8},"support_surfaces":[],
      "description":"garden_table/dining, real assembled structural parts with functional shape and explicit physical constraints. Reference asset not safety/load certified."}
    register("garden_table","dining",generate,params,metadata,[{"relation":"floor",
      "description":"Verify real support, anchoring and clearance independently; this is visual outdoor reference only."}],
      catalog_label_params=["width","depth","height","finish"])
