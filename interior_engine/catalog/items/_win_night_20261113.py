"""Windows S3 authored parametric topology for S1 slots 51-60.
Source-only candidate implementation, not an approved/published asset.
All lengths are centimeters, boxes physically assembled from distinct parts.
"""
import math
import bpy
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

# S0/S1 canonical IDs. Family-level dimensions vary but don't create forms.
SPECS = {
 "pegboard":("freestanding",95,35,175,"storage","floor"),
 "shoe_rack":("shelf",95,34,116,"storage","floor"),
 "tire_rack":("four_wheel",125,68,145,"storage","floor"),
 "tool_chest":("roller",80,48,92,"storage","floor"),
 "utility_cart":("three_tier",73,47,91,"storage","floor"),
 "vehicle_shelter":("carport",320,550,265,"storage","floor"),
 "wall_key_panel":("hooks",54,8,24,"storage","wall"),
 "wall_washer":("linear",100,18,13,"lighting","wall"),
 "workbench":("metal",150,72,94,"storage","floor"),
 "workbench_desk":("fixed",145,68,77,"workstations","floor")
}
MATS=("oak","walnut","metal_dark","lacquer_cream","lacquer_sage")
def install_spec(register,family,form,fn):
    expected,w,d,h,category,mount=SPECS[family]
    assert form==expected
    ps={"width":number("width",w,round(w*.78,1),round(w*1.28,1),"Overall assembled outside width (cm)"),
        "depth":number("depth",d,round(d*.78,1),round(d*1.25,1),"Overall assembled front-to-back depth (cm)"),
        "height":number("height",h,round(h*.80,1),round(h*1.20,1),"Overall height including frame/supports (cm)"),
        "finish":choice("oak" if family in ("pegboard","shoe_rack","workbench_desk") else "metal_dark",MATS,"Main finish, mapped to existing PBR material slot")}
    md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":mount,"role":category,"clearance_cm":{"front":55 if mount=="floor" else 20,"side":10,"behind":5},
        "support_surfaces":[],"description":"Parametric real-part "+family+"/"+form+" reference model; illustrative geometry, no load/installation certification."}
    relation="floor" if mount=="floor" else "wall"
    register(family,form,fn,ps,md,[{"relation":relation,"description":"Leave real clearance at functional access points; only layout reference, not structural approval."}],
             catalog_label_params=["width","depth","height","finish"])
def support(o,w,d,h,kind="shelf",load=20):
    set_dynamic(o,support_surfaces=[{"name":"primary","kind":kind,"surface_height_cm":h,
      "size_cm":[w,d],"center_cm":[0,0,h],"max_load_kg":load}],
      component_rules={"stretch_zone":["width","depth"],"material_slots":{"main":"wood_or_metal","detail":"metal_or_diffuser"},
                       "anchor_rules":{"floor_contact":[0,0,0]}})
def part(o,name,size,pos,mat,edge=1.4):
    return cube(o,name,size,pos,mat,bevel_mm=edge)
def wheel(o,name,x,y,z,r=5):
    ob=cylinder(o,name,r,2.8,(x,y,z),"metal_dark",vertices=40)
    ob.rotation_euler[0]=math.pi/2
    return ob
def bar(o,name,a,b,material="metal_dark",radius=4.0):
    return line(o,name,[a,b],radius,material)

def pegboard(p):
    o=root("pegboard_freestanding");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    for sign in (-1,1):
        x=sign*(w/2-6)
        part(o,"upright_%s"%sign,(3.5,3.5,h-10),(x,0,(h-10)/2+5),"metal_dark")
        part(o,"foot_%s"%sign,(9,d,5),(x,0,2.5),"metal_dark")
        part(o,"cross_foot_%s"%sign,(15,4,3),(x,-d/2+4,2),"metal_dark")
    part(o,"top_crossbar",(w-7,4,5),(0,0,h-9),m)
    part(o,"lower_crossbar",(w-7,4,5),(0,0,27),m)
    # Genuine open rectangles between individual strips; not a textured solid board.
    for row in range(14):
        z=41+row*(h-62)/13
        part(o,"open_grid_rail_%02d"%row,(w-15,2.2,2.0),(0,-1,z),m,.7)
    for col in range(17):
        x=-w/2+9+col*(w-18)/16
        part(o,"grid_upright_%02d"%col,(1.3,1.7,h-58),(x,-.9,39+(h-58)/2),m,.5)
    for i in range(5):
        x=-w/2+15+i*(w-30)/4
        bar(o,"tool_hook_%02d"%i,(x,-2,h-53),(x,-14,h-53),"stainless",3)
        bar(o,"tool_hook_tip_%02d"%i,(x,-14,h-53),(x,-14,h-48),"stainless",3)
    support(o,w-10,d-8,27,load=18)
    return o

