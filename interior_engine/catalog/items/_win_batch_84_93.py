"""Parametric functional topology of S1 slots 84–93: outdoor furniture + infrastructure.
Distinct family/form mechanisms; dimensional/material choices never counted as a new Form.
Dimensions in centimeters (mesh functions map to meters). Not safety or load certification.
"""
import math,bpy
from interior_engine.catalog.modeling import root,cube,cylinder,line,soft,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._casework import set_dynamic

SPECS={
 "balcony_shelf":("free",80,37,155,"outdoor_garden","floor","oak"),
 "balcony_table":("folding_rail",95,50,74,"outdoor_garden","wall","oak"),
 "garden_bench":("backless",150,51,46,"outdoor_garden","floor","oak"),
 "garden_chair":("dining",60,64,91,"outdoor_garden","floor","oak"),
 "garden_fire_bowl":("rect",87,62,43,"outdoor_garden","floor","metal_dark"),
 "garden_planter":("rect",104,46,68,"outdoor_garden","floor","oak"),
 "garden_sofa":("straight",185,84,80,"outdoor_garden","floor","oak"),
 "garden_storage_box":("small",104,54,61,"outdoor_garden","floor","lacquer_sage"),
 "garden_table":("dining",154,91,77,"outdoor_garden","floor","oak"),
 "hose_cabinet":("ground",78,48,111,"outdoor_garden","floor","metal_dark"),
}
FIN=("oak","walnut","metal_dark","metal_light","lacquer_sage","lacquer_cream","terracotta")
def plank(o,n,s,p,m="oak",rad=1.6):return cube(o,n,s,p,m,bevel_mm=rad)
def tube(o,n,a,b,m="metal_dark",r=7):return line(o,n,[a,b],r,m)
def circ(o,n,r,t,p,m="metal_dark",axis="z"):
    v=cylinder(o,n,r,t,p,m,vertices=48,bevel_mm=1.0)
    if axis=="y":v.rotation_euler[0]=math.pi/2
    return v
def torus(o,n,r,th,p,m="stainless",axis="z"):
    bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=10,major_radius=r/100,minor_radius=th/100,
        location=(p[0]/100,p[1]/100,p[2]/100))
    ob=attach(bpy.context.object,o,n)
    ob.data.materials.append(create(m))
    if axis=="y":ob.rotation_euler[0]=math.pi/2
    return ob
def meta(o,w,d,h,kind=None,load=20,parts=None):
    surface=[{"name":"main","kind":kind,"surface_height_cm":h,"size_cm":[w,d],
              "center_cm":[0,0,h],"max_load_kg":load}] if kind else []
    set_dynamic(o,support_surfaces=surface,component_rules=parts or {})
    return o

def balcony_shelf(p):
    o=root("balcony_shelf_free");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    for x in (-w/2+4,w/2-4):
        for y in (-d/2+4,d/2-4):
            plank(o,"tall_post_%s_%s"%(x,y),(4,4,h),(x,y,h/2),"metal_dark")
    for k in range(5):
        z=18+k*(h-34)/4
        for j in range(5):
            y=-d*.39+j*d*.195
            plank(o,"shelf_%d_slat_%d"%(k,j),(w-9,4.8,2.3),(0,y,z),m,1)
        for sign,x in ((-1,-w/2+4),(1,w/2-4)):
            plank(o,"shelf_%d_bracket_%d"%(k,sign),(4,d-5,3),(x,0,z-1),"metal_dark")
    for side in (-1,1):
        tube(o,"rear_stabilizer_%d"%side,(-w*.40,side*d*.4,25),(w*.40,side*d*.4,h-22),"metal_dark",6)
    return meta(o,w,d,h,"shelf",35,{"levels":5,"structure":"open outdoor ventilated shelf with diagonal cross bracing"})
