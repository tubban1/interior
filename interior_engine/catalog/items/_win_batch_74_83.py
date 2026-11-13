"""True topology for ten S1 new Form IDs 74–83, Windows Interior model production.
A family/form is unique structure, not mere dimensions or material swaps.
All scene coordinates are centimeters, converted by modeling.py to meters.
"""
import math
import bpy
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.materials.pbr import create
from interior_engine.catalog.registry import number,choice

SPECS={
"kettle":("electric",23,22,27,"appliances","surface","stainless"),
"laundry_cabinet":("base",100,59,86,"laundry_utility","floor","lacquer_cream"),
"microwave":("built_in",59,46,38,"appliances","wall","metal_dark"),
"toaster":("four_slot",29,27,22,"appliances","surface","stainless"),
"utility_shelf":("heavy_duty",120,55,185,"laundry_utility","floor","metal_dark"),
"vacuum":("cylinder",50,72,39,"appliances","floor","metal_dark"),
"washing_machine":("front_load",60,63,86,"appliances","floor","lacquer_cream"),
"washing_utility_sink":("floor",74,55,96,"laundry_utility","floor","stainless"),
"water_dispenser":("floor",40,42,125,"appliances","floor","lacquer_cream"),
"tv":("wall_mount",125,10,75,"media_smart_home","wall","metal_dark")
}
MATS=("oak","walnut","stainless","lacquer_cream","lacquer_sage","metal_dark","metal_light","ceramic_charcoal")
def box(o,name,size,center,mat="metal_dark",bevel=1.6):
    return cube(o,name,size,center,mat,bevel_mm=bevel)
def pipe(o,name,pts,mat="stainless",radius=5):
    return line(o,name,pts,radius,mat)
def disc(o,name,r,dep,loc,mat="stainless",axis="z"):
    v=cylinder(o,name,r,dep,loc,mat,vertices=48,bevel_mm=.9)
    if axis=="y":v.rotation_euler[0]=math.pi/2
    if axis=="x":v.rotation_euler[1]=math.pi/2
    return v
def ring(o,name,r,thick,loc,mat="metal_dark",axis="z"):
    bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=12,
        location=tuple(v/100 for v in loc),major_radius=r/100,minor_radius=thick/100)
    ob=attach(bpy.context.object,o,name)
    ob.data.materials.append(create(mat))
    if axis=="y":ob.rotation_euler[0]=math.pi/2
    if axis=="x":ob.rotation_euler[1]=math.pi/2
    return ob
def metadata(o,w,d,h,kind=None,load=20,parts=None):
    surf=[{"name":"primary","kind":kind,"surface_height_cm":round(h,2),
        "size_cm":[round(w,2),round(d,2)],"center_cm":[0,0,round(h,2)],
        "max_load_kg":load}] if kind else []
    set_dynamic(o,support_surfaces=surf,component_rules=parts or {})
    return o

def kettle(p):
    o=root("kettle_electric");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    disc(o,"electrical_base",w*.46,2,(0,0,1),"metal_dark")
    disc(o,"lower_heating_plate",w*.39,2,(0,0,3),"stainless")
    # Physically tapered boiling body.
    bpy.ops.mesh.primitive_cone_add(vertices=64,radius1=w*.38/100,radius2=w*.28/100,
                                   depth=(h-7)/100,location=(0,0,(h+1)/200))
    ob=attach(bpy.context.object,o,"tapered_water_body");ob.data.materials.append(create(m))
    disc(o,"lid",w*.29,1.7,(0,0,h-3),"metal_dark")
    disc(o,"lid_knob",w*.075,2.2,(0,0,h-1.1),"brass")
    # Spout and proper handle form separate tubular functional subassemblies.
    pipe(o,"curved_spout",[(w*.25,-d*.1,h*.62),(w*.49,-d*.1,h*.75),(w*.56,-d*.1,h*.76)],m,10)
    ring(o,"spout_lip",1.15,.27,(w*.56,-d*.1,h*.76),"stainless","x")
    pipe(o,"handle_arc",[(w*.32,d*.06,h*.76),(w*.55,d*.12,h*.76),(w*.62,d*.13,h*.5),(w*.54,d*.13,h*.26),(w*.32,d*.08,h*.26)],"metal_dark",12)
    box(o,"water_scale",(2,1.2,h*.25),(-w*.25,-d*.26,h*.49),"glass_opal",.5)
    disc(o,"power_indicator",1.2,.8,(0,-d*.31,5),"brass","y")
    return metadata(o,w,d,h,None,parts={"separate_parts":["electrical_base","tapered_water_body","lid","handle_arc","curved_spout"],"not_electrically_operable":True})

