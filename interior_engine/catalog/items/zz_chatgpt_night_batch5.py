"""ChatGPT authored batch5: ten individually structured indoor Forms, Windows Blender."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
import math

def breakfast_bar(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("breakfast_bar_island")
 top="marble_white" if p["top"]=="marble" else p["top"]
 cube(o,"countertop",(w,d,4),(0,0,h-2),top,1)
 for x in (-w/2+5,w/2-5):
  cube(o,"end_gable_"+str(x),(5,d-14,h-6),(x,4,(h-6)/2),p["body"],.7)
 cube(o,"rear_modesty",(w-12,3,h*.68),(0,d/2-8,h*.38),p["body"],.5)
 for z in (h*.26,h*.52):
  cube(o,"open_shelf_"+str(z),(w*.35,d*.65,2),(-w*.24,0,z),p["body"],.4)
 drawer_depth=d*.55
 drawer_front_y=-d/2+9
 for i,z in enumerate((h*.3,h*.56)):
  cube(o,"drawer_%d_floor"%i,(w*.36,drawer_depth,1.6),(w*.25,drawer_front_y+drawer_depth/2,z-h*.08),p["body"],.4)
  cube(o,"drawer_%d_back"%i,(w*.36,1.8,h*.15),(w*.25,drawer_front_y+drawer_depth-.9,z),p["body"],.4)
  for sign in (-1,1):
   x=w*(.25+sign*.18)
   cube(o,"drawer_%d_wall_%d"%(i,sign),(1.8,drawer_depth,h*.15),(x,drawer_front_y+drawer_depth/2,z),p["body"],.4)
  cube(o,"drawer_bearing_rail_%d"%i,(w-11,7,3),(0,drawer_front_y+drawer_depth*.66,z-h*.08-1.8),p["body"],.4)
  cube(o,"drawer_front_"+str(z),(w*.38,2,h*.18),(w*.25,drawer_front_y,z),p["body"],.7)
  cube(o,"drawer_handle_"+str(z),(w*.18,2.5,1),(w*.25,drawer_front_y-1.6,z),"stainless",.3)
 rail_y=-d/2+8
 rail_x=w/2-5
 for x in (-rail_x,rail_x):
  cube(o,"footrail_mount_"+str(x),(3,8,4),(x,rail_y,15),"stainless",.3)
 line(o,"footrest",[(-rail_x,rail_y,15),(rail_x,rail_y,15)],12,"stainless")
 return o

def countertop(p):
 w,d,t=p["width"],p["depth"],p["thickness"];o=root("countertop_straight")
 finish="marble_white" if p["finish"]=="marble" else p["finish"]
 # 2026-11-17 repair (floating underside stubs, thin tray look, invisible end caps): a solid
 # worktop resting flat on z=0 with a rounded bullnose front edge (its own visible profile),
 # square ends and a slim bevelled rear upstand. Nothing hangs below the base plane.
 cube(o,"solid_counter_slab",(w,d-3,t),(0,1.5,t/2),finish,2)
 cube(o,"bullnose_front_edge",(w,3.2,t),(0,-d/2+1.6,t/2),finish,min(12,t*3))
 cube(o,"rear_upstand",(w,1.6,9),(0,d/2-.8,t+4.5),finish,4)
 return o

def dish_rack(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("dish_rack_countertop")
 cube(o,"drain_tray",(w,d,2),(0,0,1),p["tray"],.8)
 for x in (-w/2+3,w/2-3):
  line(o,"side_frame_"+str(x),[(x,-d/2+3,3),(x,-d/2+3,h),(x,d/2-3,h),(x,d/2-3,3)],1.4,"stainless")
 for i in range(10):
  x=(i-4.5)*(w-12)/10
  line(o,"plate_separator_%02d"%i,[(x,-d*.34,4),(x,-d*.16,h*.67),(x,d*.18,4)],.9,"stainless")
 for y in (-d*.30,d*.30):
  line(o,"lower_rack_"+str(y),[(-w*.43,y,5),(w*.43,y,5)],1,"stainless")
 cube(o,"cutlery_cup",(w*.17,d*.22,h*.62),(w*.38,d*.24,h*.31),p["tray"],1)
 for x in (-w*.33,w*.33):cube(o,"rubber_foot_"+str(x),(3,3,1),(x,0,.5),"metal_dark",.3)
 return o

def food_prep_station(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("food_prep_station_butcher_block")
 cube(o,"endgrain_cutting_top",(w,d,7),(0,0,h-3.5),p["wood"],1)
 for x in (-w/2+6,w/2-6):
  for y in (-d/2+6,d/2-6):
   cube(o,"heavy_leg_%s_%s"%(x,y),(7,7,h-8.2),(x,y,(h-7+1.2)/2),p["wood"],.7)
   cube(o,"non_slip_leg_pad_%s_%s"%(x,y),(6.8,6.8,1.25),(x,y,.625),"metal_dark",.5)
 for z in (h*.22,h*.42):
  cube(o,"lower_slatted_shelf_frame_"+str(z),(w-16,d-16,2),(0,0,z),p["wood"],.3)
  for i in range(7):
   cube(o,"shelf_slat_%s_%s"%(z,i),(w-20,3,1.6),(0,(i-3)*(d-22)/7,z+1),p["wood"],.3)
 for x in (-w*.3,w*.3):
  cube(o,"top_endgrain_strip_"+str(x),(4,d-5,.5),(x,0,h+.25),"oak",.1)
 drawer_y=-d/2+4
 drawer_z=h*.74
 drawer_w=w*.43
 drawer_d=d*.55
 cube(o,"knife_drawer_front",(drawer_w,2,11),(0,drawer_y,drawer_z),p["wood"],.4)
 cube(o,"knife_drawer_floor",(drawer_w-2,drawer_d,1.6),(0,drawer_y+drawer_d/2,drawer_z-4.8),p["wood"],.3)
 for sign in (-1,1):
  x=sign*(drawer_w-3)/2
  cube(o,"knife_drawer_side_"+str(sign),(1.8,drawer_d,8.5),(x,drawer_y+drawer_d/2,drawer_z-.4),p["wood"],.3)
  cube(o,"drawer_slide_"+str(sign),(1.4,drawer_d,2.8),(x+sign*1.5,drawer_y+drawer_d/2,drawer_z-2.9),"metal_dark",.3)
 cube(o,"knife_drawer_back",(drawer_w-2,1.8,8.5),(0,drawer_y+drawer_d-.9,drawer_z-.4),p["wood"],.3)
 # Full-depth side rails reach both legs. Cross members carry the inset drawer slides.
 rail_len=d-12
 for sign in (-1,1):
  cube(o,"upper_side_rail_"+str(sign),(3,rail_len,6),(sign*(w/2-6),0,drawer_z-2),p["wood"],.4)
 for j,y in enumerate((drawer_y+6,drawer_y+drawer_d-3)):
  cube(o,"drawer_carrier_"+str(j),(w-12,4,4),(0,y,drawer_z-8.4),p["wood"],.4)
 cube(o,"drawer_pull",(18,2.4,1.4),(0,drawer_y-1.8,drawer_z),"stainless",.3)
 return o

def pantry_pullout(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("pantry_pullout_narrow")
 for x in (-w/2+1.5,w/2-1.5):
  cube(o,"vertical_side_"+str(x),(3,d,h),(x,0,h/2),p["body"],.4)
 cube(o,"back_panel",(w-4,1.5,h),(0,d/2-.75,h/2),p["body"],.3)
 cube(o,"front_pullout_face",(w-3,2,h-4),(0,-d/2-2,h/2),p["front"],.5)
 for z in (12,42,72,102,132,162):
  if z>h-10:continue
  cube(o,"basket_floor_"+str(z),(w-7,d-12,2),(0,0,z),p["body"],.3)
  for y in (-d/2+6,d/2-6):
   line(o,"basket_side_rail_%s_%s"%(z,y),[(-w*.39,y,z+8),(w*.39,y,z+8)],1.1,"stainless")
  for x in (-w*.39,w*.39):
   line(o,"basket_end_rail_%s_%s"%(z,x),[(x,-d*.36,z+8),(x,d*.36,z+8)],1.1,"stainless")
 for z in (14,h-12):
  line(o,"telescopic_slide_"+str(z),[(-w*.4,0,z),(w*.4,0,z)],1.3,"stainless")
 cube(o,"pull_handle",(2,3,22),(0,-d/2-4,h*.56),"stainless",.6)
 return o

def range_hood(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("range_hood_integrated")
 cube(o,"hood_canopy",(w,d,12),(0,0,6),p["finish"],1)
 cube(o,"lower_grease_filter",(w*.76,d*.73,1),(0,0,-.2),"metal_dark",.4)
 for i in range(9):
  cube(o,"filter_louver_%02d"%i,(w*.67,1.2,.5),(0,(i-4)*d*.065,-.8),"stainless",.1)
 cube(o,"duct_neck",(w*.42,d*.52,h-12),(0,d*.12,(h+12)/2),p["finish"],.5)
 for x in (-w*.38,w*.38):
  cylinder(o,"work_light_"+str(x),3.5,.7,(x,-d*.23,-.4),"glass_opal",24,.2)
 cube(o,"control_strip",(w*.42,2,2),(w*.18,-d/2-1,7),"metal_dark",.3)
 for i in range(4):cylinder(o,"button_"+str(i),.9,.8,(-w*.03+i*4,-d/2-2,7),"stainless",16,.2)
 for x in (-w*.37,w*.37):cube(o,"cabinet_mount_"+str(x),(3,3,6),(x,d*.34,12),"stainless",.3)
 return o

def door(p):
 w,h,t=p["width"],p["height"],p["thickness"];o=root("door_flush")
 cube(o,"solid_flush_leaf",(w,t,h),(0,0,h/2),p["finish"],.3)
 for z in (h*.16,h*.5,h*.84):
  cube(o,"edge_hinge_"+str(z),(3,1.6,11),(-w/2+1,-t/2-.8,z),"stainless",.3)
 cube(o,"mortise_lock_face",(1.5,2,22),(w/2-.75,0,h*.47),"stainless",.2)
 for y in (-t/2-2,t/2+2):
  cylinder(o,"handle_rosette_"+str(y),3.5,.8,(w*.31,y,h*.46),"stainless",32,.3)
  line(o,"lever_"+str(y),[(w*.31,y,h*.46),(w*.31-12,y,h*.46)],1.5,"stainless")
 cube(o,"bottom_drop_seal",(w-3,t+.2,1.2),(0,0,.6),"metal_dark",.2)
 cube(o,"top_edge",(w,t,.5),(0,0,h-.25),p["finish"],.1)
 return o

def window(p):
 w,h,d=p["width"],p["height"],p["depth"];o=root("window_fixed")
 for x in (-w/2+3,w/2-3):cube(o,"frame_jamb_"+str(x),(6,d,h),(x,0,h/2),p["frame"],.5)
 for z in (3,h-3):cube(o,"frame_rail_"+str(z),(w-8,d,6),(0,0,z),p["frame"],.5)
 cube(o,"insulated_glazing",(w-12,1.6,h-12),(0,0,h/2),"glass",.2)
 for y in (-d*.27,d*.27):
  cube(o,"glass_bead_left_"+str(y),(1,1.5,h-12),(-w/2+6,y,h/2),p["frame"],.2)
  cube(o,"glass_bead_right_"+str(y),(1,1.5,h-12),(w/2-6,y,h/2),p["frame"],.2)
 for x in (-w*.35,w*.35):
  cube(o,"weep_hole_cover_"+str(x),(3,1.2,1),(x,-d/2-.2,5),"metal_dark",.1)
 cube(o,"window_sill",(w+6,d+5,3),(0,0,1.5),p["frame"],.5)
 return o

def soap_holder(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("soap_holder_freestanding")
 cube(o,"draining_tray",(w,d,2),(0,0,3),p["finish"],1.1)
 for x in (-w/2+2,w/2-2):
  cube(o,"tray_long_rim_"+str(x),(2,d,h*.32),(x,0,3+h*.16),p["finish"],.6)
 for y in (-d/2+2,d/2-2):
  cube(o,"tray_short_rim_"+str(y),(w-4,2,h*.32),(0,y,3+h*.16),p["finish"],.6)
 for i in range(7):
  cube(o,"drain_ridge_%02d"%i,(1.1,d-9,1),( (i-3)*(w-12)/7,0,4.6),"stainless",.3)
 for x in (-w*.34,w*.34):
  for y in (-d*.3,d*.3):cylinder(o,"non_slip_foot_%s_%s"%(x,y),1.3,2,(x,y,1),"metal_dark",16,.3)
 return o

def tap(p):
 h,reach=p["height"],p["reach"];o=root("tap_single_lever")
 cylinder(o,"deck_escutcheon",4.5,1.6,(0,0,.8),p["finish"],48,.4)
 cylinder(o,"mixer_body",3.2,h*.56,(0,0,h*.28),p["finish"],40,.7)
 cylinder(o,"valve_cap",3.8,2.4,(0,0,h*.56),p["finish"],40,.3)
 # Points are in centimeters; line() expects the tube radius in millimeters.
 neck_height=h*.71
 outlet_height=h*.74
 spout=[(0,0,h*.55),(0,0,neck_height)]
 for i in range(1,49):
  t=i/48
  u=1-t
  y=-reach*(3*u*t*t+t*t*t)
  z=u**3*neck_height+3*u*u*t*(h*1.08)+3*u*t*t*(h*1.08)+t**3*outlet_height
  spout.append((0,y,z))
 line(o,"spout_curve",spout,11,p["finish"])
 cylinder(o,"aerator",1.4,1.5,(0,-reach,outlet_height-.6),"metal_dark",36,.3)
 handle_z=h*.56+.8
 line(o,"mixing_handle",[(2.2,0,handle_z),(4.7,0,handle_z+.35),(8.5,0,handle_z+1.3)],5.5,"stainless")
 cube(o,"lever_grip",(3.4,1.8,.9),(8.7,0,handle_z+1.3),p["finish"],.8)
 cylinder(o,"hot_cold_marker",.42,.3,(8.7,0,handle_z+1.8),"glass_opal",16,.1)
 return o

def install(register):
 specs=[
 ("breakfast_bar","island",breakfast_bar,{"width":(150,100,260),"depth":(75,50,110),"height":(95,80,115)},{"top":("oak","walnut","marble"),"body":("oak","walnut","lacquer_cream")},"floor","Island breakfast bar with foot rail and drawers"),
 ("countertop","straight",countertop,{"width":(180,60,350),"depth":(62,45,90),"thickness":(4,2,8)},{"finish":("oak","walnut","marble")},"wall","Straight kitchen countertop with rear upstand and underside support"),
 ("dish_rack","countertop",dish_rack,{"width":(48,30,80),"depth":(35,24,55),"height":(28,18,45)},{"tray":("stainless","metal_dark")},"surface","Dish rack with plate slots, drain tray and cutlery cup"),
 ("food_prep_station","butcher_block",food_prep_station,{"width":(100,65,180),"depth":(65,45,95),"height":(92,75,110)},{"wood":("oak","walnut")},"floor","Butcher block with end grain top, drawer, shelves and legs"),
 ("pantry_pullout","narrow",pantry_pullout,{"width":(35,25,55),"depth":(55,40,70),"height":(180,140,230)},{"body":("oak","walnut"),"front":("lacquer_cream","oak")},"floor","Tall narrow pullout pantry with basket shelves and sliding rails"),
 ("range_hood","integrated",range_hood,{"width":(60,45,120),"depth":(45,35,65),"height":(45,28,90)},{"finish":("stainless","metal_dark")},"wall","Integrated extraction hood with duct, filters and lighting"),
 ("door","flush",door,{"width":(90,65,120),"height":(210,180,250),"thickness":(4,3,8)},{"finish":("oak","walnut","lacquer_cream")},"wall","Flush door leaf with lever, lock and hinges"),
 ("window","fixed",window,{"width":(120,60,280),"height":(140,70,250),"depth":(12,8,25)},{"frame":("oak","metal_dark","lacquer_cream")},"wall","Fixed insulated window with glazing, frame and sill"),
 ("soap_holder","freestanding",soap_holder,{"width":(14,10,25),"depth":(10,8,18),"height":(7,5,13)},{"finish":("ceramic_white","stainless")},"surface","Freestanding soap tray with drainage ridges and rubber feet"),
 ("tap","single_lever",tap,{"height":(32,22,48),"reach":(20,12,32)},{"finish":("stainless","metal_dark")},"surface","Single lever faucet with aerator, spout and valve handle")]
 for family,form,fn,nums,choices,mount,desc in specs:
  params={k:number(k,*v,k.replace("_"," ").title()) for k,v in nums.items()}
  params.update({k:choice(v[0],v,k.replace("_"," ").title()) for k,v in choices.items()})
  defaults={k:v["default"] for k,v in params.items()}
  w=defaults.get("width",20);d=defaults.get("depth",defaults.get("reach",12));h=defaults.get("height",defaults.get("thickness",10))
  md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":mount,"role":"interior","description":desc,"clearance_cm":{"front":35,"behind":4},"support_surfaces":[]}
  register(family,form,fn,params,md,[{"relation":mount,"description":"Illustrative model; actual installation needs engineering verification."}],catalog_label_params=[k for k in ("width","height","finish") if k in params])
