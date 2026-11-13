"""Seven unique S1 new household/outdoor Form topologies, slots 94–100.
All dimensions are cm and geometry is evaluated in Blender before S5 export.
"""
import math,bpy
from interior_engine.catalog.modeling import root,cube,cylinder,line,soft,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._casework import set_dynamic
SPECS={
"outdoor_rug":("rect",180,122,1.9,"outdoor_garden","floor","jute_rug"),
"outdoor_shower":("free_standing",78,78,214,"outdoor_garden","floor","stainless"),
"outdoor_storage":("box",138,72,78,"outdoor_garden","floor","lacquer_sage"),
"plant_stand":("single",50,50,102,"plants_floral","floor","oak"),
"planter":("long_box",130,40,39,"plants_floral","wall","terracotta"),
"art_table":("drafting",127,78,104,"accessories","floor","oak"),
"board_game_table":("rect",119,93,77,"accessories","floor","oak"),
}
FIN=("jute_rug","wool_rug","oak","walnut","lacquer_sage","metal_dark","stainless","terracotta","lacquer_cream")
def plank(o,n,s,p,m="oak",edge=1.5):return cube(o,n,s,p,m,bevel_mm=edge)
def pipe(o,n,points,m="stainless",rad=6):return line(o,n,points,rad,m)
def disk(o,n,r,h,p,m="metal_dark",axis="z"):
    ob=cylinder(o,n,r,h,p,m,vertices=48,bevel_mm=1.0)
    if axis=="y":ob.rotation_euler[0]=math.pi/2
    return ob
def hoop(o,n,r,th,p,m="stainless",axis="z"):
    bpy.ops.mesh.primitive_torus_add(major_segments=56,minor_segments=12,major_radius=r/100,minor_radius=th/100,location=tuple(v/100 for v in p))
    ob=attach(bpy.context.object,o,n);ob.data.materials.append(create(m))
    if axis=="y":ob.rotation_euler[0]=math.pi/2
    return ob
def tag(o,w,d,h,kind=None,load=20,parts=None):
    surfaces=[{"name":"main","kind":kind,"surface_height_cm":h,
       "size_cm":[w,d],"center_cm":[0,0,h],"max_load_kg":load}] if kind else []
    set_dynamic(o,support_surfaces=surfaces,component_rules=parts or {})
    return o
def outdoor_rug(p):
    o=root("outdoor_rug_rect");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    soft(o,"textile_ground",(w-5,d-5,h),(0,0,h/2),m,round_cm=.7)
    # Raised parallel courses and physically formed bound hem, not a solid recolored floor tile.
    for i in range(30):
        y=-d*.43+i*(d*.86/29)
        pipe(o,"weave_rib_%02d"%i,[(-w*.43,y,h*.85),(0,y,h*.85),(w*.43,y,h*.85)],"linen_oat",2.2)
    for sign in (-1,1):
        y=sign*(d/2-2)
        plank(o,"binding_hem_%s"%sign,(w-5,4,.9),(0,y,h*.65),"wool_rug",.5)
        for j in range(24):
            x=-w*.47+j*(w*.94/23)
            pipe(o,"fringe_%s_%02d"%(sign,j),[(x,y,h*.55),(x,y+sign*5.7,h*.53)],"linen_oat",3)
    for sign in (-1,1):
        x=sign*(w/2-2)
        plank(o,"side_hem_%s"%sign,(4,d-8,.7),(x,0,h*.7),"wool_rug",.4)
    return tag(o,w,d,h,None,parts={"textile":"layered body with ribbed weave and tuft fringes","usage":"outdoor rug, visual only"})
def outdoor_shower(p):
    o=root("outdoor_shower_free_standing");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    plank(o,"deck_base",(w,d,8),(0,0,4),"travertine",3)
    for i in range(9):
        x=-w*.38+i*w*.095
        plank(o,"drain_grate_%02d"%i,(1.5,d*.52,1.2),(x,0,8),"stainless",.4)
    disk(o,"vertical_column_base",9,4,(0,d*.31,10),"stainless")
    pipe(o,"vertical_supply",[(0,d*.31,9),(0,d*.31,h-22)],m,19)
    pipe(o,"bent_shower_arm",[(0,d*.31,h-22),(0,d*.31,h-7),(0,d*.08,h-7)],m,13)
    disk(o,"rainfall_head",16,2.2,(0,d*.08,h-8),"metal_light")
    for ring in (0,1,2):
        n=8 if ring else 1
        for j in range(n):
            ang=j*math.tau/n;r=ring*5.2
            disk(o,"shower_jet_%d_%02d"%(ring,j),.65,.7,
                 (r*math.cos(ang),d*.08+r*math.sin(ang),h-10),"stainless")
    disk(o,"mixing_valve",6,3,(0,d*.29,h*.48),"brass","y")
    pipe(o,"control_lever",[(0,d*.26,h*.48),(8,d*.23,h*.48)],"brass",7)
    pipe(o,"foot_rinse",[(0,d*.31,29),(0,d*.16,29),(0,d*.16,25)],"stainless",7)
    return tag(o,w,d,h,None,parts={"supply":"vertical pipe + horizontal head + thermostatic valve","drain":"separated slatted floor grate","wet_area":"no plumbing connection"})