def laundry_cabinet(p):
    o=root("laundry_cabinet_base");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    toe=9;panel=2.2
    box(o,"left_wall",(panel,d-1,h-toe),( -w/2+panel/2,0,(h+toe)/2),m)
    box(o,"right_wall",(panel,d-1,h-toe),( w/2-panel/2,0,(h+toe)/2),m)
    box(o,"back_wall",(w-2*panel,1.2,h-toe),(0,d/2-1,(h+toe)/2),m)
    box(o,"top",(w,d,2.7),(0,0,h-1.35),m)
    box(o,"bottom",(w-2*panel,d-2,2.4),(0,0,toe+1.2),m)
    for i,z in enumerate((h*.42,h*.67)):
        box(o,"inside_shelf_%d"%i,(w-5,d-5,2.0),(0,1.2,z),"oak")
    for side in (-1,1):
        x=side*w*.245
        box(o,"door_panel_%s"%side,(w*.475,1.8,h-toe-4),(x,-d/2-1,(h+toe)/2),m)
        pipe(o,"bar_handle_%s"%side,[(x-side*w*.13,-d/2-4,h*.54),(x-side*w*.13,-d/2-4,h*.72)],"brass",5)
        for i in range(3):
            y=-d*.22+i*d*.22
            box(o,"base_vent_%s_%d"%(side,i),(w*.32,2,1),(x,y,toe-2),"metal_dark",.4)
    box(o,"recessed_plinth",(w-12,d-9,toe),(0,2,toe/2),"metal_dark")
    return metadata(o,w,d,h,"top",60,{"opening":"two hinged doors","vented_toe_kick":True,"internal_shelves":2})

def microwave(p):
    o=root("microwave_built_in");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    # Recessed opening surrounded by a real mounting frame.
    for x in (-w/2+3,w/2-3):
        box(o,"frame_side_%s"%x,(6,d-2,h),(x,0,h/2),m)
    for z in (2.5,h-2.5):
        box(o,"frame_rail_%s"%z,(w-6,d-2,5),(0,0,z),m)
    box(o,"cavity_back",(w*.72,2,h*.60),(-w*.03,d/2-2,h*.49),"stainless")
    for side,x in (("left",-w*.30),("right",w*.30)):
        box(o,"cavity_wall_"+side,(1.7,d*.72,h*.59),(x,0,h*.49),"stainless")
    box(o,"cavity_floor",(w*.61,d*.72,1.6),(-w*.03,0,h*.19),"stainless")
    disc(o,"rotating_glass_tray",w*.22,.7,(-w*.03,-d*.06,h*.235),"glass")
    box(o,"door_window",(w*.60,2.6,h*.63),(-w*.08,-d/2-1.5,h*.49),"glass_opal",2.6)
    box(o,"door_bezel_top",(w*.65,2.5,3),(-w*.08,-d/2-3,h*.84),m)
    box(o,"door_bezel_bottom",(w*.65,2.5,3),(-w*.08,-d/2-3,h*.16),m)
    pipe(o,"door_grip",[(w*.18,-d/2-5,h*.26),(w*.18,-d/2-5,h*.72)],"stainless",6)
    box(o,"side_controls",(w*.20,2.8,h*.67),(w*.39,-d/2-2,h*.49),"ceramic_charcoal",1.0)
    for i in range(6):
        box(o,"control_button_%d"%i,(3.0,.8,1.8),(w*.39,-d/2-4,h*.31+i*h*.055),"metal_light",.4)
    for i in range(5):
        box(o,"top_vent_%d"%i,(w*.42,2,1.1),(-w*.14,d/2-2,h*.83+i*.7),"metal_dark",.3)
    return metadata(o,w,d,h,None,parts={"installation":"cabinet cavity built-in","movable":"hinged front door","cavity":"true separate back/walls/floor"})