def shoe_rack(p):
    o=root("shoe_rack_shelf");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    for i,x in enumerate((-w/2+4.5,w/2-4.5)):
        for j,y in enumerate((-d/2+4.5,d/2-4.5)):
            part(o,"post_%d_%d"%(i,j),(4.5,4.5,h),(x,y,h/2),m)
    for k in range(4):
        z=18+k*(h-34)/3
        for slat in range(6):
            y=-d/2+4+slat*(d-8)/5
            part(o,"shoe_rail_%d_%d"%(k,slat),(w-9,2.7,1.8),(0,y,z),m,.8)
        for x,side in ((-w/2+4.5,"left"),(w/2-4.5,"right")):
            part(o,"shelf_lip_%d_%s"%(k,side),(2.3,d-4,2.7),(x,0,z+1.2),m,.8)
    support(o,w-12,d-10,18,load=18)
    return o

def tire_rack(p):
    o=root("tire_rack_four_wheel");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    for sx in (-1,1):
        for sy in (-1,1):
            part(o,"floor_post_%s_%s"%(sx,sy),(5,5,h),(sx*(w/2-5),sy*(d/2-4),h/2),m)
    for z,k in ((22,"low"),(h-21,"high")):
        for y in (-d/2+7,d/2-7):
            part(o,"load_rail_%s_%s"%(k,y),(w-7,4,4),(0,y,z),"metal_dark")
    # Four separately modeled vertical tires rest on load rails, not painted circles.
    r=min(d*.36,(h-55)/4)
    for i in range(4):
        x=-w*.33+i*(w*.66/3)
        bpy.ops.mesh.primitive_torus_add(major_segments=42,minor_segments=12,
             location=(x/100,0,(30+r)/100),major_radius=(r-3)/100,minor_radius=3/100)
        t=attach(bpy.context.object,o,"tire_%d"%i);t.rotation_euler[1]=math.pi/2
        t.data.materials.append(__import__("interior_engine.materials.pbr",fromlist=["create"]).create("ceramic_charcoal"))
        wheel(o,"hub_%d"%i,x,0,30+r,r*.43)
    part(o,"cross_brace",(w-12,2,3),(0,0,h-13),m)
    support(o,w-9,d-12,22,load=80)
    return o

def tool_chest(p):
    o=root("tool_chest_roller");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    base=14; shell=h-base
    for x in (-w/2+2,w/2-2):
        part(o,"side_%s"%x,(3,d-3,shell),(x,0,base+shell/2),m)
    part(o,"top",(w,d-2,3),(0,0,h-2),m)
    part(o,"back",(w-6,2,shell),(0,d/2-2,base+shell/2),m)
    part(o,"floor",(w-5,d-5,3),(0,0,base+1.5),m)
    for i in range(5):
        dz=(shell-7)/5
        z=base+3+i*dz+dz/2
        part(o,"drawer_front_%d"%i,(w-9,2.1,dz-.55),(0,-d/2+2,z),"lacquer_sage")
        bar(o,"pull_%d"%i,(-11,-d/2-1,z),(11,-d/2-1,z),"stainless",4.0)
    for i,x in enumerate((-w/2+9,w/2-9)):
        for j,y in enumerate((-d/2+10,d/2-10)):
            wheel(o,"caster_%d_%d"%(i,j),x,y,8,6)
    bar(o,"side_handle",(w/2+2,-14,h-10),(w/2+2,14,h-10),"stainless",6)
    support(o,w-5,d-5,h,load=50)
    return o

def utility_cart(p):
    o=root("utility_cart_three_tier");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    for i,x in enumerate((-w/2+5,w/2-5)):
        for j,y in enumerate((-d/2+5,d/2-5)):
            part(o,"post_%d_%d"%(i,j),(2.7,2.7,h-10),(x,y,(h-10)/2+10),m)
            wheel(o,"caster_%d_%d"%(i,j),x,y,5,4.8)
    for k,z in enumerate((h*.24,h*.52,h*.80)):
        part(o,"tier_base_%d"%k,(w-7,d-7,1.9),(0,0,z),m)
        for sy in (-1,1):
            part(o,"tray_side_%d_%s"%(k,sy),(w-7,2,4),(0,sy*(d/2-4),z+2),m)
        for sx in (-1,1):
            part(o,"tray_end_%d_%s"%(k,sx),(2,d-7,4),(sx*(w/2-4),0,z+2),m)
    for x in (-w/2+4,w/2-4):
        bar(o,"push_handle_%s"%x,(x,d/2-4,h-9),(x,d/2+5,h-9),"stainless",4)
    bar(o,"cross_handle",(-w/2+4,d/2+5,h-9),(w/2-4,d/2+5,h-9),"stainless",5)
    support(o,w-10,d-9,h*.80,load=20)
    return o

