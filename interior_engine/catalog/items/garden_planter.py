"""Windows S1 #89 garden_planter/rect, physically distinct assembly; all geometry in cm.

2026-11-14 form QA round 2 (standalone generator, no longer forwards to _win_batch_84_93):
the terracotta "irrigation divider" bars over the soil read as a foosball table and the black
drain cylinders hung detached below the trough. The trough is now a raised oak planter on four
full-height corner posts with two stacked boards per side, a slatted floor on bearers, lower
leg rails, a soil bed with mounded soil and three groups of planting (two low leafy herb
clumps and a taller centre plant on stems) that reaches the declared height. No part is below
z=0 and every part touches its neighbour.
"""
import math
import bpy
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,line,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items import _win_batch_84_93 as base


def _plank(o,n,s,c,m,bev=1.6):
    return cube(o,n,s,c,m,bevel_mm=bev)


def _blob(o,n,radii,c,mat,seg=20,rings=10):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,radius=1,
                                         location=tuple(v/100 for v in c))
    ob=attach(bpy.context.object,o,n)
    ob.scale=tuple(r/100 for r in radii)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for poly in ob.data.polygons:poly.use_smooth=True
    ob.data.materials.append(create(mat))
    return ob


def generate(p):
    o=root("garden_planter_rect");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    rim=h*.80                      # top of trough boards
    wall=20.0                      # trough board depth (two 9.7 cm boards + gap)
    post=6.0
    px,py=w/2-post/2,d/2-post/2
    # four full-height corner posts, flush with the outside corners
    for sx in (-1,1):
        for sy in (-1,1):
            _plank(o,"corner_post_%d_%d"%(sx,sy),(post,post,rim+1.0),(sx*px,sy*py,(rim+1.0)/2),m,2)
    # two stacked boards on every side, fixed between the posts (overlap 0.5 cm into posts)
    bh=(wall-.6)/2
    for k in range(2):
        zc=rim-bh/2-k*(bh+.6)
        for side,y in (("front",-d/2+1.5),("back",d/2-1.5)):
            _plank(o,"side_board_%s_%d"%(side,k),(w-2*post+1.0,3.0,bh),(0,y,zc),m,1.2)
        for side,x in (("left",-w/2+1.5),("right",w/2-1.5)):
            _plank(o,"end_board_%s_%d"%(side,k),(3.0,d-2*post+1.0,bh),(x,0,zc),m,1.2)
    # top capping rail on the long sides
    for side,y in (("front",-d/2+2.5),("back",d/2-2.5)):
        _plank(o,"cap_rail_"+side,(w-2*post+1.0,5.0,1.0),(0,y,rim+.5),m,1)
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
    # soil bed: fill to 3 cm under the rim with low mounds on top
    sw,sd=w-7.0,d-7.0
    sz0,sz1=fz+2.0,rim-3.0
    _plank(o,"soil_fill",(sw,sd,sz1-sz0),(0,0,(sz0+sz1)/2),"soil",3)
    for i,(fx,fy,r) in enumerate(((-.36,.10,7),(-.12,-.18,6),(.14,.16,6.5),(.36,-.12,7),(0,.0,8))):
        _blob(o,"soil_mound_%d"%i,(r,min(r,sd*.35),1.6),(fx*sw,fy*sd,sz1),"soil")
    # planting: two low leafy herb clumps and a taller centre plant reaching the declared height
    ry=min(9.0,sd/2-1.5)
    for gi,gx in enumerate((-w*.30,w*.30)):
        leaves=((0,0,5.5,"leaf_green"),(-5,-3,4.2,"leaf_olive"),(5,3,4.5,"leaf_olive"),
                (4,-4,3.8,"leaf_green"),(-4,4,4.0,"leaf_green"),(0,0,8.5,"leaf_olive"))
        for li,(dx,dy,dz,mat) in enumerate(leaves):
            r=6.5 if li==0 else 4.6
            _blob(o,"herb_%d_leaf_%d"%(gi,li),(r,min(r,ry*.75),r*.62),(gx+dx,max(-ry,min(ry,dy)),sz1+dz),mat)
    top=h
    stem_top=top-6.0
    for si,(sx,sy) in enumerate(((-3,0),(3,1),(0,-2))):
        line(o,"centre_plant_stem_%d"%si,[(sx*.3,sy*.3,sz1),(sx*.7,sy*.6,(sz1+stem_top)/2),(sx,sy,stem_top)],5,"stem_green")
    crown=((0,0,stem_top+1.5,6.5,4.5),(-5,1,stem_top-2,4.5,3.4),(5,-1,stem_top-3,4.5,3.4),
           (-3,-3,stem_top-8,4.0,3.0),(3,3,stem_top-10,4.0,3.0),(0,2,sz1+6,6.0,4.0))
    for ci,(cx,cy,cz,r,rz) in enumerate(crown):
        _blob(o,"centre_plant_foliage_%d"%ci,(r,min(r,ry*.8),rz),(cx,cy,min(cz,top-rz)),"leaf_green" if ci%2==0 else "leaf_dark")
    return base.meta(o,w,d,h,None,parts={"container":"raised rectangular oak planting bed on four corner posts",
        "floor":"slatted drainage floor on bearers","soil":"separate soil material with mounds",
        "planting":"two herb clumps and one taller centre plant"})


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
