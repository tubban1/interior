"""Windows S1 #85 balcony_table/folding_rail, physically distinct assembly; all geometry in cm.

Form QA round 2 (2026-11-14): standalone generator (previously forwarded to
_win_batch_84_93.balcony_table). Each bracket is ONE continuous extruded J-hook
profile (cantilever bearer + hook over the handrail + long inner leg with a rubber pad),
the folding struts run from the bearer front to that inner leg.
Repair r23 (2026-11-20): the stand-in balcony railing is no longer baked into the
product. The asset is sold as table top + folding brackets + hook clamps only; the rail
is implied by the open hook channel, its rubber seat and the thumb-screw clamps.
Repair r25 (2026-11-20): hook throat widened to an 8.5 cm clear channel (fits 4-8 cm
handrails); the clamp pad is retracted flush against the outer lip and the thumb screw
stands off the lip on an exposed shank, so the clamp shows real travel.
The top surface sits at z=height (mounting height); the inner anti-tip leg drop scales
with height, so the bbox starts at the leg feet, not at the floor.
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

LEG_K=.35   # inner anti-tip leg drop as a fraction of height (26 cm at the 74 cm default)
TOP_T=2.7;HOOK_DROP=3.0

def bbox_for(w,d,h):
    zmin=h-TOP_T-HOOK_DROP-LEG_K*h
    return {"min":[-w/2,-d/2,round(zmin,3)],"max":[w/2,d/2,h],"size":[w,d,round(h-zmin,3)]}

def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("balcony_table_folding_rail")
    bracket="metal_dark" if m!="metal_dark" else "metal_light"
    top_t=TOP_T;zb=h-top_t                   # underside of the slatted top
    hr=zb-HOOK_DROP                          # implied handrail top = hook channel ceiling
    throat=8.5                               # clear hook channel with the clamp pad retracted
    rail_min,rail_max=4.0,8.0                # handrail widths the clamp range covers
    rail_h=4.0
    knob_t=1.2;shank_out=2.6                 # thumb-screw knob and its exposed travel outside the lip
    pad_t=.6
    yo1=d/2-knob_t-shank_out                 # outer face of the outer hook lip
    yo0=yo1-.6                               # inner face of the outer hook lip
    yi1=yo0-pad_t+.05-throat                 # inner face of the inner hook leg
    yi0=yi1-.6
    yr=(yi1+yo0)/2                           # hook channel centre line
    yf=-d/2+3.0                              # bearer nose
    leg_bot=hr-LEG_K*h
    bx=w*.34;bt=4.0                          # bracket x positions and plate width
    # ---- Two continuous J-hook brackets (one extruded solid each) ----
    prof=[(yf,zb),(yo1,zb),(yo1,hr-6.0),(yo0,hr-6.0),(yo0,hr),(yi1,hr),
          (yi1,leg_bot),(yi0,leg_bot),(yi0,hr-1.0),(yf,zb-2.2)]
    for i,x in enumerate((-bx,bx)):
        _profile_x(o,"rail_hook_bracket_%d"%i,x-bt/2,x+bt/2,prof,bracket,1.5)
        # Rubber pads: one under the hook on the rail, one where the inner leg bears on the balusters.
        cube(o,"hook_rubber_pad_%d"%i,(bt-.4,yo0-yi1+.2,.4),(x,yr,hr-.2),"rubber_black",bevel_mm=.5)
        pad_y0=yi1;pad_y1=yi1+.8
        cube(o,"leg_rubber_foot_%d"%i,(bt+1.0,pad_y1-pad_y0,5.0),(x,(pad_y0+pad_y1)/2,leg_bot+3.0),"rubber_black",bevel_mm=1.0)
        # Folding strut: bearer nose underside -> inner leg, brass pivots at both ends.
        sa=(x,yf+3.0,zb-2.2-.2)
        sb=(x,yi0-.15,leg_bot+5.5)
        line(o,"folding_strut_%d"%i,[sa,sb],8,"stainless")
        _pin_x(o,"strut_pivot_top_%d"%i,.9,bt+1.0,sa)
        _pin_x(o,"strut_pivot_leg_%d"%i,.9,bt+1.0,(x,yi0-.3,leg_bot+5.5))
        # Hook clamp: thumb screw through the outer lip, shown backed out: the pressure pad
        # is retracted flush against the lip, the shank runs out through a welded nut and
        # the knob stands off the lip by the screw's remaining travel.
        zc=hr-rail_h*.6
        sy0=yo0-pad_t+.1;sy1=d/2-.8
        sc=cylinder(o,"clamp_screw_%d"%i,.45,sy1-sy0,(x,(sy0+sy1)/2,zc),"stainless",vertices=16,bevel_mm=.2)
        sc.rotation_euler[0]=math.pi/2
        kb=cylinder(o,"clamp_knob_%d"%i,1.5,1.2,(x,d/2-.6,zc),"rubber_black",vertices=24,bevel_mm=2)
        kb.rotation_euler[0]=math.pi/2
        cube(o,"clamp_pressure_pad_%d"%i,(bt-.6,pad_t,2.4),(x,yo0-pad_t/2+.05,zc),"rubber_black",bevel_mm=.5)
        nt=cylinder(o,"clamp_lip_nut_%d"%i,.85,.8,(x,yo1+.35,zc),"stainless",vertices=6,bevel_mm=.3)
        nt.rotation_euler[0]=math.pi/2
    # Cross battens tie the two brackets together under the top. Repair r24: they run
    # (almost) the full top width so every slat, including the two outermost ones, sits on
    # both battens; top face sinks .05 cm into the slats (no coplanar faces).
    bl=w-3.0;bz=zb-1.15
    by_f=yf+2.0;by_r=yi0-1.6
    cube(o,"front_batten",(bl,3.0,2.4),(0,by_f,bz),bracket,bevel_mm=1.0)
    cube(o,"rear_batten",(bl,3.0,2.4),(0,by_r,bz),bracket,bevel_mm=1.0)
    # Front edge rail just behind the slat noses, screwed to every slat: one continuous
    # frame member so the top reads as a single rigid framed panel from the front.
    ey=-d/2+1.4
    cube(o,"front_edge_rail",(bl,1.6,2.4),(0,ey,bz),bracket,bevel_mm=1.0)
    # ---- Slatted top (finish), ends at the hook so the hook over the rail stays visible ----
    n=8;gap=.8;pw=(w-(n-1)*gap)/n
    for j in range(n):
        x=-w/2+pw/2+j*(pw+gap)
        cube(o,"top_slat_%02d"%j,(pw,yi0+.6+d/2,top_t),(x,(-d/2+yi0+.6)/2,zb+top_t/2),m,bevel_mm=2.5)
        # Two stainless screws per slat per batten, driven up from the batten underside.
        for k,by in enumerate((by_f,by_r,ey)):
            for s,dx in enumerate((-pw*.22,pw*.22)):
                if abs(abs(x+dx)-bx)<bt/2+.6: continue   # would sit inside a bracket plate
                cylinder(o,"slat_screw_%02d_%d_%d"%(j,k,s),.42,.3,(x+dx,by,bz-1.2-.1),"stainless",vertices=16,bevel_mm=.3)
    set_dynamic(o,support_surfaces=[{"name":"main","kind":"top","surface_height_cm":h,"size_cm":[w,round(yi0+.6+d/2,2)],
        "center_cm":[0,round((-d/2+yi0+.6)/2,2),h],"max_load_kg":15}],
        component_rules={"installation":"balcony handrail hook; J-hook brackets wrap a %.0f-%.0f cm wide handrail"%(rail_min,rail_max),
                         "folding":"two hinged diagonal struts from bearer nose to the inner hook leg",
                         "rail_implied":"no railing included; hook channel %.1f cm clear, thumb-screw clamp takes up the slack, top surface at mounting height"%throat,
                         "orientation":"tabletop shown deployed","material_slots":{"top":m,"brackets":bracket}})
    return o

def install(register):
    w,d,h=95,50,74
    params={
        "width":number("width",w,round(w*.82,1),round(w*1.18,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.82,1),round(d*1.18,1),"Physical overall depth (cm)"),
        "height":number("height",h,round(h*.85,1),round(h*1.15,1),"Physical overall height (cm)"),
        "finish":choice("oak",FIN,"Outdoor frame or body native PBR finish")}
    metadata={"bbox_cm":bbox_for(w,d,h),
      "mount":"wall","role":"outdoor_garden",
      "clearance_cm":{"front":40,"side":15,"behind":8},"support_surfaces":[],
      "description":"balcony_table/folding_rail, real assembled structural parts with functional shape and explicit physical constraints. Reference asset not safety/load certified."}
    register("balcony_table","folding_rail",generate,params,metadata,[{"relation":"wall",
      "description":"Verify real support, anchoring and clearance independently; this is visual outdoor reference only."}],
      catalog_label_params=["width","depth","height","finish"])
