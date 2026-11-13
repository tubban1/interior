"""S3 actual parametric geometry: Windows S1 slots 64-73.
Distinct mechanisms, no size/color variants counted as additional Forms.
All measurements cm; Blender base mesh functions convert to metres.
Illustrative furniture/appliances, no electrical/building safety certification.
"""
import math
import bpy
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.registry import number,choice

SPECS={
 "air_purifier":("box",34,27,64,"appliances","floor", "lacquer_cream"),
 "brush_storage":("cart",44,35,88,"laundry_utility","floor","metal_dark"),
 "coffee_machine":("drip",26,34,37,"appliances","surface","lacquer_cream"),
 "cooktop":("electric",61,53,5,"appliances","surface","ceramic_charcoal"),
 "dehumidifier":("ducted",44,33,72,"appliances","floor","lacquer_cream"),
 "detergent_shelf":("under_sink",75,43,59,"laundry_utility","floor","metal_dark"),
 "dryer":("front_load",60,63,85,"appliances","floor","lacquer_cream"),
 "fan":("ceiling",118,118,35,"appliances","ceiling","oak"),
 "freezer":("chest",108,64,87,"appliances","floor","lacquer_cream"),
 "humidifier":("evaporative",35,28,62,"appliances","floor","lacquer_cream"),
}
FINS=("lacquer_cream","lacquer_sage","metal_dark","stainless","oak","walnut","ceramic_charcoal")
def xcube(o,n,sz,pos,mat="metal_dark",edge=1.8):
    return cube(o,n,sz,pos,mat,bevel_mm=edge)
def tube(o,n,a,b,mat="metal_dark",radius=5):
    return line(o,n,[a,b],radius,mat)
def disc_y(o,n,r,depth,pos,mat="stainless"):
    t=cylinder(o,n,r,depth,pos,mat,vertices=56,bevel_mm=1.2)
    t.rotation_euler[0]=math.pi/2
    return t
def torus(o,n,r,thick,pos,mat="metal_dark",axis="z"):
    bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=12,
            location=(pos[0]/100,pos[1]/100,pos[2]/100),
            major_radius=r/100,minor_radius=thick/100)
    t=attach(bpy.context.object,o,n)
    if axis=="y":t.rotation_euler[0]=math.pi/2
    t.data.materials.append(create(mat))
    return t
def wheel(o,n,x,y,z,r=4.5):
    return disc_y(o,n,r,3,(x,y,z),"metal_dark")
def metadata(o,w,d,h,kind="top",load=20,components=None):
    surf=[{"name":"top","kind":kind,"surface_height_cm":round(h,2),
           "size_cm":[round(w,2),round(d,2)],"center_cm":[0,0,round(h,2)],
           "max_load_kg":load}] if kind else []
    set_dynamic(o,support_surfaces=surf,component_rules=components or {})
    return o
def air_purifier(p):
    o=root("air_purifier_box");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    # Thin physical enclosure, separate removable front and actual filtering layers.
    xcube(o,"rear_shell",(w,2,h-4),(0,d/2-1,h/2+2),m)
    for s,x in (("left",-w/2+2),("right",w/2-2)):
        xcube(o,s+"_housing",(4,d-2,h-4),(x,0,h/2+2),m)
    xcube(o,"top_cover",(w,d,3),(0,0,h-1.5),m)
    xcube(o,"bottom_tray",(w,d,4),(0,0,2),m)
    xcube(o,"filter_frame",(w-10,3,h*.66),(0,-d/2+4,h*.43),"stainless")
    for i in range(10):
        z=12+i*(h*.58/9)
        xcube(o,"filter_pleat_%02d"%i,(w-13,1.2,2),(0,-d/2+2.4,z),"linen_oat",.3)
    for i in range(9):
        z=13+i*(h*.55/8)
        xcube(o,"intake_slat_%02d"%i,(w-5,2,1.4),(0,-d/2-.5,z),"metal_light",.6)
    for i in range(8):
        y=-d/2+5+i*(d-10)/7
        xcube(o,"exhaust_louver_%02d"%i,(w-9,1.6,1.8),(0,y,h-.7),"metal_light",.5)
    xcube(o,"control_display",(w*.36,4,.6),(0,-d*.15,h+.1),"ceramic_charcoal",.5)
    for x in (-w*.28,w*.28):
        xcube(o,"feet_%s"%x,(4,4,2),(x,0,1),"metal_dark",.8)
    return metadata(o,w,d,h,None,components={"removable":["filter_frame"],"intake":"front","exhaust":"top","material_slots":{"filter":"linen_oat","case":m}})