def vehicle_shelter(p):
    o=root("vehicle_shelter_carport");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    for ix,x in enumerate((-w/2+10,w/2-10)):
        for jy,y in enumerate((-d/2+12,d/2-12)):
            part(o,"column_%d_%d"%(ix,jy),(10,10,h-17),(x,y,(h-17)/2),m,2.5)
            part(o,"foot_plate_%d_%d"%(ix,jy),(18,18,2),(x,y,1),"stainless")
    # Real pitched roof with 12 independent panels along the depth.
    rise=23
    for sy in (-1,1):
        x=sy*w/4
        for k in range(12):
            y=-d/2+(k+.5)*d/12
            slab=part(o,"pitched_roof_%s_%02d"%(sy,k),(w/2+8,d/12+.25,3),
                      (x,y,h-rise*.50),"metal_light",1)
            slab.rotation_euler[1]=-sy*math.atan2(rise,w/2)
    for y in (-d/2+11,d/2-11):
        for sy in (-1,1):
            bar(o,"diagonal_%s_%s"%(sy,y),(sy*(w/2-10),y,h-45),
                (sy*(w/2-40),y,h-5),m,14)
    part(o,"roof_ridge",(5,d,5),(0,0,h-2),"metal_dark")
    set_dynamic(o,component_rules={"roof_pitch":"real_reinforced_two-plane_canopy",
                                   "load_warning":"Illustrative only; no wind/snow/building-code certification"})
    return o

def wall_key_panel(p):
    o=root("wall_key_panel_hooks");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    part(o,"mounting_back",(w,3.2,h),(0,d/2-1.6,h/2),m,3)
    for i in range(6):
        x=-w*.40+i*(w*.80/5)
        z=h*.49
        cylinder(o,"hook_rosette_%d"%i,2.0,1.2,(x,d/2-5,z),"brass",24)
        bar(o,"hook_shaft_%d"%i,(x,d/2-5,z),(x,-d/2+1,z),"brass",4)
        bar(o,"hook_bend_%d"%i,(x,-d/2+1,z),(x,-d/2+1,z+2.7),"brass",4)
    part(o,"top_mini_shelf",(w,10,1.8),(0,-d/2,h-2),m)
    set_dynamic(o,component_rules={"fixed_parts":["mounting_back"],"repeat_modules":["hook_%d"%i for i in range(6)],
                                   "anchor_rules":{"wall_back_y_cm":d/2}})
    return o

def wall_washer(p):
    o=root("wall_washer_linear");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    part(o,"extruded_luminaire",(w,d,h*.58),(0,0,h*.44),m,1.8)
    part(o,"recessed_opal_diffuser",(w-5,d*.55,1.6),(0,-d*.10,h*.11),"glass_opal",.7)
    part(o,"recessed_shield",(w-8,3,1.4),(0,-d*.36,h*.34),"metal_dark")
    for x in (-w*.37,w*.37):
        part(o,"wall_mount_%s"%x,(6,3,h*.48),(x,d/2-1.5,h*.62),"stainless")
        part(o,"mount_screw_%s"%x,(1.5,1.5,1.5),(x,d/2+.4,h*.65),"metal_dark",.3)
    set_dynamic(o,component_rules={"light_distribution":"asymmetric_wash_reference_only",
                                   "material_slots":{"housing":"metal","diffuser":"opal_glass"}})
    return o

def workbench(p):
    o=root("workbench_metal");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    top=h-4
    part(o,"solid_worktop",(w,d,4),(0,0,h-2),"oak",3)
    for x in (-w/2+6,w/2-6):
        for y in (-d/2+5,d/2-5):
            part(o,"square_leg_%s_%s"%(x,y),(5,5,top),(x,y,top/2),m)
    part(o,"lower_utility_shelf",(w-13,d-11,3),(0,0,23),m)
    for y in (-d/2+5,d/2-5):
        part(o,"apron_%s"%y,(w-13,3,12),(0,y,h-10),m)
    part(o,"tool_backboard",(w-8,2,h*.38),(0,d/2-1.5,h*.76),"metal_dark")
    for i in range(7):
        x=-w*.39+i*(w*.78/6)
        bar(o,"tool_hook_%d"%i,(x,d/2-2,h*.81),(x,d/2-14,h*.81),"stainless",4)
    part(o,"vise_main",(20,15,9),(-w*.34,-d*.39,h+3),"stainless")
    bar(o,"vise_handle",(-w*.34,-d*.46,h+3),(-w*.34+21,-d*.46,h+3),"metal_dark",6)
    support(o,w-6,d-6,h,load=120)
    return o

def workbench_desk(p):
    o=root("workbench_desk_fixed");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    part(o,"desk_top",(w,d,3.2),(0,0,h-1.6),m,3)
    for x in (-w/2+5,w/2-5):
        for y in (-d/2+5,d/2-5):
            part(o,"standing_leg_%s_%s"%(x,y),(4.3,4.3,h-3.2),(x,y,(h-3.2)/2),"metal_dark")
    part(o,"cable_tray",(w*.62,12,5),(0,d/2-8,h-11),"metal_dark")
    part(o,"rear_apron",(w-13,2.4,11),(0,d/2-5,h-10),m)
    for i in range(2):
        x=(i-.5)*w*.57
        part(o,"shelf_support_%d"%i,(3,14,15),(x,d/2-12,h-19),"stainless")
    part(o,"monitor_riser",(w*.46,23,2.8),(0,d/2-13,h+10),m)
    for x in (-w*.20,w*.20):
        part(o,"riser_leg_%s"%x,(2.5,15,9),(x,d/2-13,h+4.5),"metal_dark")
    support(o,w-9,d-9,h,kind="desk",load=50)
    return o

FUNCTIONS={s:globals()[s] for s in SPECS}
