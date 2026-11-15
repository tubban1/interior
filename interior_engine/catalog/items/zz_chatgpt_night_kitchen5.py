"""ChatGPT original 2026-11-15 kitchen forms: five semantically distinct parameterized geometries.
Isolated worktree only; pending independent review, never auto publish.
"""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

def kitchen_base_door(p):
 w,d,h=p["width"],p["depth"],p["height"]
 o=root("kitchen_base_door")
 t=1.8
 for s in (-1,1):
  cube(o,"cabinet_side_"+str(s),(t,d-4,h-11),(s*(w-t)/2,1,(h+11)/2),p["carcass"],.7)
 for z in (12,h-2):
  cube(o,"carcass_deck_"+str(z),(w-2*t,d-4,2),(0,1,z),p["carcass"],.6)
 cube(o,"back_board",(w-3,1.2,h-14),(0,d/2-1,(h+11)/2),p["carcass"],.4)
 cube(o,"internal_shelf",(w-4,d-8,2),(0,0,h*.48),p["carcass"],.6)
 cube(o,"recessed_toe_kick",(w-6,1.5,9),(0,-d/2+7,4.5),"metal_dark",.4)
 cube(o,"door_face",(w-3,2,h-15),(0,-d/2-1,(h+11)/2),p["door"],1.4)
 cube(o,"door_handle",(min(w*.33,22),2,1.7),(w*.19,-d/2-3,h*.72),"stainless",.5)
 for z in (h*.3,h*.78):
  cylinder(o,"door_hinge_"+str(int(z)),1.3,4,(-w/2+2,-d/2-1,z),"stainless",16,.3)
 for s in (-1,1):
  for y in (-1,1):
   cube(o,"adjustable_foot_%d_%d"%(s,y),(4,4,10),(s*(w/2-7),y*(d/2-8),5),"metal_dark",.4)
 set_dynamic(o,component_rules={"fixed_parts":["cabinet_side_-1","cabinet_side_1","door_face"],"material_slots":{"body":"carcass","door":"door"},"anchor_rules":{"wall_fixing_recommended":True}})
 return o

def kitchen_faucet_pullout(p):
 o=root("kitchen_faucet_pullout")
 h=p["height"]; reach=p["reach"];m=p["finish"]
 cylinder(o,"deck_mount_flange",4.4,1.4,(0,0,.7),m,48,.8)
 cylinder(o,"vertical_mixer_stem",2.6,h*.53,(0,0,h*.265),m,48,.7)
 cylinder(o,"mixer_collared_head",3.8,3.5,(0,0,h*.53),m,48,.5)
 line(o,"curved_swan_neck",[(0,0,h*.51),(0,0,h*.70),(0,-reach*.15,h*.90),(0,-reach*.48,h),(0,-reach*.84,h*.94),(0,-reach,h*.79)],20,m)
 cylinder(o,"pullout_spray_head",2.6,8.5,(0,-reach,h*.75),m,32,.6)
 cylinder(o,"spray_nozzle",2.2,1,(0,-reach,h*.70),"metal_dark",32,.2)
 line(o,"mixing_lever",[(4,0,h*.54),(9,0,h*.62),(11,0,h*.64)],8,m)
 cylinder(o,"hot_cold_indicator",.8,.6,(8,0,h*.63),"glass_opal",16,.1)
 set_dynamic(o,component_rules={"fixed_parts":["deck_mount_flange","vertical_mixer_stem","curved_swan_neck"],"material_slots":{"body":"metal"},"anchor_rules":{"plumbing_connection":"illustrative_only"}})
 return o

def kitchen_island_cooktop(p):
 o=root("kitchen_island_cooktop");w,d,h=p["width"],p["depth"],p["height"]
 for s in (-1,1):
  cube(o,"island_end_panel_"+str(s),(2,d-8,h-6),(s*(w/2-5),0,(h-6)/2),p["cabinet"],.7)
 cube(o,"rear_wall",(w-10,2,h-6),(0,d/2-5,(h-6)/2),p["cabinet"],.6)
 cube(o,"island_base",(w-8,d-10,8),(0,0,8),p["cabinet"],.8)
 for z in (h*.39,h*.67):
  cube(o,"open_storage_shelf_"+str(int(z)),(w*.36,d-16,2),(-w*.25,0,z),p["cabinet"],.5)
 for z in (h*.42,h*.65):
  cube(o,"drawer_front_"+str(int(z)),(w*.38,2,h*.19),(w*.24,-d/2+4,z),p["cabinet"],1)
  cube(o,"drawer_pull_"+str(int(z)),(w*.18,2,1),(w*.24,-d/2+2,z),"stainless",.2)
 cube(o,"worktop_slab",(w,d,4),(0,0,h-2),p["top"],1.2)
 cube(o,"ceramic_hob",(w*.42,d*.55,1.1),(w*.21,0,h+.55),"metal_dark",.6)
 for x in (w*.08,w*.32):
  for y in (-d*.14,d*.14):
   cylinder(o,"induction_ring_%d_%d"%(int(x),int(y)),min(w*.065,8),.15,(x,y,h+1.2),"stainless",48,.1)
 for i in range(4):
  cylinder(o,"touch_control_%d"%i,.65,.25,(w*.08+i*4,-d*.20,h+1.3),"glass_opal",16,.1)
 set_dynamic(o,support_surfaces=[{"name":"island_top","kind":"countertop","surface_height_cm":h,"size_cm":[w,d],"center_cm":[0,0,h],"max_load_kg":40}],component_rules={"fixed_parts":["worktop_slab","ceramic_hob","island_base"],"material_slots":{"top":"marble","carcass":"wood"},"anchor_rules":{"electric_installation":"illustrative_only"}})
 return o