def toaster(p):
    o=root("toaster_four_slot");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    box(o,"outer_left_wall",(3,d,h-5),(-w/2+1.5,0,(h-5)/2+3),m,3)
    box(o,"outer_right_wall",(3,d,h-5),(w/2-1.5,0,(h-5)/2+3),m,3)
    box(o,"front_shell",(w-6,3,h-5),(0,-d/2+1.5,(h-5)/2+3),m,2)
    box(o,"rear_shell",(w-6,3,h-5),(0,d/2-1.5,(h-5)/2+3),m,2)
    box(o,"base_pan",(w,d,3),(0,0,1.5),m,3)
    # Four physically distinct open cavities, bounded by individual inter-slot dividers.
    slot_y=[-d*.32,-d*.11,d*.11,d*.32]
    for j,y in enumerate(slot_y):
        box(o,"slot_side_left_%d"%j,(w*.68,1.8,h*.32),(0,y-d*.08,h*.78),"metal_dark",1)
        box(o,"slot_side_right_%d"%j,(w*.68,1.8,h*.32),(0,y+d*.08,h*.78),"metal_dark",1)
        for k in range(3):
            x=-w*.22+k*w*.22
            pipe(o,"warming_wire_%d_%d"%(j,k),[(x,y-d*.05,h*.74),(x,y+d*.05,h*.74)],"stainless",2.6)
    for j,y in enumerate(slot_y):
        box(o,"slot_end_rim_%d"%j,(w*.7,d*.011,1),(0,y,h-.5),"stainless",.2)
    box(o,"lever_track",(2.5,2.5,h*.28),(w/2+1,-d*.2,h*.40),"metal_dark")
    box(o,"lever_grip",(8,3,3),(w/2+4,-d*.2,h*.47),"lacquer_sage",1)
    box(o,"crumb_drawer",(w*.82,2.3,1.4),(0,-d/2-1.8,4),"metal_light")
    box(o,"cancel_key",(3.0,1.3,1.8),(w/2+1,d*.25,h*.50),"brass",.7)
    return metadata(o,w,d,h,None,parts={"slots":4,"openings":"4 physical cavities","removable":"crumb tray","electrical":"illustrative only"})

def utility_shelf(p):
    o=root("utility_shelf_heavy_duty");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    for i,x in enumerate((-w/2+4,w/2-4)):
        for j,y in enumerate((-d/2+4,d/2-4)):
            box(o,"rack_post_%d_%d"%(i,j),(5,5,h),(x,y,h/2),m,1.1)
            for hole in range(11):
                box(o,"post_notch_%d_%d_%02d"%(i,j,hole),(1.2,1.1,.7),(x,y-2.8,10+hole*(h-20)/10),"stainless",.2)
    for s in range(5):
        z=24+s*(h-43)/4
        for side,y in (("front",-d/2+4),("rear",d/2-4)):
            box(o,"beam_%d_%s"%(s,side),(w-8,3,6),(0,y,z-3),m,1)
        for side,x in (("left",-w/2+4),("right",w/2-4)):
            box(o,"side_beam_%d_%s"%(s,side),(3,d-8,6),(x,0,z-3),m,1)
        for n in range(6):
            y=-d/2+8+n*(d-16)/5
            box(o,"slatted_deck_%d_%d"%(s,n),(w-13,5,2),(0,y,z),"metal_light",.5)
    for y in (-d/2+4,d/2-4):
        pipe(o,"rear_cross_brace_%s"%y,[(-w/2+5,y,30),(w/2-5,y,h-7)],m,9)
    return metadata(o,w,d,h,"shelf",160,{"levels":5,"fixed_parts":["rack_post_0_0","rack_post_0_1","rack_post_1_0","rack_post_1_1"],"safety":"load illustrative not certified"})

