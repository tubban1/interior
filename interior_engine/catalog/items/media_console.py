"""Low television console with two swing-front cabinets and an open centre AV bay."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def low(p):
 o=root("media_console_low");w=p["width"];d=p["depth"];h=p["height"];m=p["body"];front=p["front"]
 z0=13;body_h=h-z0
 cube(o,"large_top",(w,d,2.7),(0,0,h-1.35),m,2)
 cube(o,"base_floor",(w-3,d-1,2.2),(0,0,z0+1.1),m,1)
 for side,s in (("left",-1),("right",1)):
  cube(o,"outer_side_"+side,(2.3,d-1,body_h-2.7),(s*(w/2-1.15),0,z0+(body_h-2.7)/2),m,1)
 # Back closes against the top underside and floor, not a full-length gap.
 cube(o,"rear_panel",(w-4,1,body_h-2),(0,d/2-.5,z0+(body_h-2)/2),m,1)
 for s,side in ((-1,"left"),(1,"right")):
  x=s*(w*.17)
  # Overlap both the floor (top at z0+2.2) and the top panel (bottom h-2.7).
  cube(o,"bay_partition_"+side,(2.0,d-1,body_h-4),(x,0,z0+body_h/2),m,.8)
  # Cabinet fronts fit *inside* declared outside width: .335+.155=.49 of w.
  # Former .36+.155=.515 w pushed both fronts beyond the cabinet by 3%.
  xx=s*w*.335
  # Inset cabinet fronts rather than projecting 2.15 cm ahead of the top.
  cube(o,"cabinet_door_"+side,(w*.31,2.1,body_h-8),(xx,-d/2+1.1,z0+body_h/2),front,1.1)
  # A thin flush metal pull occupies the front face without changing the
  # declared outer depth; 0.05cm proud of the door, 0cm beyond the top.
  cube(o,"recess_pull_"+side,(w*.11,.1,.8),(xx,-d/2+.05,h-13),"brass",.2)
 # Positive joints at both partitions and the rear wall, without changing bbox.
 cube(o,"open_av_shelf",(w*.34,d-1.0,2),(0,-.3,z0+body_h*.53),m,.8)
 # Four actual corner feet: two front + two rear, not a single depth-centre line.
 for x,sx in ((-w/2+13,"left"),(w/2-13,"right")):
  for y,fy in ((-d/2+6,"front"),(d/2-6,"rear")):
   # Foot top embeds 1cm into the actual carcass base; no unsupported row.
   cube(o,"leg_"+sx+"_"+fy,(4.7,4.7,z0+1),(x,y,(z0+1)/2),p["legs"],1.2)
 set_dynamic(o,support_surfaces=[{"name":"media_top","kind":"shelf","surface_height_cm":h,"size_cm":[w-7,d-7],"center_cm":[0,0,h],"max_load_kg":25},{"name":"av_bay","kind":"shelf","surface_height_cm":z0+body_h*.53,"size_cm":[w*.28,d-7],"center_cm":[0,0,z0+body_h*.53],"max_load_kg":12}],component_rules={"fixed_parts":["outer_side_left","outer_side_right","bay_partition_left","bay_partition_right"],"stretch_zone":["large_top","base_floor","open_av_shelf"],"material_slots":{"body":"wood_or_lacquer","front":"wood_or_lacquer","legs":"wood"}})
 return o
def install(register):
 p={"width":number("width",172,135,215,"Low AV console outside width"),"depth":number("depth",43,36,55,"Console outside depth"),"height":number("height",54,44,64,"Console top height"),"body":choice("oak",("oak","walnut","lacquer_cream","lacquer_sage"),"Carcass body"),"front":choice("lacquer_sage",("lacquer_sage","lacquer_cream","walnut","oak"),"Door panels"),"legs":choice("walnut",("walnut","oak","dark_wood"),"Under-console fixed-height timber feet")}
 md={"bbox_cm":{"min":[-86,-21.5,0],"max":[86,21.5,54],"size":[172,43,54]},"mount":"floor","role":"media_storage","clearance_cm":{"front":70,"behind":15},"support_surfaces":[],"description":"TV cabinet with two distinct swing-door fronts, open central AV bay, raised legs and support top. Hinges/electrics not simulated."}
 register("media_console","low",low,p,md,[{"relation":"floor","description":"Keep rear ventilation gap and cabinet-door swing access; wall anti-tip fixings may be necessary."}],catalog_label_params=["width","height","front"])
