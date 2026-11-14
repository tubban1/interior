"""Independent S1 parametric form screen_fabric/roller, Windows slots 121-130.

2026-11-14 form QA r1b (the 140 cm "roller" cylinder stood upright and passed through the
screen, no stand, flat grey panel, bbox 135.8x239 vs 140x180): standalone generator (no longer
forwards to _win_batch_121_130.screen_fabric). Floor-rising pull-up projection screen: a
horizontal roller cassette on two swing-out floor feet, matte white screen fabric rising from
the cassette slot with a black masking border, an aluminium top bar, and a telescopic
scissor/centre post BEHIND the fabric carrying the top bar. Fits width x depth x height.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")  # == _win_batch_121_130.FIN


def generate(p):
    w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    o=root("screen_fabric_roller")
    foot_h=1.6
    case_d=min(9.0,d*.6); case_h=8.5
    case_z0=foot_h; case_z1=foot_h+case_h
    # Swing-out floor feet span the full declared depth.
    for sx,n in ((-1,"left"),(1,"right")):
        x=sx*(w/2-9)
        cube(o,"floor_foot_"+n,(4.0,d,foot_h),(x,0,foot_h/2),"metal_dark",bevel_mm=3)
        for sy in (-1,1):
            cylinder(o,"foot_pad_%s_%s"%(n,"front" if sy<0 else "rear"),1.4,.4,(x,sy*(d/2-1.6),.2),"rubber_black",vertices=16,bevel_mm=.5)
    # Roller cassette (horizontal) with end caps; the roller tube is visible in the slot.
    cube(o,"roller_cassette",(w-3,case_d,case_h),(0,0,case_z0+case_h/2),m,bevel_mm=6)
    for sx,n in ((-1,"left"),(1,"right")):
        cube(o,"cassette_end_cap_"+n,(1.6,case_d+.6,case_h+.6),(sx*(w/2-.8),0,case_z0+case_h/2),"metal_dark",bevel_mm=4)
    tube=cylinder(o,"roller_core",1.6,w-8,(0,0,case_z1-1.2),"metal_light",vertices=24,bevel_mm=0)
    tube.rotation_euler[1]=math.pi/2
    # Fabric rises from the cassette slot to the top bar.
    fab_w=w-10; fab_z0=case_z1-1.5; bar_h=2.6
    fab_z1=h-bar_h+.4
    fab_h=fab_z1-fab_z0
    cube(o,"projection_fabric",(fab_w,.25,fab_h),(0,0,fab_z0+fab_h/2),"cotton_white",bevel_mm=0)
    # Black masking border printed on the front face (slightly proud of the fabric).
    mb=5.0; ms=3.0; mz0=fab_z0+1.5
    cube(o,"black_border_top",(fab_w,.06,mb*1.6),(0,-.15,fab_z1-mb*.8),"vinyl_charcoal",bevel_mm=0)
    cube(o,"black_border_bottom",(fab_w,.06,mb*3),(0,-.15,mz0+mb*1.5),"vinyl_charcoal",bevel_mm=0)
    for sx,n in ((-1,"left"),(1,"right")):
        cube(o,"mask_side_"+n,(ms,.06,fab_h-1.5),(sx*(fab_w/2-ms/2),-.15,mz0+(fab_h-1.5)/2),"vinyl_charcoal",bevel_mm=0)
    # Aluminium top bar with a centre hook bracket.
    cube(o,"top_tension_bar",(fab_w+2,2.4,bar_h),(0,.4,h-bar_h/2),"metal_light",bevel_mm=6)
    # Telescopic centre post behind the fabric (two sections) with a scissor brace.
    py=1.9
    line(o,"post_lower_section",[(0,py,case_z1-.5),(0,py,case_z1+(h-case_z1)*.5)],11,"metal_dark")
    line(o,"post_upper_section",[(0,py,case_z1+(h-case_z1)*.45),(0,py,h-bar_h+.3)],8,"metal_dark")
    cube(o,"post_top_bracket",(5,2.2,2.2),(0,1.2,h-bar_h-.6),"metal_dark",bevel_mm=.8)
    cube(o,"post_base_bracket",(7,case_d*.5+.2,2.0),(0,case_d*.25,case_z1+.6),"metal_dark",bevel_mm=.8)
    for sx in (-1,1):
        line(o,"scissor_arm_%s"%("left" if sx<0 else "right"),
             [(0,py,case_z1+(h-case_z1)*.32),(sx*fab_w*.28,py+.2,case_z1+.2)],5,"metal_dark")
    set_dynamic(o,component_rules={"topology":"floor-rising projection screen: roller cassette on swing-out feet, fabric with masking, top bar on rear telescopic post",
                                   "material_slots":{"main":"existing_pbr"}},support_surfaces=[])
    return o


def install(register):
    w,d,h=140,15,180
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for screen_fabric/roller; reference asset only, no safety certification."}
    register("screen_fabric","roller",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
