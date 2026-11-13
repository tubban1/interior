"""Ten independent S1 topology generators for Windows slots 101-110."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line,soft
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.registry import number,choice
FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")
SPECS={
"changing_table":("dresser",110,58,98),"child_bed":("low",155,83,64),
"children_desk":("adjustable",110,65,92),"decorative_bowl":("deep",34,34,17),
"gaming_chair":("office",71,73,132),"pet_bed":("rect",82,65,21),
"pet_door":("door",45,18,65),"sewing_cabinet":("drop_leaf",110,57,88),
"storage_organizer":("compartments",90,38,115),"toy_storage":("open_bin",105,48,65)}
def plank(o,n,s,p,m="oak"):return cube(o,n,s,p,m,bevel_mm=1.2)
def rod(o,n,a,b,m="metal_dark",r=7):return line(o,n,[a,b],r,m)
def disc(o,n,r,h,p,m="oak"):return cylinder(o,n,r,h,p,m,vertices=48,bevel_mm=1)
def done(o,w,d,h,parts):
    set_dynamic(o,component_rules=parts,support_surfaces=[])
    return o
def changing_table(p):
    w,d,h,m=vals(p);o=root("changing_table_dresser")
    plank(o,"cabinet_body",(w-7,d-6,h*.68),(0,0,h*.38),m)
    for i in range(3):
        z=h*.19+i*h*.21
        plank(o,"drawer_front_%d"%i,(w-13,3,h*.17),(0,-d/2,z),"lacquer_cream")
        rod(o,"drawer_handle_%d"%i,(-w*.13,-d/2-2,z),(w*.13,-d/2-2,z))
    plank(o,"padded_changing_pad",(w-13,d-13,5),(0,0,h-4),"linen_oat")
    for x in (-w*.46,w*.46):plank(o,"safety_rail_%s"%x,(3,d-10,13),(x,0,h-5),m)
    for y in (-d*.43,d*.43):plank(o,"end_guard_%s"%y,(w-10,3,10),(0,y,h-5),m)
    return done(o,w,d,h,{"topology":"three drawers, raised changing pad and perimeter guards"})
def child_bed(p):
    w,d,h,m=vals(p);o=root("child_bed_low")
    plank(o,"slatted_mattress",(w-14,d-12,11),(0,0,h*.39),"linen_oat")
    for x in (-w*.47,w*.47):plank(o,"long_side_rail_%s"%x,(4,d-4,16),(x,0,h*.31),m)
    for y in (-d*.45,d*.45):plank(o,"head_foot_panel_%s"%y,(w-7,5,h*.63 if y>0 else h*.4),(0,y,h*.45),m)
    for i in range(12):
        y=-d*.38+i*d*.069
        plank(o,"mattress_support_%02d"%i,(w-14,3,3),(0,y,h*.20),"walnut")
    for x in (-w*.43,w*.43):
        for y in (-d*.40,d*.40):plank(o,"floor_foot_%s_%s"%(x,y),(5,5,9),(x,y,4.5),m)
    return done(o,w,d,h,{"topology":"low child's bed with headboard, slats and mattress"})
def children_desk(p):
    w,d,h,m=vals(p);o=root("children_desk_adjustable")
    plank(o,"work_surface",(w,d,4),(0,0,h-2),m)
    for x in (-w*.40,w*.40):
        plank(o,"outer_telescoping_leg_%s"%x,(7,7,h*.46),(x,0,h*.23),"metal_dark")
        plank(o,"inner_telescoping_leg_%s"%x,(4,4,h*.43),(x,0,h*.67),"metal_light")
        for i in range(5):disc(o,"height_pin_%s_%d"%(x,i),.9,1.4,(x,-4,h*.35+i*h*.065),"stainless")
        plank(o,"floor_stabilizer_%s"%x,(9,d*.70,5),(x,0,2.5),"metal_dark")
    plank(o,"rear_book_stop",(w-10,3,12),(0,d*.45,h-3),"lacquer_cream")
    plank(o,"under_desk_tray",(w*.46,d*.45,3),(w*.20,0,h*.76),m)
    return done(o,w,d,h,{"topology":"dual telescoping legs with pin holes and rear book stop"})
def decorative_bowl(p):
    w,d,h,m=vals(p);o=root("decorative_bowl_deep");r=min(w,d)*.47
    disc(o,"foot_ring",r*.37,2,(0,0,1),"terracotta")
    for j in range(9):
        z=2+j*(h-3)/8
        radius=r*(.36+.64*math.sin((j+1)/10*math.pi/2))
        disc(o,"stacked_ceramic_shell_%d"%j,radius,1.5,(0,0,z),"ceramic_white")
    disc(o,"interior_base",r*.46,1.5,(0,0,h*.23),"ceramic_charcoal")
    for j in range(16):
        a=j*math.tau/16
        rod(o,"rim_segment_%d"%j,(r*math.cos(a),r*math.sin(a),h-1),(r*math.cos(a+math.tau/16),r*math.sin(a+math.tau/16),h-1),"brass",3)
    return done(o,w,d,h,{"topology":"deep layered ceramic vessel with defined rim and interior"})
def gaming_chair(p):
    w,d,h,m=vals(p);o=root("gaming_chair_office")
    soft(o,"seat_cushion",(w*.78,d*.69,12),(0,-d*.06,h*.39),"leather_black")
    soft(o,"high_bucket_back",(w*.75,15,h*.50),(0,d*.28,h*.71),"leather_black")
    for x in (-w*.36,w*.36):
        soft(o,"side_bolster_%s"%x,(9,d*.50,13),(x,0,h*.43),"leather_brown")
        plank(o,"armrest_%s"%x,(9,d*.50,6),(x,0,h*.54),"metal_dark")
        rod(o,"arm_support_%s"%x,(x,0,h*.39),(x,0,h*.53))
    rod(o,"gas_lift",(0,0,14),(0,0,h*.37),"stainless",18)
    for j in range(5):
        a=j*math.tau/5
        rod(o,"star_base_%d"%j,(0,0,13),(math.cos(a)*w*.43,math.sin(a)*d*.39,9),"metal_dark",15)
        disc(o,"caster_%d"%j,4,4,(math.cos(a)*w*.43,math.sin(a)*d*.39,4),"metal_dark")
    return done(o,w,d,h,{"topology":"five-star rolling base, gas column, bucket back and adjustable arms"})
def pet_bed(p):
    w,d,h,m=vals(p);o=root("pet_bed_rect")
    soft(o,"central_sleeping_pad",(w-17,d-17,8),(0,0,5),"linen_oat")
    for y in (-d*.43,d*.43):soft(o,"bolster_y_%s"%y,(w-6,12,16),(0,y,12),"wool_rug")
    for x in (-w*.43,w*.43):soft(o,"bolster_x_%s"%x,(12,d-16,16),(x,0,12),"wool_rug")
    for x in (-w*.35,w*.35):
        for y in (-d*.30,d*.30):disc(o,"rubber_foot_%s_%s"%(x,y),3,2,(x,y,1),"metal_dark")
    return done(o,w,d,h,{"topology":"removable mattress with four raised fabric bolsters"})
def pet_door(p):
    w,d,h,m=vals(p);o=root("pet_door_door")
    for x in (-w*.45,w*.45):plank(o,"vertical_jamb_%s"%x,(5,d*.65,h),(x,0,h/2),m)
    for z in (3,h-3):plank(o,"horizontal_jamb_%s"%z,(w,5,6),(0,0,z),m)
    plank(o,"swinging_flap",(w*.75,2,h*.67),(0,0,h*.48),"lacquer_sage")
    rod(o,"hinge_pin",(-w*.36,0,h*.81),(w*.36,0,h*.81),"stainless",7)
    for x in (-w*.34,w*.34):disc(o,"hinge_knuckle_%s"%x,2,3,(x,0,h*.81),"metal_dark")
    plank(o,"magnetic_bottom_latch",(w*.4,3,2),(0,-2,h*.14),"metal_dark")
    return done(o,w,d,h,{"topology":"frame, top pivot flap and magnetic bottom closure"})
def sewing_cabinet(p):
    w,d,h,m=vals(p);o=root("sewing_cabinet_drop_leaf")
    plank(o,"central_cabinet",(w*.52,d*.75,h*.78),(0,0,h*.41),m)
    plank(o,"main_worktop",(w*.56,d,4),(0,0,h-2),m)
    for x in (-w*.41,w*.41):
        plank(o,"folding_leaf_%s"%x,(w*.22,d*.91,3),(x,0,h-2),m)
        rod(o,"hinge_axis_%s"%x,(x-math.copysign(w*.09,x),-d*.38,h-4),(x-math.copysign(w*.09,x),d*.38,h-4),"stainless")
        rod(o,"diagonal_leaf_brace_%s"%x,(x*.63,0,h*.48),(x,0,h-7))
    for i in range(3):
        plank(o,"thread_drawer_%d"%i,(w*.42,3,h*.15),(0,-d*.39,h*.21+i*h*.19),"lacquer_cream")
        rod(o,"pull_%d"%i,(-8,-d*.42,h*.21+i*h*.19),(8,-d*.42,h*.21+i*h*.19),"brass")
    return done(o,w,d,h,{"topology":"two hinged drop leaves, diagonal braces and thread drawers"})
def storage_organizer(p):
    w,d,h,m=vals(p);o=root("storage_organizer_compartments")
    for x in (-w*.47,w*.47):plank(o,"side_panel_%s"%x,(4,d,h),(x,0,h/2),m)
    for z in (3,h*.33,h*.65,h-3):plank(o,"shelf_%s"%z,(w-4,d,4),(0,0,z),m)
    for row in range(3):
        for col in range(2):
            x=(-1 if col==0 else 1)*w*.16
            plank(o,"vertical_cubby_divider_%d_%d"%(row,col),(3,d-5,h*.25),(x,0,h*(.19+row*.31)),m)
            plank(o,"label_slot_%d_%d"%(row,col),(w*.17,2,3),(x,-d*.51,h*(.29+row*.31)),"metal_dark")
    plank(o,"back_sheet",(w-5,2,h-5),(0,d*.47,h/2),"lacquer_cream")
    return done(o,w,d,h,{"topology":"three-tier cubby system with vertical partitions and labels"})
def toy_storage(p):
    w,d,h,m=vals(p);o=root("toy_storage_open_bin")
    plank(o,"base_pan",(w-6,d-6,4),(0,0,5),m)
    for x in (-w*.46,w*.46):plank(o,"end_cheek_%s"%x,(5,d,h*.78),(x,0,h*.43),m)
    plank(o,"high_rear_wall",(w-8,4,h*.76),(0,d*.44,h*.44),m)
    plank(o,"low_front_lip",(w-8,4,h*.32),(0,-d*.44,h*.21),m)
    for i in range(3):
        x=(-1+i)*w*.28
        plank(o,"angled_bin_partition_%d"%i,(3,d*.74,h*.48),(x,0,h*.34),"lacquer_cream")
        plank(o,"front_label_%d"%i,(w*.20,2,3),(x,-d*.48,h*.32),"metal_dark")
    for x in (-w*.40,w*.40):
        for y in (-d*.37,d*.37):disc(o,"caster_%s_%s"%(x,y),4,3,(x,y,3),"metal_dark")
    return done(o,w,d,h,{"topology":"open-front three-compartment rolling toy bin"})
def vals(p):return p["width"],p["depth"],p["height"],p["finish"]
