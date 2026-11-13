"""Single recessed circular ceiling downlight: actual bezel, housing, baffle and recessed lens."""
from interior_engine.catalog.modeling import root,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def single(p):
 o=root("ceiling_spot_single");d=p["diameter"];depth=p["depth"];m=p["housing"];diff=p["lens"]
 cylinder(o,"recess_can",d*.45,depth-1.2,(0,0,(depth-1.2)/2+1.2),m,64,.8)
 cylinder(o,"mounting_bezel",d*.50,1.5,(0,0,.75),m,64,.65)
 cylinder(o,"inner_dark_baffle",d*.37,2.0,(0,0,1.6),"metal_dark",64,.5)
 cylinder(o,"recessed_opal_lens",d*.32,.5,(0,0,1.0),diff,64,.25)
 cylinder(o,"lamp_core",d*.21,2.0,(0,0,3.2),"bulb_opal",48,.4)
 for side,s in (("left",-1),("right",1)):
  from interior_engine.catalog.modeling import cube
  cube(o,"spring_clip_"+side,(2.5,4.5,1.0),(s*(d/2-1),0,depth*.6),"stainless",.4)
 set_dynamic(o,component_rules={"fixed_parts":["recess_can","mounting_bezel","recessed_opal_lens","inner_dark_baffle"],"material_slots":{"housing":"metal","lens":"opal","baffle":"dark_metal"},"anchor_rules":{"recess_depth_cm":depth,"electrical_certification":False}})
 return o
def install(register):
 p={"diameter":number("diameter",14,11,21,"Trim outer diameter"),"depth":number("depth",11,8,15,"Depth behind ceiling plane"),"housing":choice("lacquer_cream",("lacquer_cream","metal_dark","brass"),"Exterior trim finish"),"lens":choice("glass_opal",("glass_opal","bulb_opal"),"Downlight diffuser")}
 md={"bbox_cm":{"min":[-7,-7,0],"max":[7,7,11],"size":[14,14,11]},"mount":"ceiling","role":"lighting","clearance_cm":{"above":14,"below":10},"support_surfaces":[],"description":"Recessed round ceiling spot with trim, light baffle, lens and clip proxies; installation/electrical ratings not verified."}
 register("ceiling_spot","single",single,p,md,[{"relation":"ceiling","description":"Ceiling cutout and external power require qualified installer; no live electrical connection."}],catalog_label_params=["diameter","depth","housing"])
