"""True integrated picnic table: five table planks, two fixed benches, A-frame support and braces."""
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def integrated_bench(p):
 o=root("picnic_table_integrated_bench");w=p["length"];d=p["span"];h=p["height"];wood=p["wood"];frame=p["frame"]
 tw=d*.47;bench_w=d*.17;bench_y=d/2-bench_w/2;bench_h=h*.56;run=w/2-13
 for i in range(5):
  y=(i-2)*(tw/5)
  cube(o,"table_plank_%02d"%i,(w-3,tw/5-.7,3.4),(0,y,h-1.7),wood,1.6)
 for side,s in (("left",-1),("right",1)):
  for j in range(2):
   off=(j-.5)*(bench_w/2)
   cube(o,"bench_"+side+"_plank_%d"%j,(w-16,bench_w/2-.6,3.5),(0,s*bench_y+off,bench_h-1.75),wood,2.0)
  cube(o,"seat_carrier_"+side,(w-27,5,6),(0,s*bench_y,bench_h-7),frame,1.1)
 for i,x in enumerate((-run,run)):
  for s,side in ((-1,"left"),(1,"right")):
   line(o,"a_leg_%d_"%i+side,[(x,s*(bench_y+6),2.4),(x,s*8,h-8)],37,frame)
  cube(o,"leg_crossbeam_%d"%i,(8,d*.82,4.5),(x,0,bench_h-8),frame,2.0)
  cube(o,"table_foot_rail_%d"%i,(8,tw-6,4.5),(x,0,h-5),frame,1.0)
 cube(o,"lengthwise_spine",(2*run-4,4.4,5),(0,0,bench_h-12),frame,1.4)
 set_dynamic(o,support_surfaces=[{"name":"table","kind":"table","surface_height_cm":h,"size_cm":[w-9,tw-2],"center_cm":[0,0,h],"max_load_kg":50},{"name":"bench_left","kind":"seat","surface_height_cm":bench_h,"size_cm":[w-20,bench_w],"center_cm":[0,-bench_y,bench_h],"max_load_kg":150},{"name":"bench_right","kind":"seat","surface_height_cm":bench_h,"size_cm":[w-20,bench_w],"center_cm":[0,bench_y,bench_h],"max_load_kg":150}],component_rules={"fixed_parts":["a_leg_0_left","a_leg_0_right","a_leg_1_left","a_leg_1_right"],"repeat_modules":["table_plank_%02d"%i for i in range(5)],"stretch_zone":["table_plank_%02d"%i for i in range(5)],"material_slots":{"slats":"wood","A_frames":"wood"}})
 return o
def install(register):
 p={"length":number("length",180,150,225,"Picnic group overall length"),"span":number("span",145,130,160,"Outside fixed-bench seating span"),"height":number("height",76,73,79,"Tabletop height"),"wood":choice("oak",("oak","walnut","dark_wood"),"Plank wood"),"frame":choice("dark_wood",("dark_wood","oak","walnut"),"A-frame finish")}
 md={"bbox_cm":{"min":[-90,-72.5,0],"max":[90,72.5,76],"size":[180,145,76]},"mount":"floor","role":"dining","clearance_cm":{"front":90,"side":90,"behind":90},"support_surfaces":[],"description":"Outdoor fixed-bench picnic table with two attached benches and structural A frames; not weather or load certified."}
 register("picnic_table","integrated_bench",integrated_bench,p,md,[{"relation":"floor","description":"Provide approach and walk-round clearance around integrated seats."}],catalog_label_params=["length","span","wood"])