def outdoor_storage(p):
    o=root("outdoor_storage_box");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    base=8
    plank(o,"weatherproof_bottom",(w-10,d-10,4),(0,0,base+2),m)
    for x in (-w/2+3,w/2-3):
        plank(o,"side_insulated_panel_%s"%x,(6,d-6,h-18),(x,0,(h-18)/2+base),m,3)
    for y in (-d/2+3,d/2-3):
        plank(o,"front_rear_panel_%s"%y,(w-8,6,h-18),(0,y,(h-18)/2+base),m,3)
    plank(o,"internal_divider",(4,d-12,h-24),(0,0,h*.46),"metal_light")
    # Removable split overhanging lids slide in dual horizontal side rails.
    for i,sign in enumerate((-1,1)):
        cx=sign*w*.25
        plank(o,"lift_off_lid_%d"%i,(w*.50+5,d+3,4.2),(cx,0,h-2.1),m,4.0)
        plank(o,"handle_recess_%d"%i,(w*.14,3,1.2),(cx,-d/2-2,h-3.0),"metal_dark",.7)
    for x in (-w/2+6,w/2-6):
        plank(o,"sliding_lid_track_%s"%x,(2.8,d-6,3.1),(x,0,h-7),"stainless")
    for x in (-w*.35,w*.35):
        for y in (-d*.36,d*.36):
            disk(o,"rolling_wheel_%s_%s"%(x,y),4.8,3,(x,y,5),"metal_dark","y")
    for k in range(5):
        plank(o,"weather_vent_%d"%k,(w*.24,2,1.1),(0,d/2+3,14+k*6),"metal_dark",.4)
    return tag(o,w,d,h,None,parts={"topology":"two-compartment storage with lift-off sliding lid sections","wheels":4,"hinged":False})
def plant_stand(p):
    o=root("plant_stand_single");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    radius=min(w,d)*.40
    disk(o,"upper_pot_saucer",radius*.76,2.5,(0,0,h-10),"terracotta")
    hoop(o,"outer_retaining_ring",radius,1,(0,0,h-8),"stainless")
    for j in range(3):
        ang=j*math.tau/3
        x=math.cos(ang)*(w*.36);y=math.sin(ang)*(d*.36)
        pipe(o,"slanted_leg_%d"%j,[(x,y,0),(x*.75,y*.75,h*.36),(x*.47,y*.47,h-11)],m,16)
        disk(o,"leg_foot_%d"%j,2.9,2,(x,y,1),"metal_dark")
    disk(o,"lower_cross_tray",radius*.43,1.8,(0,0,h*.30),"oak")
    for j in range(6):
        ang=j*math.tau/6
        x=math.cos(ang)*radius*.7;y=math.sin(ang)*radius*.7
        pipe(o,"saucer_rail_%d"%j,[(x,y,h*.30),(x,y,h*.58)],"stainless",4.5)
    return tag(o,w,d,h,"pot_support",30,{"pots":1,"construction":"tripod with 3 inclined legs and circular pot ring"})
def planter(p):
    o=root("planter_long_box");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    thickness=2.8
    plank(o,"bottom_pan",(w-6,d-6,3.2),(0,0,h*.16),m,1)
    for x in (-w/2+2,w/2-2):
        plank(o,"end_wall_%s"%x,(thickness,d-3,h*.66),(x,0,h*.52),m,2)
    for y in (-d/2+2,d/2-2):
        plank(o,"long_wall_%s"%y,(w-3,thickness,h*.66),(0,y,h*.52),m,2)
    plank(o,"soil_tray",(w-8,d-8,5),(0,0,h*.54),"soil",.8)
    plank(o,"overflow_drip_pan",(w-8,d-6,2.5),(0,0,2),"metal_light",1.3)
    for j in range(4):
        x=-w*.33+j*w*.22
        plank(o,"planter_subdivider_%d"%j,(2,d-9,h*.15),(x,0,h*.54),"terracotta",.6)
        disk(o,"drain_outlet_%d"%j,1.4,1,(x,-d*.28,h*.14),"metal_dark")
    for x in (-w*.36,w*.36):
        plank(o,"wall_mount_bracket_%s"%x,(7,8,h*.62),(x,d/2+3,h*.48),"stainless")
        pipe(o,"anchor_rod_%s"%x,[(x,d/2+3,h*.72),(x,d/2+8,h*.72)],"metal_dark",10)
    return tag(o,w,d,h,None,parts={"mount":"wall/railing long trough with rear clamps","drainage":"independent catch pan","not_same_as":"garden_planter/rect raised planting bed"})
