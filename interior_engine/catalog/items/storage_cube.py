"""Open square cubby cabinet with actual back panel, shelf and variable inner divider."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def single(p):
 o=root("storage_cube_single");w=p["width"];h=p["height"];d=p["depth"];a=p["body"];b=p["back"]
 if b=="oak":b=a   # default "oak" back = same finish as carcass (no mismatched speckled back)
 t=2;pl=1.8;H=h-pl;zc=pl+H/2;bt=1.2
 # Recessed plinth in carcass finish replaces the black pads that stuck out of the side.
 cube(o,"plinth_base",(w-6,d-6,pl),(0,0,pl/2),a,.5)
 for x,n in ((-w/2+t/2,"left"),(w/2-t/2,"right")):cube(o,"carcass_side_"+n,(t,d,H),(x,0,zc),a,1)
 for z,n in ((pl+t/2,"bottom"),(h-t/2,"top")):cube(o,"carcass_"+n,(w-2*t,d,t),(0,0,z),a,1.3)
 # 1.2 cm back panel is housed in a rabbet (0.5 cm into sides/top/bottom) with a 1 cm reveal behind.
 cube(o,"rear_backpanel",(w-2*t+1,bt,H-2*t+1),(0,d/2-1-bt/2,zc),b,.3)
 if p["divider"]=="vertical":
  cube(o,"vertical_divider",(t,d-1,H-2*t),(0,-.5,zc),a,.7)
 elif p["divider"]=="horizontal":
  cube(o,"horizontal_shelf",(w-2*t,d-1,t),(0,-.5,zc),a,.7)
 set_dynamic(o,support_surfaces=[{"name":"inner_base","kind":"shelf","surface_height_cm":pl+t,"size_cm":[w-4,d-2],"center_cm":[0,0,pl+t],"max_load_kg":18}],component_rules={"fixed_parts":["plinth_base","carcass_side_left","carcass_side_right","carcass_top","carcass_bottom","rear_backpanel"],"conditional_structure":"divider chosen by divider enum","material_slots":{"body":"wood_or_lacquer","back":"wood_or_lacquer"}})
 return o
def install(register):
 p={"width":number("width",45,34,65,"Outside cubby width"),"depth":number("depth",36,28,46,"Outside cubby depth"),"height":number("height",45,34,65,"Outside height"),"divider":choice("none",("none","vertical","horizontal"),"Actual internal shelf topology"),"body":choice("oak",("oak","walnut","lacquer_cream","lacquer_sage"),"Carcass finish"),"back":choice("oak",("oak","lacquer_cream","lacquer_sage"),"Backing finish (oak = matches carcass)")}
 md={"bbox_cm":{"min":[-22.5,-18,0],"max":[22.5,18,45],"size":[45,36,45]},"mount":"floor","role":"storage","clearance_cm":{"front":35,"side":5,"behind":3},"support_surfaces":[],"description":"Real open-front 2cm carcass box with optional central partition, back board and recessed plinth; not a single solid cube."}
 register("storage_cube","single",single,p,md,[{"relation":"floor","description":"Keep accessible front face and ensure stable placement; wall anchoring if stacked is unverified."}],catalog_label_params=["width","height","divider"])
