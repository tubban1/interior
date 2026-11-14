"""Windows S1 #85 balcony_table/folding_rail, physically distinct assembly; all geometry in cm.

Form QA round 2 (2026-11-14): standalone generator (previously forwarded to
_win_batch_84_93.balcony_table). Each bracket is now ONE continuous extruded J-hook
profile (cantilever bearer + hook over the handrail + long inner leg with a rubber pad),
the folding struts run from the bearer front to that inner leg, and a short neutral
balcony-railing section is included as mounting context so the hook visibly wraps a rail
and the asset spans the declared 0..height envelope. The railing section is a context
part, not furniture.
"""
import math
import bpy,bmesh
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._casework import set_dynamic

# Same choices as the former shared builder (_win_batch_84_93.FIN); kept identical.
FIN=("oak","walnut","metal_dark","metal_light","lacquer_sage","lacquer_cream","terracotta")

def _profile_x(o,part,x0,x1,prof,mat,bevel_mm=1.2):
    """Extrude a closed (y,z) polygon in cm from x0 to x1 into one welded solid."""
    n=len(prof)
    verts=[(x0/100,y/100,z/100) for y,z in prof]+[(x1/100,y/100,z/100) for y,z in prof]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces+=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,o,part)
    if bevel_mm:
        b=ob.modifiers.new("real_edge_radius","BEVEL");b.width=bevel_mm/1000;b.segments=2
        ob.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
    me.materials.append(create(mat))
    return ob

def _pin_x(o,part,r,length,pos,mat="brass"):
    c=cylinder(o,part,r,length,pos,mat,vertices=24,bevel_mm=.3)
    c.rotation_euler[1]=math.pi/2
    return c