def vacuum(p):
    o=root("vacuum_cylinder");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    box(o,"chassis_carriage",(w*.67,d*.52,h*.18),(0,d*.12,h*.16),m,5)
    motor=disc(o,"horizontal_motor_shell",h*.30,d*.43,(0,d*.14,h*.52),m,"y")
    box(o,"dust_canister",(w*.44,d*.31,h*.45),(0,-d*.17,h*.57),"glass_opal",4)
    disc(o,"canister_cap",w*.24,2,(0,-d*.17,h*.81),"metal_dark")
    for x in (-w*.35,w*.35):
        ob=disc(o,"large_wheel_%s"%x,h*.21,3.3,(x,d*.27,h*.21),"metal_dark","x")
        disc(o,"wheel_hub_%s"%x,h*.12,3.6,(x*1.02,d*.27,h*.21),"stainless","x")
    disc(o,"front_caster",3.8,2,(0,-d*.34,5),"metal_dark")
    pipe(o,"ribbed_flexible_hose",[(0,-d*.22,h*.75),(-w*.2,-d*.55,h*.83),(-w*.4,-d*.69,h*.96),(-w*.48,-d*.80,h*.85)],"metal_dark",11)
    pipe(o,"telescopic_wand",[(-w*.48,-d*.80,h*.85),(-w*.64,-d*.98,h*.56)],"stainless",10)
    box(o,"floor_tool_head",(w*.56,d*.18,h*.09),(-w*.67,-d*.98,h*.12),"metal_dark",4)
    return metadata(o,w,d,h,None,parts={"canister":"removable dust chamber","hose":"curved flexible tube + rigid wand","wheels":3})

def washing_machine(p):
    o=root("washing_machine_front_load");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    box(o,"washer_chassis",(w,d,h-4),(0,0,h/2+2),m,4)
    box(o,"front_face",(w-2,2,h*.76),(0,-d/2-1,h*.43),"lacquer_cream",2)
    radius=w*.35
    disc(o,"visible_drum",radius*.77,1.4,(0,-d/2-2,h*.43),"stainless","y")
    for i in range(8):
        a=i*math.tau/8;x=math.cos(a)*radius*.54;z=h*.43+math.sin(a)*radius*.54
        disc(o,"drum_perforation_%d"%i,1.0,.5,(x,-d/2-3,z),"metal_dark","y")
    ring(o,"outer_door_ring",radius,1.9,(0,-d/2-4,h*.43),"stainless","y")
    disc(o,"door_window",radius*.74,.6,(0,-d/2-5,h*.43),"glass","y")
    ring(o,"seal_gasket",radius*.81,.7,(0,-d/2-5.5,h*.43),"ceramic_charcoal","y")
    box(o,"hinge",(5,3,8),(-radius,-d/2-5,h*.43),"stainless")
    box(o,"control_board",(w-2,2,h*.14),(0,-d/2-1,h*.9),"metal_light")
    disc(o,"cycle_dial",2.6,1.4,(-w*.28,-d/2-3,h*.9),"metal_dark","y")
    box(o,"detergent_drawer",(w*.23,3,5),(w*.17,-d/2-2,h*.91),"lacquer_sage")
    for x in (-w*.39,w*.39):
        for y in (-d*.39,d*.39):
            box(o,"support_feet_%s_%s"%(x,y),(4,4,3),(x,y,1.5),"metal_dark")
    return metadata(o,w,d,h,None,parts={"loading":"front","hinged_door":True,"detergent_drawer":True,"wet_drum":"reference only, not operational"})

def washing_utility_sink(p):
    o=root("washing_utility_sink_floor");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    rim_z=h*.81;bowl_h=h*.33;t=3.3
    for side,x in (("left",-w/2+t/2),("right",w/2-t/2)):
        box(o,"basin_wall_"+side,(t,d,bowl_h),(x,0,rim_z-bowl_h/2),m,3)
    for side,y in (("front",-d/2+t/2),("back",d/2-t/2)):
        box(o,"basin_wall_"+side,(w-2*t,t,bowl_h),(0,y,rim_z-bowl_h/2),m,3)
    box(o,"basin_bottom",(w-2*t,d-2*t,2),(0,0,rim_z-bowl_h),"stainless",2)
    for x in (-w/2+6,w/2-6):
        for y in (-d/2+6,d/2-6):
            box(o,"support_leg_%s_%s"%(x,y),(4,4,rim_z-bowl_h),(x,y,(rim_z-bowl_h)/2),m)
    box(o,"lower_storage_shelf",(w-12,d-12,2.2),(0,0,16),m)
    disc(o,"drain",4.5,1,(0,0,rim_z-bowl_h+1.2),"metal_dark")
    for a in range(6):
        phi=a*math.tau/6
        disc(o,"drain_hole_%d"%a,.65,.4,(math.cos(phi)*2.6,math.sin(phi)*2.6,rim_z-bowl_h+2),"stainless")
    pipe(o,"gooseneck_faucet",[(0,d/2-8,rim_z),(0,d/2-8,h-10),(0,d/2-13,h-2),(0,d/2-21,h-4)],"stainless",12)
    for side,x in (("hot",-12),("cold",12)):
        disc(o,"valve_"+side,2.3,1.3,(x,d/2-8,rim_z+2),"brass")
    return metadata(o,w,d,h,None,parts={"basin":"real open trough/side walls/bottom","drain":"separate insert","supply":"not connected"})