def brush_storage(p):
    o=root("brush_storage_cart");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    for x in (-w/2+4,w/2-4):
        for y in (-d/2+4,d/2-4):
            xcube(o,"frame_%s_%s"%(x,y),(3.5,3.5,h-9),(x,y,(h-9)/2+9),m)
            wheel(o,"caster_%s_%s"%(x,y),x,y,5,4)
    for i,z in enumerate((21,h*.55)):
        xcube(o,"tray_%d"%i,(w-6,d-6,2),(0,0,z),m)
        for sy in (-1,1):
            xcube(o,"tray_rim_%d_%s"%(i,sy),(w-6,2.3,5),(0,sy*(d/2-4),z+2),m)
    xcube(o,"top_tool_rack",(w-6,d-6,3.2),(0,0,h-5),"oak")
    for i in range(5):
        x=-w*.38+i*w*.19
        torus(o,"shaft_socket_%d"%i,2.1,.35,(x,0,h-3.1),"stainless")
        tube(o,"brush_handle_%d"%i,(x,0,h-2),(x,0,h+16+i*1.3),"oak",6)
        cylinder(o,"bristles_%d"%i,2.5,4,(x,0,h+18+i*1.3),"linen_oat",24)
    tube(o,"push_handle",(w/2-5,d/2+6,h-3),(-w/2+5,d/2+6,h-3),"stainless",7)
    return metadata(o,w,d,h,"shelf",12,{"repeat_modules":["shaft_socket_0","shaft_socket_1","shaft_socket_2","shaft_socket_3","shaft_socket_4"],"material_slots":{"rack":"wood","cart":"metal"}})
def coffee_machine(p):
    o=root("coffee_machine_drip");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    xcube(o,"bottom_plinth",(w,d,3),(0,0,1.5),m)
    xcube(o,"rear_power_column",(w*.42,d*.34,h-3),(0,d*.28,(h+3)/2),m)
    xcube(o,"top_brewing_head",(w*.86,d*.58,5),(0,-d*.1,h-3),m)
    xcube(o,"water_reservoir",(w*.36,d*.33,h*.49),(w*.22,d*.30,h*.52),"glass_opal")
    cylinder(o,"hotplate",w*.31,1.6,(0,-d*.23,4),"metal_dark",48)
    # Carafe as transparent vessel with separate lid, spout, handle and coffee-level ring.
    cylinder(o,"carafe_glass",w*.27,h*.36,(0,-d*.21,h*.20),"glass",48)
    cylinder(o,"coffee_liquid",w*.245,h*.16,(0,-d*.21,h*.12),"ceramic_charcoal",48)
    cylinder(o,"carafe_lid",w*.29,1.8,(0,-d*.21,h*.39),"metal_dark",48)
    for j in range(4):
        z=h*.47+j*1.6
        torus(o,"filter_basket_rim_%d"%j,w*.245-j*.24,.35,(0,-d*.19,z),"stainless")
    tube(o,"carafe_handle",(w*.29,-d*.19,h*.35),(w*.40,-d*.19,h*.24),"metal_dark",7)
    xcube(o,"brewing_display",(w*.29,2,4),(-w*.2,-d*.27,h*.66),"ceramic_charcoal")
    cylinder(o,"start_button",1.3,1,(w*.16,-d*.25,h*.63),"brass",24)
    return metadata(o,w,d,h,None,components={"carafe_removable":True,"water_reservoir_refill":True,"material_slots":{"carafe":"glass","body":m}})
def cooktop(p):
    o=root("cooktop_electric");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    xcube(o,"built_in_housing",(w,d,max(4,h)),(0,0,h/2),m,3)
    xcube(o,"glass_ceramic_surface",(w-2,d-2,.7),(0,0,h+.35),"ceramic_charcoal",.7)
    for i,(x,y,rad) in enumerate(((-w*.24,d*.23,9.2),(w*.24,d*.23,8.0),(-w*.24,-d*.17,7),(w*.24,-d*.17,10.5))):
        rad=min(rad,w*.19,d*.19)
        torus(o,"induction_zone_inner_%d"%i,rad*.74,.25,(x,y,h+.77),"metal_light")
        torus(o,"induction_zone_outer_%d"%i,rad,.25,(x,y,h+.77),"metal_light")
        for t in range(4):
            ang=t*math.pi/2
            xcube(o,"zone_marker_%d_%d"%(i,t),(1.4,.35,.22),(x+rad*math.cos(ang),y+rad*math.sin(ang),h+.90),"stainless",.1)
    for i,x in enumerate((-w*.28,-w*.1,w*.1,w*.28)):
        xcube(o,"touch_key_%d"%i,(2.7,1.1,.3),(x,-d*.4,h+.82),"metal_light",.1)
    return metadata(o,w,d,h,None,components={"installation":"countertop_cutout_required","cooking_zones":4,"heat_not_simulated":True})