def kitchen_sink_single_bowl(p):
 from math import cos, pi, sin
 import bpy
 from interior_engine.catalog.modeling import attach
 from interior_engine.materials.pbr import create

 o=root("kitchen_sink_single_bowl")
 width,depth,bowl_depth=p["width"],p["depth"],p["bowl_depth"]
 half_w,half_d=width/2,depth/2
 steps=8
 rings=[]

 def rounded_ring(x,y,r,z):
  points=[]
  for corner,(cx,cy) in enumerate(((x-r,y-r),(-x+r,y-r),(-x+r,-y+r),(x-r,-y+r))):
   for i in range(steps):
    angle=(corner+i/(steps-1))*pi/2
    points.append((cx+r*cos(angle),cy+r*sin(angle),z))
  rings.append(points)

 def drain_ring(z):
  rings.append([(3.2*cos(2*pi*i/(4*steps)),3.2*sin(2*pi*i/(4*steps)),z)
                for i in range(4*steps)])

 drain_ring(-bowl_depth)
 rounded_ring(half_w-8,half_d-8,4,-bowl_depth)
 rounded_ring(half_w-5,half_d-5,5,-bowl_depth+2.5)
 rounded_ring(half_w-4.5,half_d-4.5,5,-.4)
 rounded_ring(half_w-4,half_d-4,5,0)
 rounded_ring(half_w,half_d,2.3,0)
 rounded_ring(half_w,half_d,2.3,-.22)
 rounded_ring(half_w-4.2,half_d-4.2,5.3,-.22)
 rounded_ring(half_w-4.28,half_d-4.28,5.22,-.42)
 rounded_ring(half_w-4.78,half_d-4.78,5.22,-bowl_depth+2.42)
 rounded_ring(half_w-8,half_d-8,4,-bowl_depth-.22)
 drain_ring(-bowl_depth-.22)
 count=4*steps
 faces=[]
 for r in range(len(rings)):
  a,b=r*count,((r+1)%len(rings))*count
  for i in range(count):
   j=(i+1)%count
   faces.append((a+i,b+i,b+j,a+j))
 mesh=bpy.data.meshes.new("formed_basin")
 mesh.from_pydata([tuple(v/100 for v in point) for ring in rings for point in ring],[],faces)
 mesh.update()
 basin=bpy.data.objects.new("formed_basin",mesh)
 bpy.context.collection.objects.link(basin)
 attach(basin,o,"formed_basin")
 mesh.materials.append(create(p["finish"]))
 set_dynamic(o,component_rules={"fixed_parts":["formed_basin"],"material_slots":{"basin":p["finish"]},"anchor_rules":{"countertop_cutout_required":True,"plumbing_connection":"illustrative_only"}})
 return o