def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("balcony_table_folding_rail")
    bracket="metal_dark" if m!="metal_dark" else "metal_light"
    rail_mat="metal_light" if m!="metal_light" else "metal_dark"
    top_t=2.7;zb=h-top_t                     # underside of the slatted top
    hr=zb-3.0                                # handrail top = bearer underside at the hook
    rail_d=4.0;rail_h=4.0
    yr=d/2-.6-rail_d/2                      # handrail centre line (outer hook face ends at d/2)
    yi0,yi1=yr-rail_d/2-.6,yr-rail_d/2       # inner hook leg
    yo0,yo1=yr+rail_d/2,yr+rail_d/2+.6       # outer hook lip
    yf=-d/2+3.0                              # bearer nose
    leg_bot=hr-26.0
    bx=w*.34;bt=4.0                          # bracket x positions and plate width
    # ---- Two continuous J-hook brackets (one extruded solid each) ----
    prof=[(yf,zb),(yo1,zb),(yo1,hr-6.0),(yo0,hr-6.0),(yo0,hr),(yi1,hr),
          (yi1,leg_bot),(yi0,leg_bot),(yi0,hr-1.0),(yf,zb-2.2)]
    for i,x in enumerate((-bx,bx)):
        _profile_x(o,"rail_hook_bracket_%d"%i,x-bt/2,x+bt/2,prof,bracket,1.5)
        # Rubber pads: one under the hook on the rail, one where the inner leg bears on the balusters.
        cube(o,"hook_rubber_pad_%d"%i,(bt-.4,rail_d+.2,.4),(x,yr,hr-.2),"rubber_black",bevel_mm=.5)
        pad_y0=yi1;pad_y1=yr-1.2
        cube(o,"leg_rubber_foot_%d"%i,(bt+1.0,pad_y1-pad_y0,5.0),(x,(pad_y0+pad_y1)/2,leg_bot+3.0),"rubber_black",bevel_mm=1.0)
        # Folding strut: bearer nose underside -> inner leg, brass pivots at both ends.
        sa=(x,yf+3.0,zb-2.2-.2)
        sb=(x,yi0-.15,leg_bot+5.5)
        line(o,"folding_strut_%d"%i,[sa,sb],8,"stainless")
        _pin_x(o,"strut_pivot_top_%d"%i,.9,bt+1.0,sa)
        _pin_x(o,"strut_pivot_leg_%d"%i,.9,bt+1.0,(x,yi0-.3,leg_bot+5.5))
    # Cross battens tie the two brackets together under the top.
    cube(o,"front_batten",(2*bx+bt,3.0,2.4),(0,yf+2.0,zb-1.2),bracket,bevel_mm=1.0)
    cube(o,"rear_batten",(2*bx+bt,3.0,2.4),(0,yi0-1.6,zb-1.2),bracket,bevel_mm=1.0)
    # ---- Slatted top (finish), ends at the hook so the hook over the rail stays visible ----
    n=8;gap=.8;pw=(w-(n-1)*gap)/n
    for j in range(n):
        x=-w/2+pw/2+j*(pw+gap)
        cube(o,"top_slat_%02d"%j,(pw,yi0+.6+d/2,top_t),(x,(-d/2+yi0+.6)/2,zb+top_t/2),m,bevel_mm=2.5)
    # ---- Balcony railing section (mounting context): handrail, posts, bottom rail, balusters ----
    rt=hr-.4                                 # handrail top; the 4 mm rubber pad fills the gap
    cube(o,"context_handrail",(w,rail_d,rail_h),(0,yr,rt-rail_h/2),rail_mat,bevel_mm=4)
    post=3.6
    for sx in (-1,1):
        cube(o,"context_post_%s"%sx,(post,post,rt-rail_h),(sx*(w/2-post/2),yr,(rt-rail_h)/2),rail_mat,bevel_mm=1.5)
    cube(o,"context_bottom_rail",(w-2*post,2.4,2.4),(0,yr,9.0),rail_mat,bevel_mm=1.0)
    cube(o,"context_mid_rail",(w-2*post,2.4,2.4),(0,yr,leg_bot+3.0),rail_mat,bevel_mm=1.0)
    span=w-2*post;k=max(4,int(span/11.0))
    for i in range(k):
        x=-span/2+(i+.5)*span/k
        cube(o,"context_baluster_%02d"%i,(1.6,1.6,rt-rail_h-10.2),(x,yr,10.2+(rt-rail_h-10.2)/2),rail_mat,bevel_mm=.6)
    set_dynamic(o,support_surfaces=[{"name":"main","kind":"top","surface_height_cm":h,"size_cm":[w,round(yi0+.6+d/2,2)],
        "center_cm":[0,round((-d/2+yi0+.6)/2,2),h],"max_load_kg":15}],
        component_rules={"installation":"balcony handrail hook; J-hook brackets wrap a %.0fx%.0f cm handrail"%(rail_d,rail_h),
                         "folding":"two hinged diagonal struts from bearer nose to the inner hook leg",
                         "context_parts":["context_handrail","context_post_*","context_bottom_rail","context_mid_rail","context_baluster_*"],
                         "orientation":"tabletop shown deployed","material_slots":{"top":m,"brackets":bracket}})
    return o

def install(register):
    w,d,h=95,50,74
    params={
        "width":number("width",w,round(w*.82,1),round(w*1.18,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.82,1),round(d*1.18,1),"Physical overall depth (cm)"),
        "height":number("height",h,round(h*.85,1),round(h*1.15,1),"Physical overall height (cm)"),
        "finish":choice("oak",FIN,"Outdoor frame or body native PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
      "mount":"wall","role":"outdoor_garden",
      "clearance_cm":{"front":40,"side":15,"behind":8},"support_surfaces":[],
      "description":"balcony_table/folding_rail, real assembled structural parts with functional shape and explicit physical constraints. Reference asset not safety/load certified."}
    register("balcony_table","folding_rail",generate,params,metadata,[{"relation":"wall",
      "description":"Verify real support, anchoring and clearance independently; this is visual outdoor reference only."}],
      catalog_label_params=["width","depth","height","finish"])