def dehumidifier(p):
    o=root("dehumidifier_ducted");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    xcube(o,"outer_frame",(w,d,h-6),(0,0,h/2+3),m,10)
    xcube(o,"water_drawer_front",(w*.78,1.8,h*.28),(0,-d/2-1,h*.20),"glass_opal",3)
    xcube(o,"drain_pull",(w*.25,3,2),(0,-d/2-3,h*.26),"stainless")
    for i in range(9):
        z=h*.38+i*h*.045
        xcube(o,"intake_louver_%02d"%i,(w*.72,1.7,1.4),(0,-d/2-1,z),"metal_light",.4)
    # Round side extraction port distinguishes ducted model from plain box variant.
    for i,r in enumerate((d*.26,d*.18,d*.09)):
        disc_y(o,"duct_port_%d"%i,r,1.4,(w/2+.7,d*.15,h*.77),"metal_dark" if i==0 else "metal_light")
    for i in range(6):
        y=-d*.35+i*d*.14
        xcube(o,"top_exhaust_%d"%i,(w*.52,2,1),(0,y,h-1),"metal_dark",.3)
    for x in (-w*.28,w*.28):
        for y in (-d*.3,d*.3):
            wheel(o,"caster_%s_%s"%(x,y),x,y,5,4)
    return metadata(o,w,d,h,None,components={"drain_drawer":"removable","duct_port":"side","material_slots":{"tank":"glass_opal","shell":m}})
def detergent_shelf(p):
    o=root("detergent_shelf_under_sink");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    for x in (-w/2+3,w/2-3):
        for y in (-d/2+4,d/2-4):
            xcube(o,"post_%s_%s"%(x,y),(3,3,h),(x,y,h/2),m)
    # U-shaped top shelf deliberately leaves a drainpipe gap, not simply two full boxes.
    for k,z in enumerate((17,h-7)):
        xcube(o,"shelf_left_%d"%k,(w*.35,d-8,2.4),(-w*.325,0,z),"oak")
        xcube(o,"shelf_right_%d"%k,(w*.35,d-8,2.4),(w*.325,0,z),"oak")
        xcube(o,"shelf_front_%d"%k,(w*.30,9,2.4),(0,-d/2+8.5,z),"oak")
        for side,x in (("left",-w/2+3),("right",w/2-3)):
            xcube(o,"side_lip_%d_%s"%(k,side),(2,d-6,5),(x,0,z+3),m)
    for j in range(4):
        x=-w*.36+j*w*.24
        cylinder(o,"detergent_bottle_%d"%j,3.7,17,(x,-d*.12,25),"ceramic_sage",24)
        cylinder(o,"bottle_cap_%d"%j,2.5,2,(x,-d*.12,34),"lacquer_cream",24)
    return metadata(o,w,d,h,"shelf",20,{"drainpipe_clearance":"real U shaped gap at rear center","adjustable_cabinet_fit":True})
def dryer(p):
    o=root("dryer_front_load");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    xcube(o,"machine_chassis",(w,d,h-4),(0,0,h/2+2),m,5)
    xcube(o,"front_body",(w-2,2,h*.76),(0,-d/2-1,h*.44),"lacquer_cream",3)
    rad=min(w*.36,h*.30)
    disc_y(o,"drum_visible",rad*.76,1.3,(0,-d/2-2,h*.44),"stainless")
    torus(o,"door_metal_ring",rad,2.1,(0,-d/2-3,h*.44),"stainless","y")
    disc_y(o,"transparent_door",rad*.71,.65,(0,-d/2-4,h*.44),"glass_opal")
    torus(o,"outer_door_bezel",rad*.86,1.1,(0,-d/2-5,h*.44),"metal_dark","y")
    for i in range(3):
        y=-d/2+7+i*6
        xcube(o,"drum_rib_%d"%i,(w*.38,3,2.0),(0,y,h*.44),"stainless",.5)
    xcube(o,"upper_control_strip",(w-2,2,h*.14),(0,-d/2-1,h*.89),"metal_light")
    cylinder(o,"dial",2.4,1.6,(-w*.3,-d/2-2,h*.91),"metal_dark",32)
    xcube(o,"status_screen",(w*.32,1,2),(w*.1,-d/2-2,h*.91),"ceramic_charcoal")
    for i in range(6):
        xcube(o,"rear_vent_%d"%i,(w*.40,1.5,1.5),(0,d/2+1,h*.2+i*2.2),"metal_dark",.3)
    for x in (-w*.4,w*.4):
        for y in (-d*.4,d*.4):
            xcube(o,"feet_%s_%s"%(x,y),(4,4,3),(x,y,1.5),"metal_dark")
    return metadata(o,w,d,h,None,components={"door_hinged":True,"drum_opening":"front","material_slots":{"window":"glass_opal","drum":"stainless","case":m}})