def kitchen_tall_appliance(p):
 o=root("kitchen_tall_appliance");w,h=p["width"],p["height"]
 # Front-most controls extend 4 cm plus their 1.9 cm radius.
 front_allowance=5.9
 d=p["depth"]-front_allowance
 t=2
 cube(o,"load_bearing_plinth",(w-1,d-4,10.2),(0,2,5.1),p["body"],.3)
 for s in (-1,1):
  cube(o,"tower_side_"+str(s),(t,d,h-10),(s*(w-t)/2,0,(h+10)/2),p["body"],.6)
 for z in (11,h-2):
  cube(o,"tower_deck_"+str(z),(w-4,d-3,2),(0,0,z),p["body"],.6)
 cube(o,"tower_back",(w-4,1.2,h-13),(0,d/2-.6,(h+10)/2),p["body"],.3)
 cube(o,"lower_oven_face",(w-7,3,h*.33),(0,-d/2-1.5,h*.37),"metal_dark",1)
 cube(o,"lower_oven_glass",(w-16,1.5,h*.21),(0,-d/2-3.5,h*.36),"glass",.5)
 cube(o,"oven_controls",(w-8,2.2,8),(0,-d/2-3,h*.55),"stainless",.5)
 for i in range(3):
  cylinder(o,"oven_knob_%d"%i,1.9,2.2,(-w*.2+i*w*.2,-d/2-4,h*.55),"metal_dark",24,.2)
 cube(o,"upper_microwave_face",(w-7,2.5,h*.22),(0,-d/2-1.5,h*.75),"metal_dark",1)
 cube(o,"upper_microwave_glass",(w-16,1.5,h*.14),(-3,-d/2-3,h*.75),"glass",.4)
 cube(o,"microwave_keypad",(4,1.5,h*.13),(w*.36,-d/2-3,h*.75),"stainless",.4)
 cube(o,"bottom_drawer",(w-7,2.5,h*.12),(0,-d/2-1.5,h*.13),p["body"],.7)
 cube(o,"bottom_drawer_pull",(w*.35,2,1.5),(0,-d/2-3.5,h*.14),"stainless",.4)
 # Restore the centre of the complete cabinet including its controls.
 for part in o.children:
  part.location.y += front_allowance/200
 set_dynamic(o,component_rules={"fixed_parts":["tower_side_-1","tower_side_1","lower_oven_face","upper_microwave_face"],"material_slots":{"carcass":"wood","appliances":"metal"},"anchor_rules":{"electrical_installation":"illustrative_only","anti_tip_required":True}})
 return o

def install(register):
 specs=[
 ("kitchen_base","door",kitchen_base_door,{"width":number("width",60,45,90,"Base cabinet width"),"depth":number("depth",60,50,70,"Base cabinet depth"),"height":number("height",87,75,95,"Base cabinet height"),"carcass":choice("oak",("oak","walnut","lacquer_cream"),"Carcass material"),"door":choice("lacquer_cream",("lacquer_cream","oak","walnut"),"Door material")},"floor","storage","Base kitchen cabinet with door, hinges, toe kick and internal shelf"),
 ("kitchen_faucet","pullout",kitchen_faucet_pullout,{"height":number("height",42,30,55,"Faucet top height"),"reach":number("reach",23,16,32,"Pullout spout reach"),"finish":choice("stainless",("stainless","metal_dark"),"Faucet finish")},"countertop","plumbing","Deck-mounted pullout kitchen faucet with gooseneck and separate spray head"),
 ("kitchen_island","cooktop",kitchen_island_cooktop,{"width":number("width",180,140,240,"Island width"),"depth":number("depth",95,75,115,"Island depth"),"height":number("height",92,85,100,"Worktop height"),"cabinet":choice("oak",("oak","walnut","lacquer_cream"),"Island base"),"top":choice("marble_white",("marble_white","oak","walnut"),"Worktop")},"floor","kitchen","Kitchen island with induction rings, drawers, shelves and worktop"),
 ("kitchen_sink","single_bowl",kitchen_sink_single_bowl,{"width":number("width",58,45,85,"Sink outer width"),"depth":number("depth",48,38,58,"Sink outer depth"),"bowl_depth":number("bowl_depth",20,15,28,"Sink bowl depth"),"finish":choice("stainless",("stainless","metal_dark"),"Sink material")},"countertop","plumbing","Open top single bowl sink with real walls, drain and flange"),
 ("kitchen_tall","appliance",kitchen_tall_appliance,{"width":number("width",65,55,85,"Appliance tower width"),"depth":number("depth",62,55,75,"Appliance tower depth"),"height":number("height",215,190,240,"Tower height"),"body":choice("oak",("oak","walnut","lacquer_cream"),"Cabinet finish")},"floor","kitchen","Full-height kitchen oven and microwave tower with distinct controls and glazing"),
 ]
 for f,form,fn,p,mount,role,desc in specs:
  defaults={k:v["default"] for k,v in p.items()}
  # Metadata bbox is an initial planning envelope; actual bbox is recomputed from Blender mesh.
  w=defaults.get("width",defaults.get("reach",25)*2);d=defaults.get("depth",defaults.get("reach",25)*2);h=defaults.get("height",35)
  md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":mount,"role":role,"clearance_cm":{"front":60,"behind":5},"support_surfaces":[],"description":desc}
  register(f,form,fn,p,md,[{"relation":mount,"description":"Illustrative non-engineered kitchen component; verify clearance and installation."}],catalog_label_params=[k for k in ("width","height","finish") if k in p])

