"""Windows S1 #89 garden_planter/rect, physically distinct assembly; all geometry in cm.

2026-11-14 form QA round 2 (standalone generator, no longer forwards to _win_batch_84_93):
the terracotta "irrigation divider" bars over the soil read as a foosball table and the black
drain cylinders hung detached below the trough. The trough is now a raised oak planter on four
full-height corner posts with two stacked boards per side, a slatted floor on bearers, lower
leg rails, a soil bed with mounded soil and three groups of planting (two low leafy herb
clumps and a taller centre plant on stems) that reaches the declared height. No part is below
z=0 and every part touches its neighbour.

2026-11-20 repair r23 (review: ball-cluster herbs read as clay toys, two empty soil discs,
mounds off-centre under the herbs, cap rails on the long sides only leaving stepped corner
notches): plants and disc mounds removed; the bed is a level, textured potting-mix surface with
gentle relief and half-buried clods (shared with the published planter/long_box). A continuous
four-sided cap frame with 45-degree mitres sits on posts and boards at the declared height, so
the trough is deeper (24 cm) and the overall bbox is unchanged.
"""
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items import planter as _pl
from interior_engine.catalog.items import _win_batch_84_93 as base


def _plank(o,n,s,c,m,bev=1.6):
    return cube(o,n,s,c,m,bevel_mm=bev)


def _cap_frame(o,w,d,z0,z1,c,m,g=.08):
    """r23: one continuous cap frame round all four sides, four boards with true 45-degree mitres
    at the corners (0.06 cm glue line, no coincident faces). Outer edge flush with the posts."""
    A,B=w/2,d/2
    pieces=(((-A+g,-B),(A-g,-B),(A-c-g,-B+c),(-A+c+g,-B+c)),        # front
            ((A,-B+g),(A,B-g),(A-c,B-c-g),(A-c,-B+c+g)),            # right end
            ((A-g,B),(-A+g,B),(-A+c+g,B-c),(A-c-g,B-c)),            # back
            ((-A,B-g),(-A,-B+g),(-A+c,-B+c+g),(-A+c,B-c-g)))        # left end
    V=[];F=[]
    for P in pieces:
        area=sum(P[i][0]*P[(i+1)%4][1]-P[(i+1)%4][0]*P[i][1] for i in range(4))
        if area<0:P=P[::-1]
        b=len(V)
        V+=[(x,y,z0) for x,y in P]+[(x,y,z1) for x,y in P]
        F.append((b+3,b+2,b+1,b))
        F.append((b+4,b+5,b+6,b+7))
        for i in range(4):
            j=(i+1)%4
            F.append((b+i,b+j,b+4+j,b+4+i))
    return mesh_object(o,"cap_frame_mitred",V,F,[m],smooth=False,bevel_mm=1.5)


def generate(p):
    o=root("garden_planter_rect");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    # r23: no plants (the ball-cluster herbs read as clay toys); the bed is sold planted-ready with a
    # level, textured potting-mix surface. The trough rises to the declared height: a mitred cap
    # frame runs round all four sides on top of the posts and boards.
    capt=2.2
    rim=h-capt                     # top of trough boards = underside of the cap frame
    wall=24.0                      # trough board depth (two 11.7 cm boards + 0.6 cm gap)
    post=6.0
    px,py=w/2-post/2,d/2-post/2
    # four full-height corner posts, flush with the outside corners, tucked 1 mm into the cap
    for sx in (-1,1):
        for sy in (-1,1):
            _plank(o,"corner_post_%d_%d"%(sx,sy),(post,post,rim+.1),(sx*px,sy*py,(rim+.1)/2),m,2)
    # two stacked boards on every side, fixed between the posts (overlap 0.5 cm into posts);
    # the top boards run 1 mm up into the cap so all four sides meet the cap the same way
    bh=(wall-.6)/2
    for k in range(2):
        zc=rim-bh/2-k*(bh+.6)+(.05 if k==0 else 0)
        hh=bh+(.1 if k==0 else 0)
        for side,y in (("front",-d/2+1.5),("back",d/2-1.5)):
            _plank(o,"side_board_%s_%d"%(side,k),(w-2*post+1.0,3.0,hh),(0,y,zc),m,1.2)
        for side,x in (("left",-w/2+1.5),("right",w/2-1.5)):
            _plank(o,"end_board_%s_%d"%(side,k),(3.0,d-2*post+1.0,hh),(x,0,zc),m,1.2)
    # continuous mitred cap frame on all four sides
    _cap_frame(o,w,d,rim,h,6.5,m)
    # slatted floor on two bearers, inside the trough
    fz=rim-wall
    for side,y in (("front",-d/2+4.5),("back",d/2-4.5)):
        _plank(o,"floor_bearer_"+side,(w-2*post+1.0,3.0,4.0),(0,y,fz-2.0),m,1)
    nslat=7;inner=w-2*post-1.0
    for i in range(nslat):
        x=-inner/2+inner/(2*nslat)+i*inner/nslat
        _plank(o,"floor_slat_%d"%i,(inner/nslat-.8,d-6.0,2.0),(x,0,fz+1.0),m,1)
    # lower leg rails for rigidity (between posts, touching both)
    lz=h*.16
    for side,y in (("front",-py),("back",py)):
        _plank(o,"lower_rail_"+side,(w-2*post+1.0,3.0,5.0),(0,y,lz),m,1.2)
    for side,x in (("left",-px),("right",px)):
        _plank(o,"lower_rail_"+side,(3.0,d-2*post+1.0,5.0),(x,0,lz),m,1.2)
    # soil: one continuous potting-mix bed wall to wall (same textured mix and relief as the
    # published planter/long_box), edge ring buried 3.5 mm into the boards, half-buried clods
    sw,sd=w-6.0+.7,d-6.0+.7
    smat=_pl._soil_mat()
    hgt,_ring=_pl._soil(o,sw,sd,0.0,fz+1.95,rim-6.0,smat)
    _pl._clods(o,hgt,sw,sd,0.0,smat)
    return base.meta(o,w,d,h,None,parts={"container":"raised rectangular oak planting bed on four corner posts",
        "cap":"continuous mitred cap frame on all four sides","floor":"slatted drainage floor on bearers",
        "soil":"level textured potting-mix bed with clods, ready for planting"})


def install(register):
    w,d,h=104,46,68
    params={
        "width":number("width",w,round(w*.82,1),round(w*1.18,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.82,1),round(d*1.18,1),"Physical overall depth (cm)"),
        "height":number("height",h,round(h*.85,1),round(h*1.15,1),"Physical overall height (cm)"),
        "finish":choice("oak",base.FIN,"Outdoor frame or body native PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
      "mount":"floor","role":"outdoor_garden",
      "clearance_cm":{"front":40,"side":15,"behind":8},"support_surfaces":[],
      "description":"garden_planter/rect, real assembled structural parts with functional shape and explicit physical constraints. Reference asset not safety/load certified."}
    register("garden_planter","rect",generate,params,metadata,[{"relation":"floor",
      "description":"Verify real support, anchoring and clearance independently; this is visual outdoor reference only."}],
      catalog_label_params=["width","depth","height","finish"])