def balcony_table(p):
    o=root("balcony_table_folding_rail");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    # A horizontal tabletop with two discrete hinge plates and two diagonal folding arms.
    for j in range(8):
        x=-w/2+6+j*(w-12)/7
        plank(o,"folding_top_plank_%02d"%j,(w/9,d-6,2.7),(x,0,h-1.35),m)
    plank(o,"rear_hinge_bar",(w-7,4,4),(0,d/2-5,h-4),"metal_dark")
    for i,x in enumerate((-w*.34,w*.34)):
        plank(o,"railing_u_hook_%d"%i,(5,7,10),(x,d/2+2,h-8),"metal_dark")
        plank(o,"railing_down_tab_%d"%i,(5,4,17),(x,d/2+5,h-19),"metal_dark")
        tube(o,"folding_strut_%d"%i,(x,-d/2+7,h-5),(x,d/2+2,h-36),"stainless",10)
        circ(o,"hinge_pin_%d"%i,1.2,4,(x,d/2-3,h-5),"brass","y")
    return meta(o,w,d,h,"top",15,{"installation":"balcony handrail clamp","folding":"two actual hinged diagonal folding supports","orientation":"tabletop shown deployed"})
def garden_bench(p):
    o=root("garden_bench_backless");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    for i in range(6):
        y=-d/2+5+i*(d-10)/5
        plank(o,"seat_slat_%d"%i,(w-3,5.5,3.2),(0,y,h-1.6),m,2.5)
    for x in (-w/2+11,w/2-11):
        for y in (-d/2+9,d/2-9):
            plank(o,"leg_%s_%s"%(x,y),(6,6,h-4),(x,y,(h-4)/2),"metal_dark",2)
        plank(o,"side_seat_bearer_%s"%x,(6,d-10,6),(x,0,h-7),"metal_dark")
    for y in (-d/2+8,d/2-8):
        plank(o,"lengthwise_reinforcement_%s"%y,(w-18,3.5,5),(0,y,h-10),"metal_dark")
    return meta(o,w,d,h,"seat",240,{"backrest":False,"seat":"6 distinct ventilated slats","overhang_supported":True})
def garden_chair(p):
    o=root("garden_chair_dining");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    seat=min(46,h*.56)
    for sx,x in ((-1,-w/2+5),(1,w/2-5)):
        for sy,y in ((-1,-d/2+6),(1,d/2-6)):
            hh=(h-3) if sy==1 else seat-3
            plank(o,"leg_%s_%s"%(sx,sy),(5,5,hh),(x,y,hh/2),"metal_dark")
    for k in range(5):
        y=-d*.29+k*d*.15
        plank(o,"seat_slat_%d"%k,(w-10,6,2.6),(0,y,seat-1),m,2)
    for k in range(6):
        z=seat+10+k*(h-seat-18)/5
        plank(o,"back_slat_%d"%k,(w-10,2.8,4.1),(0,d/2-6,z),m,2)
    for x in (-w/2+5,w/2-5):
        plank(o,"seat_apron_%s"%x,(3,d-10,8),(x,0,seat-5),"metal_dark")
    return meta(o,w,d,h,"seat",140,{"backrest":"6 curved-looking separated back bars","independent":"4 standing legs and seat rails"})
def garden_fire_bowl(p):
    o=root("garden_fire_bowl_rect");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    zh=h*.68
    for x in (-w/2+4,w/2-4):
        for y in (-d/2+4,d/2-4):
            plank(o,"leg_%s_%s"%(x,y),(5,5,zh-8),(x,y,(zh-8)/2),"metal_dark")
    plank(o,"fire_pan_bottom",(w-10,d-10,3),(0,0,zh-13),m)
    for x in (-w/2+5,w/2-5):
        plank(o,"fire_pan_side_%s"%x,(3.5,d-9,12),(x,0,zh-5),m)
    for y in (-d/2+5,d/2-5):
        plank(o,"fire_pan_end_%s"%y,(w-9,3.5,12),(0,y,zh-5),m)
    for i in range(7):
        x=-w*.36+i*w*.12
        plank(o,"raised_grate_bar_%d"%i,(2.1,d-18,1.9),(x,0,zh-7),"stainless")
    for i in range(8):
        x=-w*.34+i*w*.097
        circ(o,"charcoal_lump_%d"%i,2.7,3.2,(x,(-1)**i*d*.13,zh-9),"ceramic_charcoal")
    for side,x in (("left",-w/2-1),("right",w/2+1)):
        line(o,"carry_loop_%s"%side,[(x,-d*.2,zh-7),(x-(-1 if x>0 else 1)*3,0,zh-2),(x,d*.2,zh-7)],6,"stainless")
    return meta(o,w,d,h,None,parts={"fire":"unlit cold reference geometry","bowl":"open real pan with grate","clearance_warning":"No fire safety certification"})
