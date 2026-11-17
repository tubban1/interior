"""ChatGPT authored ten distinct interior Forms, 06:45 Windows batch 4.
Uncommitted isolated worktree; visual approval pending.
"""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
import math

def kitchen_wall(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("kitchen_wall")
 for s in (-1,1):cube(o,"wall_side_%s"%s,(2,d,h),(s*(w-2)/2,0,h/2),p["body"],.4)
 for z in (1,h-1):cube(o,"wall_deck_%s"%z,(w-4,d,2),(0,0,z),p["body"],.4)
 cube(o,"wall_back",(w-4,1.5,h-4),(0,d/2-.75,h/2),p["body"],.3)
 cube(o,"interior_shelf",(w-5,d-4,1.5),(0,0,h*.47),p["body"],.4)
 cube(o,"single_hinged_door",(w-3,2,h-3),(0,-d/2-1,h/2),p["door"],.8)
 for z in (h*.19,h*.81):cylinder(o,"hinge_%d"%z,1.1,2.7,(-w/2+2,-d/2-1,z),"stainless",16,.2)
 cube(o,"pull_handle",(2,2,13),(w*.35,-d/2-3,h*.5),"stainless",.5)
 for x in (-w*.35,w*.35):cube(o,"mounting_bracket_%s"%x,(5,2,5),(x,d/2+1,h-5),"metal_dark",.3)
 return o

def bathtub(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("bathtub")
 # Hollow freestanding bath, open rim, tapered look by layered rim and body walls.
 cube(o,"bath_base",(w-13,d-13,4),(0,0,7),p["finish"],2)
 for s in (-1,1):
  cube(o,"long_tub_wall_%s"%s,(w-7,5,h-10),(0,s*(d-5)/2,(h+4)/2),p["finish"],2)
  cube(o,"end_tub_wall_%s"%s,(5,d-13,h-10),(s*(w-5)/2,0,(h+4)/2),p["finish"],2)
 for s in (-1,1):
  cube(o,"rolled_long_rim_%s"%s,(w,5,3),(0,s*(d-3)/2,h-3),p["finish"],2)
  cube(o,"rolled_end_rim_%s"%s,(5,d-10,3),(s*(w-3)/2,0,h-3),p["finish"],2)
 cylinder(o,"chrome_drain",4.5,.8,(0,0,9),"stainless",32,.3)
 cylinder(o,"overflow_cover",3,.7,(w/2-4,0,h*.62),"stainless",24,.2)
 for s in (-1,1):cube(o,"bath_foot_%s"%s,(10,10,8),(s*(w/2-20),0,4),"stainless",1)
 return o

def medicine_cabinet(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("medicine_cabinet")
 for s in (-1,1):cube(o,"side_%s"%s,(1.5,d,h),(s*(w-1.5)/2,0,h/2),p["carcass"],.4)
 for z in (1,h-1,h*.34,h*.68):cube(o,"shelf_%d"%z,(w-3,d-2,1.5),(0,0,z),p["carcass"],.4)
 cube(o,"rear",(w-2,1,h),(0,d/2-.5,h/2),p["carcass"],.2)
 cube(o,"medicine_door",(w-2,2,h-2),(0,-d/2-1,h/2),p["door"],.7)
 for z in (h*.2,h*.8):cylinder(o,"hinge_%s"%z,1.1,2.8,(-w/2+2,-d/2-2,z),"stainless",16,.2)
 cube(o,"door_pull",(2,2,10),(w*.35,-d/2-3,h*.5),"stainless",.5)
 return o

def mirror_cabinet(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("mirror_cabinet")
 for s in (-1,1):cube(o,"cabinet_side_%s"%s,(1.5,d,h),(s*(w-1.5)/2,0,h/2),p["body"],.3)
 for z in (1,h-1,h*.5):cube(o,"cabinet_shelf_%s"%z,(w-3,d-3,1.5),(0,0,z),p["body"],.3)
 cube(o,"back_panel",(w-2,1,h-2),(0,d/2-.5,h/2),p["body"],.2)
 cube(o,"hinged_mirror_door",(w-2,2,h-2),(0,-d/2-1,h/2),"stainless",.4)
 cube(o,"reflective_mirror_sheet",(w-5,.4,h-5),(0,-d/2-2.2,h/2),"mirror",.2)
 for z in (h*.18,h*.82):cylinder(o,"hinge_%s"%z,1,2.8,(-w/2+2,-d/2-1,z),"stainless",16,.2)
 cube(o,"mirror_handle",(1.6,2,8),(w*.39,-d/2-3,h*.5),"stainless",.4)
 return o

def shower(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("shower_enclosed")
 cube(o,"shower_tray",(w,d,8),(0,0,4),"ceramic_white",2)
 cube(o,"shower_tray_lip",(w-5,d-5,1),(0,0,8),"ceramic_white",1)
 for x in (-w/2+3,w/2-3):cube(o,"upright_%s"%x,(2.4,2.4,h-8),(x,-d/2+2,(h+8)/2),"stainless",.4)
 cube(o,"fixed_glass_panel",(w*.47,1.1,h-12),(-w*.265,-d/2+2,(h+8)/2),"glass",.3)
 cube(o,"swinging_glass_door",(w*.45,1.1,h-12),(w*.26,-d/2+2,(h+8)/2),"glass",.3)
 cube(o,"shower_door_handle",(2,5,18),(w*.42,-d/2-3,h*.5),"stainless",.5)
 cube(o,"rear_glass_wall",(w,1.1,h-8),(0,d/2-1,(h+8)/2),"glass",.3)
 cylinder(o,"drain",5,.8,(0,0,8.6),"stainless",32,.2)
 line(o,"shower_riser",[(w*.30,d/2-5,65),(w*.30,d/2-5,h-18)],2,"stainless")
 cylinder(o,"shower_head",9,1.6,(w*.30,d/2-5,h-18),"stainless",32,.4)
 return o

def shower_head(p):
 h=p["height"];o=root("shower_head_handheld")
 cylinder(o,"grip_handle",2.1,16,(0,0,9),p["finish"],32,.7)
 cylinder(o,"connector",1.5,4,(0,0,1),p["finish"],24,.2)
 line(o,"angled_neck",[(0,0,16),(0,0,21),(0,-4,25)],3.3,p["finish"])
 cylinder(o,"spray_head_body",5.8,3.2,(0,-4,25),p["finish"],48,.6)
 cylinder(o,"spray_face",5.2,.7,(0,-4,27),"metal_dark",48,.2)
 for i in range(12):
  a=i*math.tau/12
  cylinder(o,"nozzle_%02d"%i,.35,.5,(math.cos(a)*3,-4+math.sin(a)*3,27.6),"stainless",12,.1)
 line(o,"flexible_hose",[(0,0,0),(3,0,-8),(7,0,-13),(12,0,-9),(14,0,-3)],1.3,"metal_dark")
 return o

def shower_screen(p):
 w,h=p["width"],p["height"];o=root("shower_screen_fixed")
 cube(o,"glass_screen",(w,1.1,h),(0,0,h/2),"glass",.4)
 cube(o,"floor_u_channel",(w+2,3,3),(0,0,1.5),"stainless",.3)
 cube(o,"wall_u_channel",(3,3,h),(-w/2,0,h/2),"stainless",.3)
 cube(o,"upper_trim",(w+2,2,2),(0,0,h-1),"stainless",.3)
 line(o,"stabilizer_bar",[(w/2-4,0,h-8),(w/2-4,45,h-8)],2,"stainless")
 for z in (h*.25,h*.75):cylinder(o,"wall_anchor_%s"%z,1.4,3,(-w/2-2,0,z),"stainless",16,.2)
 return o

def toilet(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("toilet_floor_compact")
 cube(o,"ceramic_pedestal",(w*.72,d*.54,h*.42),(0,-d*.10,h*.21),"ceramic_white",5)
 cylinder(o,"bowl_outer",w*.44,h*.23,(0,-d*.18,h*.51),"ceramic_white",48,3)
 cylinder(o,"inner_bowl_dark",w*.32,.5,(0,-d*.18,h*.745),"metal_dark",48,.2)
 cylinder(o,"seat_ring",w*.44,3,(0,-d*.18,h*.78),"ceramic_white",48,1)
 cube(o,"tank",(w*.9,d*.28,h*.44),(0,d*.35,h*.74),"ceramic_white",4)
 cube(o,"tank_lid",(w*.95,d*.32,3),(0,d*.35,h*.96),"ceramic_white",1)
 cylinder(o,"flush_button",3,1.5,(0,d*.35,h*.99),"stainless",32,.3)
 for x in (-w*.25,w*.25):cylinder(o,"seat_hinge_%s"%x,1.4,3,(x,d*.05,h*.81),"stainless",16,.3)
 return o

def paper_holder(p):
 h=p["height"];o=root("toilet_paper_holder_stand")
 cylinder(o,"floor_plate",12,2,(0,0,1),p["finish"],48,1)
 cylinder(o,"vertical_stand",2,h-4,(0,0,h/2),p["finish"],24,.4)
 line(o,"paper_arm",[(0,0,h-6),(0,-16,h-6)],2,p["finish"])
 cylinder(o,"roll_core",3,13,(0,-10,h-6),"oak",24,.4)
 cylinder(o,"paper_roll",6.5,12,(0,-10,h-6),"ceramic_white",40,1)
 cylinder(o,"arm_endcap",3,2,(0,-17,h-6),p["finish"],24,.3)
 line(o,"spare_roll_support",[(0,0,h*.4),(0,-9,h*.4)],1.6,p["finish"])
 return o

def backsplash(p):
 w,h=p["width"],p["height"];o=root("backsplash_glass")
 cube(o,"glass_splash_panel",(w,1.1,h),(0,0,h/2),p["glass"],.4)
 for x in (-w/2+3,w/2-3):
  for z in (3,h-3):
   cylinder(o,"corner_standoff_%s_%s"%(x,z),1.5,3,(x,-2,z),"stainless",20,.2)
 cube(o,"lower_rail",(w+1,2,1.7),(0,0,.85),"stainless",.3)
 cube(o,"upper_rail",(w+1,2,1.7),(0,0,h-.85),"stainless",.3)
 cube(o,"socket_cutout_frame",(13,1.4,9),(w*.22,-1.2,h*.32),"stainless",.4)
 cube(o,"socket_face",(10,1,6),(w*.22,-2.1,h*.32),"ceramic_white",.3)
 for x in (-2,2):cylinder(o,"socket_port_%s"%x,.7,.5,(w*.22+x,-2.8,h*.32),"metal_dark",12,.1)
 return o

def install(register):
 specs=[
 ("kitchen_wall","single_door",kitchen_wall,{"width":number("width",60,40,100,"Cabinet width"),"depth":number("depth",35,25,50,"Cabinet depth"),"height":number("height",75,55,110,"Cabinet height"),"body":choice("oak",("oak","walnut","lacquer_cream"),"Carcass"),"door":choice("lacquer_cream",("oak","walnut","lacquer_cream"),"Door")},"wall","Wall cabinet with a hinged door, inner shelf and mounting brackets"),
 ("bathtub","freestanding",bathtub,{"width":number("width",170,130,200,"Bath length"),"depth":number("depth",75,60,100,"Bath width"),"height":number("height",58,45,70,"Bath rim height"),"finish":choice("ceramic_white",("ceramic_white","lacquer_cream"),"Tub finish")},"floor","Hollow freestanding tub with rolled rim, overflow and drain"),
 ("medicine_cabinet","plain",medicine_cabinet,{"width":number("width",46,30,80,"Width"),"depth":number("depth",18,12,28,"Depth"),"height":number("height",65,45,95,"Height"),"carcass":choice("oak",("oak","lacquer_cream"),"Body"),"door":choice("lacquer_cream",("oak","lacquer_cream"),"Door")},"wall","Medicine storage with internal shelves, door and hinges"),
 ("mirror_cabinet","single",mirror_cabinet,{"width":number("width",65,45,100,"Width"),"depth":number("depth",16,12,26,"Depth"),"height":number("height",75,50,110,"Height"),"body":choice("lacquer_cream",("oak","lacquer_cream"),"Cabinet body")},"wall","Mirrored hinged door on a shelved bathroom cabinet"),
 ("shower","enclosed",shower,{"width":number("width",90,75,130,"Shower width"),"depth":number("depth",90,75,130,"Shower depth"),"height":number("height",210,190,240,"Enclosure height")},"floor","Glass enclosed shower with tray, hinged door, riser and drain"),
 ("shower_head","handheld",shower_head,{"height":number("height",28,22,40,"Head length"),"finish":choice("stainless",("stainless","metal_dark"),"Finish")},"wall","Handheld shower with hose, nozzles and grip"),
 ("shower_screen","fixed",shower_screen,{"width":number("width",95,60,140,"Panel width"),"height":number("height",205,180,235,"Panel height")},"floor","Fixed glass shower screen with stabilization rail"),
 ("toilet","floor_compact",toilet,{"width":number("width",37,32,50,"Width"),"depth":number("depth",62,52,78,"Depth"),"height":number("height",78,65,90,"Height")},"floor","Compact toilet with pedestal, bowl, seat and cistern"),
 ("toilet_paper_holder","stand",paper_holder,{"height":number("height",67,48,85,"Stand height"),"finish":choice("stainless",("stainless","metal_dark"),"Finish")},"floor","Free-standing toilet paper holder with roll and spare-roll arm"),
 ("backsplash","glass",backsplash,{"width":number("width",120,60,260,"Width"),"height":number("height",55,35,90,"Height"),"glass":choice("glass",("glass","glass_opal"),"Glass finish")},"wall","Glass kitchen splashback with mounting hardware and socket surround")
 ]
 for family,form,fn,params,mount,desc in specs:
  v={k:x["default"] for k,x in params.items()};w=v.get("width",30);d=v.get("depth",12);h=v.get("height",30)
  md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":mount,"role":"bathroom" if family not in ("kitchen_wall","backsplash") else "kitchen","clearance_cm":{"front":50,"behind":5},"support_surfaces":[],"description":desc}
  register(family,form,fn,params,md,[{"relation":mount,"description":"Illustrative placement; plumbing, safety and mounting require engineering review."}],catalog_label_params=[k for k in ("width","height","finish") if k in params])
