"""Ten distinct geometric S1 forms, Windows slots 111-120."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line,soft
from interior_engine.catalog.items._casework import set_dynamic
FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")
SPECS={
"fruit_bowl":("round",34,34,14),"vase_table":("small",25,25,43),
"balance_ball":("round",65,65,65),"boxing_bag":("hanging",38,38,120),
"computer_keyboard":("compact",45,16,4),"computer_station":("cabinet",100,65,155),
"cpu_tower":("full",23,49,52),"document_tray":("desktop",35,27,24),
"dumbbell_rack":("horizontal",120,55,105),"exercise_bike":("recumbent",145,65,110)}
def box(o,n,s,p,m="oak"):return cube(o,n,s,p,m,bevel_mm=1.2)
def cyl(o,n,r,h,p,m="metal_dark"):return cylinder(o,n,r,h,p,m,vertices=48,bevel_mm=1)
def bar(o,n,a,b,m="metal_dark",r=6):return line(o,n,[a,b],r,m)
def finish(o,topology):
    set_dynamic(o,component_rules={"topology":topology,"material_slots":{"main":"wood_or_metal","detail":"existing_pbr"}},support_surfaces=[])
    return o
def dims(p):return p["width"],p["depth"],p["height"],p["finish"]
def fruit_bowl(p):
    w,d,h,m=dims(p);o=root("fruit_bowl_round");r=min(w,d)*.46
    cyl(o,"raised_foot",r*.27,2,(0,0,1),m)
    for i in range(12):
        a=i*math.tau/12
        bar(o,"radial_rib_%02d"%i,(r*.25*math.cos(a),r*.25*math.sin(a),3),(r*math.cos(a),r*math.sin(a),h*.83),m,3)
        bar(o,"rim_%02d"%i,(r*math.cos(a),r*math.sin(a),h*.83),(r*math.cos(a+math.tau/12),r*math.sin(a+math.tau/12),h*.83),m,3)
    cyl(o,"central_drain_plate",r*.3,1,(0,0,3),m)
    return finish(o,"open wire basket with twelve structural radial ribs and circular rim")
def vase_table(p):
    w,d,h,m=dims(p);o=root("vase_table_small")
    for x in (-w*.34,w*.34):
        for y in (-d*.34,d*.34):
            bar(o,"leg_%s_%s"%(x,y),(x,y,2),(x*.8,y*.8,h*.88),m,5)
    box(o,"top_plate",(w,d,3),(0,0,h-2),m)
    cyl(o,"integrated_vase_foot",w*.14,3,(0,0,h*.75),"ceramic_white")
    for j in range(6):
        z=h*.76+j*h*.042
        cyl(o,"vase_body_ring_%d"%j,w*(.13+.06*math.sin(j*math.pi/6)),1.5,(0,0,z),"ceramic_white")
    return finish(o,"four-legged side table with integrated central ceramic vase")
def balance_ball(p):
    w,d,h,m=dims(p);o=root("balance_ball_round");r=min(w,d,h)*.47
    # Segmented latitudinal hoops and longitudinal curved meridians form an actual sphere-like shell.
    for j in range(1,16):
        theta=j*math.pi/16
        rr=r*math.sin(theta);z=h/2+r*math.cos(theta)
        for i in range(24):
            a=i*math.tau/24;b=(i+1)*math.tau/24
            bar(o,"latitude_%02d_%02d"%(j,i),(rr*math.cos(a),rr*math.sin(a),z),(rr*math.cos(b),rr*math.sin(b),z),"lacquer_sage",2.4)
    for i in range(16):
        a=i*math.tau/16
        for j in range(16):
            t=j*math.pi/16;u=(j+1)*math.pi/16
            bar(o,"meridian_%02d_%02d"%(i,j),(r*math.sin(t)*math.cos(a),r*math.sin(t)*math.sin(a),h/2+r*math.cos(t)),(r*math.sin(u)*math.cos(a),r*math.sin(u)*math.sin(a),h/2+r*math.cos(u)),"lacquer_sage",2)
    cyl(o,"inflation_valve",2,1,(0,0,h*.97),"metal_dark")
    return finish(o,"spherical exercise ball with crossing meridian and latitude mesh and valve")
def boxing_bag(p):
    w,d,h,m=dims(p);o=root("boxing_bag_hanging");r=min(w,d)*.43
    cyl(o,"padded_bag",r,h*.73,(0,0,h*.39),"leather_black")
    for z in (h*.12,h*.63):
        cyl(o,"reinforcement_band_%s"%z,r*1.04,3,(0,0,z),"leather_brown")
    for i in range(4):
        a=i*math.tau/4
        bar(o,"suspension_chain_%d"%i,(r*.8*math.cos(a),r*.8*math.sin(a),h*.76),(0,0,h*.96),"stainless",4)
    cyl(o,"ceiling_eye",5,4,(0,0,h*.98),"metal_dark")
    return finish(o,"suspended padded cylindrical punching bag with four chains and reinforced straps")
def computer_keyboard(p):
    w,d,h,m=dims(p);o=root("computer_keyboard_compact")
    box(o,"sloped_chassis",(w,d,h*.6),(0,0,h*.35),"metal_dark")
    for row in range(4):
        count=14 if row<3 else 11
        for col in range(count):
            x=(col-(count-1)/2)*w/(count+1)
            y=(row-1.5)*d*.22
            box(o,"keycap_%d_%02d"%(row,col),(w*.049,d*.14,h*.23),(x,y,h*.78),"lacquer_cream")
    box(o,"spacebar",(w*.35,d*.12,h*.24),(0,-d*.39,h*.78),"lacquer_cream")
    for x in (-w*.40,w*.40):box(o,"rubber_foot_%s"%x,(3,3,.4),(x,d*.35,.2),"metal_dark")
    return finish(o,"compact four-row keyboard with individually modeled keys, spacebar and angled chassis")
def computer_station(p):
    w,d,h,m=dims(p);o=root("computer_station_cabinet")
    for x in (-w*.47,w*.47):box(o,"vertical_frame_%s"%x,(4,d,h),(x,0,h/2),m)
    for z in (4,h*.42,h*.72,h-3):box(o,"shelf_%s"%z,(w-4,d*.86,4),(0,0,z),m)
    box(o,"rear_crossbar",(w*.90,3,7),(0,d*.44,h*.62),"metal_dark")
    box(o,"monitor_hutch",(w*.68,d*.20,h*.20),(0,d*.32,h*.83),m)
    box(o,"pullout_keyboard_platform",(w*.72,d*.43,3),(0,-d*.28,h*.39),"lacquer_cream")
    for x in (-w*.30,w*.30):bar(o,"keyboard_slide_%s"%x,(x,-d*.44,h*.40),(x,d*.20,h*.40),"stainless",3)
    box(o,"cpu_compartment_side",(3,d*.73,h*.30),(w*.19,0,h*.20),m)
    return finish(o,"enclosed computer station with hutch, sliding keyboard shelf and CPU bay")
def cpu_tower(p):
    w,d,h,m=dims(p);o=root("cpu_tower_full")
    box(o,"metal_chassis",(w,d,h),(0,0,h/2),"metal_dark")
    box(o,"glass_side_panel",(1,d*.82,h*.82),(-w*.49,0,h*.53),"glass_clear")
    for i in range(3):
        z=h*(.24+i*.23)
        cyl(o,"front_fan_%d"%i,w*.27,2,(0,-d*.51,z),"metal_light")
        for j in range(6):
            a=j*math.tau/6
            bar(o,"fan_spoke_%d_%d"%(i,j),(0,-d*.53,z),(w*.21*math.cos(a),-d*.54,z+w*.21*math.sin(a)),"metal_dark",2)
    for i in range(8):box(o,"rear_io_%d"%i,(w*.09,1,h*.035),(-w*.28+i*w*.08,d*.51,h*.79),"stainless")
    for x in (-w*.35,w*.35):
        for y in (-d*.35,d*.35):box(o,"foot_%s_%s"%(x,y),(3,4,2),(x,y,1),"metal_dark")
    return finish(o,"full computer chassis with transparent side, three front fans, rear I/O and feet")
def document_tray(p):
    w,d,h,m=dims(p);o=root("document_tray_desktop")
    for level in range(3):
        z=2+level*h*.33
        box(o,"tray_floor_%d"%level,(w,d,2),(0,0,z),m)
        for x in (-w*.47,w*.47):box(o,"tray_side_%d_%s"%(level,x),(2,d,h*.18),(x,0,z+h*.09),m)
        box(o,"tray_rear_%d"%level,(w-3,2,h*.18),(0,d*.47,z+h*.09),m)
        box(o,"front_label_%d"%level,(w*.34,1,2),(0,-d*.49,z+2),"metal_dark")
    for x in (-w*.43,w*.43):
        for y in (-d*.42,d*.42):bar(o,"tier_post_%s_%s"%(x,y),(x,y,2),(x,y,h*.82),"stainless",3)
    return finish(o,"three separated letter trays on four vertical posts with label holders")
def dumbbell_rack(p):
    w,d,h,m=dims(p);o=root("dumbbell_rack_horizontal")
    for x in (-w*.44,w*.44):
        bar(o,"angled_upright_%s"%x,(x,-d*.37,2),(x,0,h*.92),m,9)
        bar(o,"rear_brace_%s"%x,(x,d*.37,2),(x,0,h*.92),m,9)
        box(o,"foot_%s"%x,(8,d,5),(x,0,2.5),m)
    for z in (h*.36,h*.68,h*.90):
        for y in (-d*.12,d*.12):bar(o,"rack_rail_%s_%s"%(z,y),(-w*.45,y,z),(w*.45,y,z),"metal_dark",7)
        for i in range(5):
            x=(-2+i)*w*.17
            bar(o,"dumbbell_handle_%s_%d"%(z,i),(x-7,0,z+5),(x+7,0,z+5),"stainless",4)
            for xx in (x-8,x+8):cyl(o,"weight_plate_%s_%d_%s"%(z,i,xx),5,3,(xx,0,z+5),"metal_dark")
    return finish(o,"A-frame three-tier rack with paired rails and fifteen distinct dumbbells")
def exercise_bike(p):
    w,d,h,m=dims(p);o=root("exercise_bike_recumbent")
    for y in (-d*.38,d*.38):bar(o,"floor_runner_%s"%y,(-w*.46,y,4),(w*.46,y,4),m,8)
    bar(o,"main_low_beam",(-w*.38,0,19),(w*.33,0,19),m,11)
    cyl(o,"flywheel",d*.23,12,(w*.22,0,h*.29),"metal_dark")
    bar(o,"seat_post",(-w*.24,0,17),(-w*.24,0,h*.43),"stainless",9)
    soft(o,"reclined_seat",(w*.25,d*.65,9),(-w*.24,0,h*.45),"leather_black")
    soft(o,"backrest",(w*.09,d*.62,h*.36),(-w*.38,0,h*.66),"leather_black")
    bar(o,"console_mast",(w*.21,0,h*.32),(w*.40,0,h*.86),m,7)
    box(o,"display",(w*.19,5,h*.12),(w*.40,0,h*.87),"metal_dark")
    for y in (-d*.23,d*.23):
        bar(o,"pedal_crank_%s"%y,(w*.22,0,h*.29),(w*.22,y,h*.35),"stainless",5)
        box(o,"pedal_%s"%y,(w*.12,d*.18,3),(w*.22,y,h*.35),"metal_dark")
    return finish(o,"recumbent cycle with low frame, flywheel, cranks, reclined seat and console")