def garden_planter(p):
    o=root("garden_planter_rect");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    bed_z=h*.80
    for side,x in (("left",-w/2+3),("right",w/2-3)):
        plank(o,"trough_wall_"+side,(5,d,20),(x,0,bed_z-10),m)
    for side,y in (("front",-d/2+3),("back",d/2-3)):
        plank(o,"trough_end_"+side,(w-8,5,20),(0,y,bed_z-10),m)
    plank(o,"perforated_bottom",(w-8,d-8,3),(0,0,bed_z-22),"metal_dark",1)
    plank(o,"soil_fill",(w-13,d-13,5),(0,0,bed_z-9),"soil",.5)
    for x in (-w/2+7,w/2-7):
        for y in (-d/2+7,d/2-7):
            plank(o,"raised_leg_%s_%s"%(x,y),(6,6,h*.75),(x,y,h*.375),m)
    for i in range(6):
        x=-w*.37+i*w*.148
        plank(o,"soil_irrigation_divider_%d"%i,(1.2,d-12,1.3),(x,0,bed_z-5),"terracotta",.3)
    for i in range(4):
        x=-w*.3+i*w*.2
        circ(o,"drain_spout_%d"%i,1.5,2.7,(x,d/2-3,bed_z-24),"metal_dark")
    return meta(o,w,d,h,None,parts={"container":"raised rectangular planting bed","drainage":"perforated underfloor with drain outlets","soil":"separate material"})
def garden_sofa(p):
    o=root("garden_sofa_straight");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    seat=min(46,h*.56)
    plank(o,"base_platform",(w,d-5,5),(0,0,seat-7),m,3)
    for x in (-w/2+8,w/2-8):
        for y in (-d/2+8,d/2-8):
            plank(o,"standing_leg_%s_%s"%(x,y),(7,7,seat-8),(x,y,(seat-8)/2),"metal_dark")
    for x in (-w/2+6,w/2-6):
        plank(o,"armrest_%s"%x,(11,d-8,6),(x,0,seat+15),m,3)
        plank(o,"armrest_support_%s"%x,(5,6,27),(x,d*.21,seat+1),m)
    for i in range(3):
        x=(i-1)*w*.31
        soft(o,"seat_cushion_%d"%i,(w*.30,d*.60,11),(x,-d*.13,seat+2),"linen_oat",2.6)
        ob=soft(o,"back_cushion_%d"%i,(w*.28,12,h-seat-9),(x,d*.32,seat+(h-seat)/2),"sofa_fabric",3)
        ob.rotation_euler[0]=math.radians(-8)
    plank(o,"continuous_back_rail",(w-12,5,h-seat),(0,d/2-7,(h+seat)/2),m,2)
    return meta(o,w,d,h,"seat",300,{"seating":3,"cushions":"3 removable seat + 3 pitched back","material_slots":{"frame":"wood","cushion":"outdoor fabric"}})