def water_dispenser(p):
    o=root("water_dispenser_floor");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    base_h=h*.66
    box(o,"cooler_body",(w,d,base_h),(0,0,base_h/2),m,6)
    box(o,"front_control_panel",(w*.72,2,base_h*.35),(0,-d/2-1,base_h*.70),"ceramic_charcoal",3)
    cylinder(o,"bottle_base_guide",w*.29,3,(0,0,base_h+1),"stainless",48)
    # Inverted water bottle is distinct; waist taper and neck emerge as parts.
    disc(o,"bottle_body",w*.25,h*.25,(0,0,base_h+h*.18),"glass")
    disc(o,"bottle_shoulder",w*.20,h*.055,(0,0,base_h+h*.33),"glass_opal")
    disc(o,"bottle_neck",w*.10,h*.045,(0,0,base_h+h*.33),"glass")
    for i,x in enumerate((-w*.22,w*.22)):
        disc(o,"tap_nozzle_%d"%i,2.3,2.5,(x,-d/2-4,base_h*.73),"brass","y")
        pipe(o,"tap_spout_%d"%i,[(x,-d/2-4,base_h*.73),(x,-d/2-7,base_h*.69)],"stainless",6)
    box(o,"drip_tray",(w*.66,d*.20,2),(0,-d/2-5,base_h*.48),"metal_dark",2)
    for j in range(5):
        box(o,"drip_rib_%d"%j,(w*.54,1.1,.6),(0,-d/2-5+j*1.0,base_h*.50),"stainless",.3)
    box(o,"service_door",(w*.70,1.7,base_h*.38),(0,-d/2-1,base_h*.23),m)
    return metadata(o,w,d,h,None,parts={"water_bottle":"inverted independent body","hot_cold_taps":2,"fluid":"illustrative only"})

def tv(p):
    o=root("tv_wall_mount");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    depth=min(d,17)
    box(o,"display_chassis",(w,4,h),(0,-depth*.18,h/2),m,2)
    box(o,"front_active_display",(w-3.5,1.4,h-3.5),(0,-depth*.4,h/2),"ceramic_charcoal",1)
    for x in (-w/2+1,w/2-1):
        box(o,"side_bezel_%s"%x,(2,1.5,h),(x,-depth*.44,h/2),"metal_dark",.7)
    for z in (1,h-1):
        box(o,"horizontal_bezel_%s"%z,(w-2,1.5,2),(0,-depth*.44,z),"metal_dark",.6)
    for j,x in enumerate((-w*.12,w*.12)):
        box(o,"vesa_plate_%d"%j,(8,2.5,h*.26),(x,depth*.15,h*.54),"stainless")
        pipe(o,"mount_arm_%d"%j,[(x,depth*.14,h*.53),(x,depth*.44,h*.53)],"metal_dark",10)
    box(o,"wall_anchor_plate",(w*.32,2.2,h*.40),(0,depth*.50,h*.50),"metal_dark",2)
    for i in range(8):
        x=-w*.18+i*w*.05
        box(o,"back_vent_%d"%i,(2.5,1.5,1.0),(x,depth*.12,h*.33),"metal_light",.4)
    box(o,"rear_io_module",(w*.24,3,h*.11),(w*.24,depth*.14,h*.26),"metal_dark")
    return metadata(o,w,d,h,None,parts={"wall_mount":"VESA 2 arm bracket","screen":"separate active area+bezel","no_live_media":True})
FUNCTIONS={name:globals()[name] for name in SPECS}
