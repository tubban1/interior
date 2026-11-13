"""Open square cubby cabinet with actual back panel, shelf and variable inner divider."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def single(p):
 o=root("storage_cube_single");w=p["width"];h=p["height"];d=p["depth"];a=p["body"];b=p["back"]
 t=2
 for x,n in ((-w/2+t/2,"left"),(w/2-t/2,"right")):cube(o,"carcass_side_"+n,(t,d,h),(x,0,h/2),a,1)
 for z,n in ((t/2,"bottom"),(h-t/2,"top")):cube(o,"carcass_"+n,(w-2*t,d,t),(0,0,z),a,1.3)
 cube(o,"rear_backpanel",(w-2*t,.75,h-2*t),(0,d/2-.375,h/2),b,.3)
 if p["divider"]=="vertical":
  cube(o,"vertical_divider",(t,d-1,h-2*t),(0,-.5,h/2),a,.7)
 elif p["divider"]=="horizontal":
  cube(o,"horizontal_shelf",(w-2*t,d-1,t),(0,-.5,h/2),a,.7)
 for x,n in ((-w/2+2,"left"),(w/2-2,"right")):
  cube(o,"base_pad_"+n,(5,5,.65),(x,0,.325),"metal_dark",.5)
 set_dynamic(o,support_surfaces=[{"name":"inner_base","kind":"shelf","surface_height_cm":2,"size_cm":[w-4,d-2],"center_cm":[0,0,2],"max_load_kg":18}],component_rules={"fixed_parts":["carcass_side_left","carcass_side_right","carcass_top","carcass_bottom","rear_backpanel"],"conditional_structure":"divider chosen by divider enum","material_slots":{"body":"wood_or_lacquer","back":"wood_or_lacquer"}})
 return o
def install(register):
 p={"width":number("width",45,34,65,"Outside cubby width"),"depth":number("depth",36,28,46,"Outside cubby depth"),"height":number("height",45,34,65,"Outside height"),"divider":choice("none",("none","vertical","horizontal"),"Actual internal shelf topology"),"body":choice("oak",("oak","walnut","lacquer_cream","lacquer_sage"),"Carcass finish"),"back":choice("lacquer_cream",("oak","lacquer_cream","lacquer_sage"),"Backing finish")}
 md={"bbox_cm":{"min":[-22.5,-18,0],"max":[22.5,18,45],"size":[45,36,45]},"mount":"floor","role":"storage","clearance_cm":{"front":35,"side":5,"behind":3},"support_surfaces":[],"description":"Real open-front 2cm carcass box with optional central partition, back board and protective pads; not a single solid cube."}
 register("storage_cube","single",single,p,md,[{"relation":"floor","description":"Keep accessible front face and ensure stable placement; wall anchoring if stacked is unverified."}],catalog_label_params=["width","height","divider"])