def garden_storage_box(p):
    o=root("garden_storage_box_small");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    for x in (-w/2+2,w/2-2):
        plank(o,"side_panel_%s"%x,(4,d-3,h-9),(x,0,(h-9)/2+4),m,2)
    for y in (-d/2+2,d/2-2):
        plank(o,"end_panel_%s"%y,(w-6,4,h-9),(0,y,(h-9)/2+4),m,2)
    plank(o,"floor_panel",(w-6,d-6,3),(0,0,4),m)
    plank(o,"waterproof_lid",(w+2,d+2,4.0),(0,0,h-2),m,4)
    plank(o,"lid_seal",(w-5,d-5,.7),(0,0,h-5),"ceramic_charcoal",.5)
    for x in (-w*.30,w*.30):
        circ(o,"hinge_pin_%s"%x,1.3,7,(x,d/2,h-7),"stainless","y")
    for x in (-w*.25,w*.25):
        plank(o,"front_grab_handle_%s"%x,(18,1.8,2),(x,-d/2-2,h-12),"metal_dark")
    for i in range(4):
        plank(o,"air_channel_%d"%i,(w*.35,1.5,1.0),(0,d/2+1,10+i*4),"metal_light",.4)
    return meta(o,w,d,h,"top",45,{"lid":"hinged, overlapping waterproof top","interior":"hollow storage with separate bottom","gasket":True})
def garden_table(p):
    o=root("garden_table_dining");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    for j in range(8):
        x=-w/2+8+j*(w-16)/7
        plank(o,"top_slat_%d"%j,(w/9,d-3,3.0),(x,0,h-1.5),m,2)
    for x in (-w/2+9,w/2-9):
        for y in (-d/2+9,d/2-9):
            plank(o,"corner_leg_%s_%s"%(x,y),(7,7,h-3),(x,y,(h-3)/2),"metal_dark",2.0)
    for y in (-d/2+9,d/2-9):
        plank(o,"lengthwise_apron_%s"%y,(w-18,4,9),(0,y,h-8),"metal_dark")
    for x in (-w/2+9,w/2-9):
        plank(o,"short_apron_%s"%x,(4,d-18,9),(x,0,h-8),"metal_dark")
    circ(o,"umbrella_insert",4.2,3,(0,0,h+1),"stainless")
    for x in (-w*.25,w*.25):
        tube(o,"leg_stretcher_%s"%x,(x,-d*.3,20),(x,d*.3,20),"metal_dark",12)
    return meta(o,w,d,h,"top",80,{"legs":4,"top":"8 individually gapped weatherproof slats","umbrella":"grommet reference only"})
def hose_cabinet(p):
    o=root("hose_cabinet_ground");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    for x in (-w/2+2,w/2-2):
        plank(o,"side_wall_%s"%x,(4,d,h-7),(x,0,h/2+3.5),m)
    plank(o,"back_wall",(w-7,2.2,h-8),(0,d/2-1,h/2+4),m)
    plank(o,"roof",(w,d,4),(0,0,h-2),m)
    plank(o,"base",(w-7,d-5,3),(0,0,2),m)
    # Real reel wound with toroidal hose loops oriented along the horizontal shaft.
    circ(o,"reel_hub",w*.20,d*.23,(0,0,h*.53),"stainless","y")
    for i in range(7):
        y=-d*.23+i*d*.075
        torus(o,"hose_coil_%02d"%i,w*.23-((i%2)*.6),.8,(0,y,h*.53),"metal_dark","y")
    for x in (-w*.24,w*.24):
        circ(o,"reel_side_disk_%s"%x,w*.29,2,(x,0,h*.53),"metal_light","y")
    line(o,"hose_outlet",[(0,-d*.22,h*.53),(w*.22,-d*.45,h*.43),(w*.35,-d*.48,h*.25)],9,"metal_dark")
    plank(o,"door_frame_top",(w-8,3,4),(0,-d/2-2,h-12),m)
    for x in (-w/2+8,w/2-8):
        plank(o,"front_frame_upright_%s"%x,(4,3,h-20),(x,-d/2-2,h*.46),m)
    plank(o,"service_handle",(15,3,4),(w*.28,-d/2-4,h*.42),"stainless")
    return meta(o,w,d,h,None,parts={"mechanism":"vertical side-wall reel with individual hose loops","cabinet":"vented service aperture","hose":"external end"})
FUNCTIONS={x:globals()[x] for x in SPECS}
