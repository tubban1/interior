"""Single spring/foam mattress with sewn edge piping, pillow-top panel and quilting lines."""
from interior_engine.catalog.modeling import root,soft,cube,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def single(p):
 o=root("mattress_single");w=p["width"];l=p["length"];h=p["thickness"];c=p["fabric"]
 soft(o,"upholstered_core",(w,l,h-3),(0,0,(h-3)/2),c,round_cm=5)
 soft(o,"quilted_pillow_top",(w-1.5,l-1.5,3.1),(0,0,h-1.55),p["quilt"],round_cm=1.4)
 z=h-2.8
 for j in range(6):
  y=-l/2+11+(l-22)*j/5
  line(o,"quilt_seam_%02d"%j,[(-w/2+7,y,z),(w/2-7,y,z)],1.7,p["quilt"])
 for z,name in ((3,"bottom"),(h-3,"top")):
  pts=[(-w/2+3,-l/2+3,z),(w/2-3,-l/2+3,z),(w/2-3,l/2-3,z),(-w/2+3,l/2-3,z),(-w/2+3,-l/2+3,z)]
  line(o,"stitched_edge_"+name,pts,3.2,p["binding"])
 for side,x in (("left",-w/2+.4),("right",w/2-.4)):
  for j,y in enumerate((-l/4,l/4)):
   cube(o,"carry_handle_"+side+str(j),(.9,19,3),(x,y,h*.48),p["binding"],.7)
 set_dynamic(o,component_rules={"fixed_parts":["upholstered_core","quilted_pillow_top"],"repeat_modules":["quilt_seam_%02d"%i for i in range(6)],"stretch_zone":["upholstered_core","quilted_pillow_top"],"material_slots":{"cover":"fabric","quilt":"fabric","binding":"fabric"}})
 return o
def install(register):
 p={"width":number("width",90,80,120,"Single mattress outside width"),"length":number("length",200,185,210,"Single mattress outside length"),"thickness":number("thickness",23,18,30,"Actual mattress overall thickness"),"fabric":choice("linen_oat",("linen_oat","sofa_fabric","fabric_clay"),"Side fabric"),"quilt":choice("cotton_white",("cotton_white","linen_oat","sofa_fabric"),"Quilted top fabric"),"binding":choice("linen_oat",("linen_oat","fabric_clay","fabric_ink"),"Sewn edge piping")}
 md={"bbox_cm":{"min":[-45,-100,0],"max":[45,100,23],"size":[90,200,23]},"mount":"floor","role":"sleeping","clearance_cm":{"perimeter":0},"support_surfaces":[],"description":"Single upholstered mattress with real dual-layer soft shell, quilt seams, perimeter piping and fabric carrying handles; foam/spring type not certified."}
 register("mattress","single",single,p,md,[{"relation":"on","description":"Must lie on a suitable bed base with level support; load rating not certified."}],catalog_label_params=["width","length","thickness"])
