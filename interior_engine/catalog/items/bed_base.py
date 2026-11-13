"""Slatted adjustable-height double bed base; discrete telescoping risers, fixed slat sections."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def adjustable(p):
 o=root("bed_base_adjustable");w=p["width"];l=p["length"];h=p["height"];m=p["frame"];s=p["slats"]
 x=w/2-4.5;y=l/2-6
 for side,v in (("left",-1),("right",1)):
  cube(o,"side_stringer_"+side,(5,l-7,13),(v*x,0,h-9),m,2.5)
 for side,v in (("foot",-1),("head",1)):
  cube(o,"end_brace_"+side,(w-13,5,10),(0,v*(l/2-4.5),h-10),m,2.5)
 cube(o,"central_load_rail",(5,l-10,9),(0,0,h-13),m,1.5)
 count=12
 for i in range(count):
  yy=-l/2+12+(l-24)*i/(count-1)
  cube(o,"support_slat_%02d"%i,(w-13,5,2.4),(0,yy,h-2.9),s,1)
 for i,sx in enumerate((-1,1)):
  for j,sy in enumerate((-1,1)):
   xx=sx*x;yy=sy*y
   cube(o,"telescoping_outer_%d_%d"%(i,j),(5.5,5.5,h*.50),(xx,yy,h*.25),m,1.3)
   cube(o,"telescoping_inner_%d_%d"%(i,j),(4.1,4.1,h*.50+1.3),(xx,yy,h*.70),p["risers"],1.0)
   cube(o,"height_lock_%d_%d"%(i,j),(6,6,1.9),(xx,yy,h*.52),p["risers"],.9)
 set_dynamic(o,support_surfaces=[{"name":"slats","kind":"bed_base","surface_height_cm":h,"size_cm":[w-9,l-9],"center_cm":[0,0,h],"max_load_kg":200}],component_rules={"fixed_parts":["central_load_rail"],"repeat_modules":["support_slat_%02d"%i for i in range(count)],"reposition_supports":["telescoping_outer_0_0","telescoping_outer_0_1","telescoping_outer_1_0","telescoping_outer_1_1"],"material_slots":{"frame":"wood","slats":"wood","height_risers":"metal"}})
 return o
def install(register):
 p={"width":number("width",160,120,200,"Slatted mattress-support width"),"length":number("length",200,190,220,"Bed outside length"),"height":number("height",35,26,47,"Slat deck adjustable elevation"),"frame":choice("walnut",("walnut","oak","dark_wood"),"Surround rails"),"slats":choice("oak",("oak","walnut"),"Independent fixed-thickness slats"),"risers":choice("metal_dark",("metal_dark","stainless"),"Telescoping leg pieces")}
 md={"bbox_cm":{"min":[-80,-100,0],"max":[80,100,35],"size":[160,200,35]},"mount":"floor","role":"sleeping","clearance_cm":{"front":40,"side":45,"behind":15},"support_surfaces":[],"description":"Actual slatted bed platform with adjustable-height telescoping legs, central bearer and twelve separate slats; load capacity illustrative only."}
 register("bed_base","adjustable",adjustable,p,md,[{"relation":"floor","description":"Support on level floor with mattress above and ventilation underneath."}],catalog_label_params=["width","length","height"])
