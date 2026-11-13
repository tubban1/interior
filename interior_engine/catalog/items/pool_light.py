"""Recessed underwater pool light facade with actual bezel, lens and radial clamp screws."""
import math
from interior_engine.catalog.modeling import root,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def recessed(p):
 o=root("pool_light_recessed");d=p["diameter"];dep=p["depth"];body=p["housing"];lens=p["lens"]
 cylinder(o,"recess_shell",d*.42,dep-1,(0,0,(dep+1)/2),body,64,1)
 cylinder(o,"circular_face_bezel",d*.5,2,(0,0,1),body,64,.8)
 cylinder(o,"inner_gasket_ring",d*.40,.5,(0,0,.2),"metal_dark",64,.2)
 cylinder(o,"watertight_lens_proxy",d*.36,.7,(0,0,.52),lens,64,.25)
 cylinder(o,"optic_body",d*.30,3.8,(0,0,3.8),"bulb_opal",64,.4)
 for i in range(6):
  theta=math.tau*i/6
  x=d*.46*math.cos(theta);y=d*.46*math.sin(theta)
  cylinder(o,"radial_fastener_%d"%i,.75,.4,(x,y,.42),"stainless",20,.2)
 set_dynamic(o,component_rules={"fixed_parts":["recess_shell","circular_face_bezel","watertight_lens_proxy"],"repeat_modules":["radial_fastener_%d"%i for i in range(6)],"material_slots":{"housing":"metal","lens":"glass","gasket":"dark_metal"},"anchor_rules":{"underwater_IP_certification":False,"electrical_code_review_required":True}})
 return o
def install(register):
 p={"diameter":number("diameter",22,17,31,"External underwater lamp diameter"),"depth":number("depth",12,9,18,"Pool-wall can depth"),"housing":choice("stainless",("stainless","metal_dark","brass"),"Pool lamp metal"),"lens":choice("glass_opal",("glass_opal","glass"),"Underwater lens approximation")}
 md={"bbox_cm":{"min":[-11,-11,0],"max":[11,11,12],"size":[22,22,12]},"mount":"wall","role":"lighting","clearance_cm":{"behind":18},"support_surfaces":[],"description":"Pool recessed light with bezel gasket, real glass lens shell and six fixing screws; not a functional certified underwater electrical product."}
 register("pool_light","recessed",recessed,p,md,[{"relation":"wall","description":"Do not use as engineering cutout or electrical product without pool-specific code and watertight qualification."}],catalog_label_params=["diameter","depth","lens"])
