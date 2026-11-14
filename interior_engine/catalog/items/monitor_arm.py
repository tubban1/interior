"""Independent S1 parametric form monitor_arm/single, Windows slots 121-130.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to _win_batch_121_130).
A gas-spring single monitor arm on a C desk clamp: clamp (top plate, spine, lower jaw, screw
and pressure pad), pole with height collar, pole-top swivel, a lower and an upper box-section
arm segment each ending in real joint knuckles, gas spring cylinder under the lower segment,
cable clips, and a swivel/tilt head carrying the VESA plate. Every link starts and ends inside
a knuckle, so nothing floats.
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._casework import set_dynamic

FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")
ARM="metal_dark"; JOINT="metal_light"

def _beam(o,part,a,b,size_y,size_z,mat,bevel=4.0):
    """Box-section link between points a and b (x/z plane), cm."""
    dx,dz=b[0]-a[0],b[2]-a[2];L=math.hypot(dx,dz)
    ob=cube(o,part,(L,size_y,size_z),((a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2),mat,bevel_mm=bevel)
    ob.rotation_euler[1]=-math.atan2(dz,dx)
    return ob

def _rod(o,part,a,b,r,mat):
    """Cylinder from a to b in the x/z plane, cm."""
    dx,dz=b[0]-a[0],b[2]-a[2];L=math.hypot(dx,dz)
    ob=cylinder(o,part,r,L,((a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2),mat,vertices=24,bevel_mm=.6)
    ob.rotation_euler[1]=math.atan2(dx,dz)
    return ob

def generate(p):
    w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    o=root("monitor_arm_single")
    x0=-w/2+5.5                    # pole axis
    # ---- C desk clamp (desk board would sit between pressure pad and top plate)
    cube(o,"clamp_top_plate",(9,12,1.4),(x0,0,7.3),ARM,bevel_mm=3)
    cube(o,"clamp_spine",(9,1.8,8.0),(x0,5.1,4.0),ARM,bevel_mm=3)
    cube(o,"clamp_lower_jaw",(7,9,1.4),(x0,1.4,.7),ARM,bevel_mm=3)
    cylinder(o,"clamp_screw",.55,2.4,(x0,0,2.6),JOINT,vertices=16,bevel_mm=.2)
    cylinder(o,"clamp_pressure_pad",2.4,.6,(x0,0,4.1),"rubber_black",vertices=32,bevel_mm=.5)
    cylinder(o,"clamp_top_pad",4.0,.4,(x0,0,6.4),"rubber_black",vertices=32,bevel_mm=.3)
    # ---- pole, height collar, pole-top swivel
    zt=h*.52
    cylinder(o,"pole",1.6,zt-8.0,(x0,0,8.0+(zt-8.0)/2),JOINT,vertices=32,bevel_mm=.8)
    cylinder(o,"pole_base_collar",2.5,1.6,(x0,0,8.8),ARM,vertices=32,bevel_mm=.6)
    cylinder(o,"height_stop_collar",2.3,2.0,(x0,0,zt-5.0),m,vertices=32,bevel_mm=.6)
    cylinder(o,"pole_top_swivel",2.6,4.0,(x0,0,zt+1.0),ARM,vertices=32,bevel_mm=1.0)
    # ---- lower arm segment (rises to the elbow) with gas spring
    js=(x0,0,zt+2.0)
    je=(x0+w*.42,0,h*.80)
    cylinder(o,"shoulder_knuckle",2.3,5.0,js,JOINT,vertices=32,bevel_mm=1.0)
    _beam(o,"lower_arm_segment",js,je,3.4,4.0,ARM)
    ang=math.atan2(je[2]-js[2],je[0]-js[0])
    nx,nz=math.sin(ang),-math.cos(ang)   # downward normal of the segment
    g0=(js[0]+(je[0]-js[0])*.15+nx*2.8,0,js[2]+(je[2]-js[2])*.15+nz*2.8)
    gm=(js[0]+(je[0]-js[0])*.55+nx*2.8,0,js[2]+(je[2]-js[2])*.55+nz*2.8)
    g1=(js[0]+(je[0]-js[0])*.85+nx*2.4,0,js[2]+(je[2]-js[2])*.85+nz*2.4)
    _rod(o,"gas_spring_cylinder",g0,gm,.95,JOINT)
    _rod(o,"gas_spring_rod",gm,g1,.45,"stainless")
    for k,t in enumerate((.15,.85)):
        c=(js[0]+(je[0]-js[0])*t+nx*1.4,0,js[2]+(je[2]-js[2])*t+nz*1.4)
        _rod(o,"gas_spring_mount_%d"%k,(c[0]-nx*1.0,0,c[2]-nz*1.0),(c[0]+nx*1.4,0,c[2]+nz*1.4),.5,ARM)
    # ---- elbow + upper arm segment (level, slightly down) to the head
    cylinder(o,"elbow_knuckle",2.5,6.0,je,JOINT,vertices=32,bevel_mm=1.0)
    jh=(w/2-8.5,0,h*.72)
    _beam(o,"upper_arm_segment",je,jh,3.2,3.6,ARM)
    for k,t in enumerate((.35,.70)):
        c=(je[0]+(jh[0]-je[0])*t,0,je[2]+(jh[2]-je[2])*t)
        cube(o,"cable_clip_%d"%k,(2.2,3.8,1.2),(c[0],0,c[2]-2.2),"rubber_black",bevel_mm=3)
    # ---- swivel / tilt head with VESA 100 plate facing the user (-Y)
    cylinder(o,"head_swivel_knuckle",2.2,5.0,jh,JOINT,vertices=32,bevel_mm=1.0)
    cube(o,"tilt_yoke",(3.4,4.6,4.0),(jh[0],-2.6,jh[2]),ARM,bevel_mm=4)
    tilt=cylinder(o,"tilt_axle",1.2,7.0,(jh[0],-4.6,jh[2]),JOINT,vertices=24,bevel_mm=.5)
    tilt.rotation_euler[1]=math.pi/2
    cube(o,"vesa_plate",(12.5,.8,12.5),(jh[0],-6.0,jh[2]),ARM,bevel_mm=2)
    for x in (-5,5):
        for z in (-5,5):
            b=cylinder(o,"vesa_screw_%d_%d"%(x,z),.55,.5,(jh[0]+x,-6.55,jh[2]+z),"stainless",vertices=16,bevel_mm=.2)
            b.rotation_euler[0]=math.pi/2
    set_dynamic(o,component_rules={"topology":"C desk clamp, pole, gas-spring lower segment, elbow, upper segment, swivel/tilt VESA head",
        "material_slots":{"arm":ARM,"joints":JOINT,"collar":m}},support_surfaces=[])
    return o

def install(register):
    w,d,h=65,35,55
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for monitor_arm/single; reference asset only, no safety certification."}
    register("monitor_arm","single",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