def fan(p):
    o=root("fan_ceiling");w,h=p["width"],p["height"];m=p["finish"]
    cylinder(o,"ceiling_mount",10,4,(0,0,h-2),"metal_dark",48)
    cylinder(o,"suspension_rod",2.2,h*.39,(0,0,h*.77),"stainless",28)
    cylinder(o,"motor_housing",12,13,(0,0,h*.46),"metal_dark",48)
    n=int(p.get("blade_count",5))
    for i in range(n):
        a=2*math.pi*i/n
        x,y=math.cos(a),math.sin(a)
        blade=xcube(o,"blade_%d"%i,(w*.38,w*.105,1.5),(w*.285,0,h*.35),m,4)
        # rotate and move each blade in horizontal plane; real separate vanes
        blade.location=(w*.285*x/100,w*.285*y/100,h*.35/100)
        blade.rotation_euler[2]=a
        blade.rotation_euler[0]=math.radians(8)
        xcube(o,"blade_attachment_%d"%i,(5,6,3),(x*10,y*10,h*.41),"stainless",1)
    cylinder(o,"opal_light_globe",7,8,(0,0,h*.19),"glass_opal",48)
    cylinder(o,"lower_trim",9,2,(0,0,h*.28),"brass",48)
    return metadata(o,w,w,h,None,components={"blades":n,"mount":"ceiling","kinematic_rotation":"not implemented; static asset only"})
def freezer(p):
    o=root("freezer_chest");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    xcube(o,"insulated_body",(w,d,h-7),(0,0,(h-7)/2+3),m,5)
    xcube(o,"lid_top",(w+1,d+1,6),(0,0,h-3),m,5)
    xcube(o,"lid_gasket",(w-6,d-6,1.5),(0,0,h-7),"ceramic_charcoal",1)
    for x in (-w*.33,w*.33):
        xcube(o,"lid_hinge_%s"%x,(8,4,5),(x,d/2+1,h-11),"stainless",1)
    xcube(o,"front_lid_handle",(w*.36,5,3),(0,-d/2-2,h-5),"metal_light",2)
    for i in range(7):
        xcube(o,"compressor_grille_%d"%i,(w*.34,1.4,2.3),(-w*.25,d/2+1,8+i*2.7),"metal_dark",.4)
    cylinder(o,"control_knob",2,1.5,(w*.34,-d/2-1,h*.48),"brass",32)
    for x in (-w*.35,w*.35):
        for y in (-d*.37,d*.37):
            xcube(o,"level_foot_%s_%s"%(x,y),(4.5,4.5,3),(x,y,1.5),"metal_dark")
    return metadata(o,w,d,h,"top",25,{"hinged_lid":"opens toward rear; not animated","compressor":"grille detail only","thermal_function":"not simulated"})
def humidifier(p):
    o=root("humidifier_evaporative");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    xcube(o,"lower_water_tank",(w-3,d-3,h*.44),(0,0,h*.22),"glass_opal",7)
    xcube(o,"main_housing",(w,d,h*.58),(0,0,h*.71),m,8)
    for i in range(11):
        x=-w*.35+i*w*.07
        xcube(o,"evap_wick_%02d"%i,(1.4,d*.58,h*.28),(x,0,h*.52),"linen_oat",.3)
    xcube(o,"tank_pull",(w*.36,3,3),(0,-d/2-1.5,h*.24),"stainless")
    for i in range(9):
        y=-d*.34+i*d*.085
        xcube(o,"evaporative_air_louver_%d"%i,(w*.74,2,1.4),(0,y,h-1),"metal_dark",.5)
    xcube(o,"top_control",(w*.38,d*.17,.8),(0,-d*.27,h+.2),"ceramic_charcoal",.6)
    for i,x in enumerate((-w*.12,0,w*.12)):
        cylinder(o,"control_button_%d"%i,1.25,.8,(x,-d*.27,h+.7),"brass",20)
    return metadata(o,w,d,h,None,components={"principle":"fan air across wick; not ultrasonic mist","water_tank":"separate","filter":"actual repeated porous wick parts"})
FUNCTIONS={name:globals()[name] for name in SPECS}