def art_table(p):
    o=root("art_table_drafting");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    base_h=h*.77
    for x in (-w/2+8,w/2-8):
        for y in (-d/2+7,d/2-7):
            plank(o,"leg_%s_%s"%(x,y),(5.5,5.5,base_h),(x,y,base_h/2),"metal_dark",2)
    plank(o,"under_shelf",(w-19,d-16,3.4),(0,0,base_h*.32),m,2)
    plank(o,"lower_frame",(w-16,d-13,4),(0,0,base_h-4),"metal_dark")
    tilted=plank(o,"tilting_board",(w-11,d-12,3.2),(0,0,base_h+8),m,3)
    tilted.rotation_euler[0]=math.radians(-18)
    for x in (-w*.34,w*.34):
        pipe(o,"angle_lock_%s"%x,[(x,d*.18,base_h-4),(x,d*.26,base_h+16)],"stainless",10)
        disk(o,"pivot_hinge_%s"%x,2.1,3,(x,d*.18,base_h-4),"brass","y")
    plank(o,"front_drawing_ledge",(w-15,4,2.0),(0,-d*.38,base_h+4),"walnut",1)
    plank(o,"sliding_parallel_rule",(w-14,2,1.5),(0,0,base_h+13),"stainless",.4)
    for j in range(2):
        x=(j-.5)*w*.44
        plank(o,"paper_drawer_%d"%j,(w*.38,4,9),(x,-d/2+3,base_h-12),"lacquer_cream",2)
        pipe(o,"drawer_pull_%d"%j,[(x-8,-d/2-1,base_h-12),(x+8,-d/2-1,base_h-12)],"brass",4)
    return tag(o,w,d,h,"drafting",25,{"mechanism":"tilting top with angular lock arms, fixed parallel rule","adjustable":"reference tilt 18 degrees"})
def board_game_table(p):
    o=root("board_game_table_rect");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    well=h-7
    for x in (-w/2+7,w/2-7):
        for y in (-d/2+7,d/2-7):
            plank(o,"table_leg_%s_%s"%(x,y),(6,6,h-6),(x,y,(h-6)/2),"walnut",3)
    plank(o,"recessed_playfield",(w-19,d-19,3),(0,0,well),"wool_rug_sage",1.5)
    # Raised functional perimeter forms actual recessed well and card grooves.
    for side,y in (("front",-d/2+5),("rear",d/2-5)):
        plank(o,"perimeter_rail_"+side,(w-2,10,6),(0,y,h-3),m,3)
        plank(o,"card_channel_"+side,(w*.58,2.2,1.4),(0,y*.98,h+0.2),"metal_dark",.7)
    for side,x in (("left",-w/2+5),("right",w/2-5)):
        plank(o,"perimeter_rail_"+side,(10,d-14,6),(x,0,h-3),m,3)
    plank(o,"hidden_cover_panel_left",(w*.47,d*.76,1.5),(-w*.235,d*.02,h-9),"oak",.7)
    plank(o,"hidden_cover_panel_right",(w*.47,d*.76,1.5),(w*.235,d*.02,h-9),"oak",.7)
    for sx in (-1,1):
        for sy in (-1,1):
            x=sx*w*.38;y=sy*d*.35
            disk(o,"cup_holder_%s_%s"%(sx,sy),4.5,1.6,(x,y,h+0.4),"ceramic_charcoal")
            hoop(o,"cup_holder_rim_%s_%s"%(sx,sy),4.4,.4,(x,y,h+1.2),"brass")
    for y in (-d/2+7,d/2-7):
        plank(o,"lengthwise_apron_%s"%y,(w-14,4,11),(0,y,h-13),"walnut")
    return tag(o,w,d,h,"game",45,{"playfield":"actual inset felt well below top rim","cup_holders":4,"removable_covers":2,"not_ordinary_table":True})
FUNCTIONS={x:globals()[x] for x in SPECS}
