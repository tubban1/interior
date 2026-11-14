"""Independent S1 parametric form gaming_chair/office, Windows slots 101-110.

2026-11-14 form QA round 2: the chair read as a generic boxy office chair, its arm pads floated
over brown blocks and the casters were flat pucks. Now a racing-style gaming chair (back on +Y):
- five-star base with tapered legs, twin-wheel casters (two wheels + hood + swivel stem per leg),
  gas lift with dust bellows and a tilt mechanism plate with lever;
- bucket seat: seat pan with raised, inward-angled side bolsters;
- high reclined back with side wings, shoulder wings and an integrated narrower headrest with two
  harness slots, plus a neck pillow and a lumbar pillow strapped onto the front;
- 4D armrests: L-bracket from the mechanism, vertical arm post with adjuster button, pad seated
  directly on the post.
Accent panels use leather_brown, main upholstery leather_black. Deterministic, cm.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_101_110 as base
from interior_engine.catalog.items._casework import set_dynamic

MAIN="leather_black";ACC="leather_brown";FR="metal_dark"


def generate(p):
    w,d,h=p["width"],p["depth"],p["height"]
    o=root("gaming_chair_office")
    # ---- base -----------------------------------------------------------------------
    R=min(w,d)/2-4.5
    hub_z=11.0
    cylinder(o,"base_hub",5.0,6,(0,0,hub_z),FR,vertices=48,bevel_mm=4)
    for j in range(5):
        a=-math.pi/2+j*2*math.pi/5
        cx,cy=math.cos(a),math.sin(a)
        L=R-3
        leg=cube(o,"star_leg_%d"%j,(L,5.0,3.6),(cx*(L/2+2),cy*(L/2+2),hub_z-1.2),FR,bevel_mm=8)
        leg.rotation_euler[2]=a
        tx,ty=cx*R,cy*R
        cylinder(o,"caster_stem_%d"%j,.9,1.6,(tx,ty,8.0),"stainless",vertices=16,bevel_mm=.5)
        hood=cube(o,"caster_hood_%d"%j,(5.4,4.6,2.6),(tx,ty,6.6),FR,bevel_mm=8)
        hood.rotation_euler[2]=a
        for s in (-1,1):   # twin wheels either side of the hood, axle across the leg direction
            wx,wy=tx-cy*s*1.9,ty+cx*s*1.9
            wh=cylinder(o,"caster_wheel_%d_%d"%(j,s),2.9,1.5,(wx,wy,2.9),"rubber_black",vertices=32,bevel_mm=4)
            wh.rotation_euler[0]=math.pi/2;wh.rotation_euler[2]=a   # axle perpendicular to the leg
    # gas lift, bellows, mechanism
    cylinder(o,"gas_lift_bellows",3.6,12,(0,0,hub_z+3+6),"rubber_black",vertices=32,bevel_mm=3)
    cylinder(o,"gas_lift_column",2.6,14,(0,0,hub_z+15+5),"stainless",vertices=32,bevel_mm=1)
    mech_z=hub_z+15+12
    cube(o,"tilt_mechanism",(26,24,4),(0,-2,mech_z),FR,bevel_mm=4)
    cube(o,"tilt_lever",(12,1.4,1.4),(w*.17+4,-8,mech_z-.5),FR,bevel_mm=4)
    # ---- bucket seat ----------------------------------------------------------------
    seat_z0=mech_z+2
    sw,sd=w*.60,d*.66
    th=math.radians(8)                      # back recline
    pz=seat_z0+6
    top=(h-pz-1.5)/math.cos(th)             # local height available above the pivot
    # pivot y chosen so the reclined headrest back stays inside the declared depth
    py=d/2-9*math.cos(th)-top*math.sin(th)-.8
    sy=max(py-sd/2+2,-d/2+sd/2+.5)
    soft(o,"seat_pan",(sw,sd,10),(0,sy,seat_z0+5),MAIN,round_cm=4)
    for s in (-1,1):
        b=soft(o,"seat_bolster_%d"%s,(9,sd*.96,10),(s*(sw/2-1.5),sy,seat_z0+8),ACC,round_cm=4)
        b.rotation_euler[1]=s*math.radians(14)
    # ---- reclined back (tilt about X; top toward +Y) --------------------------------
    def at(yl,zl):                          # local (forward-thickness y, up z) -> world (y,z)
        return py+yl*math.cos(th)+zl*math.sin(th),pz-yl*math.sin(th)+zl*math.cos(th)
    def part(fn,n,size,x,yl,zl,mat,**k):
        yy,zz=at(yl,zl)
        ob=fn(o,n,size,(x,yy,zz),mat,**k)
        ob.rotation_euler[0]=-th
        return ob
    bh=top*.80;hh=top-bh                    # back panel + headrest heights
    bw=w*.58
    part(soft,"back_panel",(bw,9,bh),0,4.5,bh/2,MAIN,round_cm=4)
    part(cube,"back_shell",(bw-4,2,bh-6),0,10,bh/2,FR,bevel_mm=8)
    for s in (-1,1):
        wg=part(soft,"back_side_wing_%d"%s,(8,11,bh*.62),s*(bw/2-1),1.5,bh*.36,ACC,round_cm=4)
        wg.rotation_euler[2]=-s*math.radians(12)
        sh=part(soft,"shoulder_wing_%d"%s,(10,11,bh*.26),s*(bw/2-.5),1.5,bh*.84,ACC,round_cm=4)
        sh.rotation_euler[2]=-s*math.radians(16)
    part(soft,"headrest",(bw*.62,9,hh+3),0,4.5,bh+hh/2-1.5,MAIN,round_cm=4)
    for s in (-1,1):
        part(cube,"harness_slot_%d"%s,(2.4,.6,7),s*bw*.17,-.1,bh+hh*.45,"rubber_black",bevel_mm=2)
    part(soft,"neck_pillow",(22,6,10),0,-2.5,bh+hh*.05,ACC,round_cm=3)
    part(soft,"lumbar_pillow",(30,7,14),0,-3,bh*.20,ACC,round_cm=3.5)
    # back bracket: horizontal plate from the mechanism, upright plate bolted to the back shell
    yb_low=at(11.5,-8)[0]
    cube(o,"back_bracket_plate",(8,yb_low+1-8,2.5),(0,(8+yb_low+1)/2,mech_z),FR,bevel_mm=4)
    part(cube,"back_bracket_upright",(8,2,22),0,11.5,3,FR,bevel_mm=4)
    # ---- 4D armrests ----------------------------------------------------------------
    ax=w/2-5.0
    pad_z=seat_z0+24
    for s in (-1,1):
        cube(o,"arm_bracket_%d"%s,(ax-10,4,2.5),(s*(10+(ax-10)/2),-2,mech_z-1),FR,bevel_mm=4)
        cube(o,"arm_post_%d"%s,(4,6,pad_z-mech_z),(s*ax,-2,(mech_z-2.25+pad_z-1.6)/2+.6),FR,bevel_mm=6)
        cube(o,"arm_adjust_button_%d"%s,(1.2,2.2,1.2),(s*(ax+2.3),-4,pad_z-6),"rubber_black",bevel_mm=3)
        soft(o,"arm_pad_%d"%s,(8,26,3.2),(s*ax,-4,pad_z),"rubber_black",round_cm=1.4)
    set_dynamic(o,component_rules={"topology":"racing-style gaming chair: five-star base with twin-wheel casters, gas lift, bucket seat with bolsters, winged high back with headrest and harness slots, neck and lumbar pillows, 4D armrests on posts",
                                   "material_slots":{"upholstery":MAIN,"accent":ACC,"frame":FR,"casters":"rubber_black"}},
                support_surfaces=[])
    return o


def install(register):
    w,d,h=71,73,132
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for gaming_chair/office; reference asset only, no safety certification."}
    register("gaming_chair","office",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
