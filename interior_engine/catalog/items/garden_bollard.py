"""Outdoor short path bollard: weighted contact plate, hollow diffuser, cap and separate guard ribs."""
from interior_engine.catalog.modeling import root,cylinder,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def short(p):
 o=root("garden_bollard_short");h=p["height"];d=p["diameter"];metal=p["housing"];lens=p["diffuser"]
 cylinder(o,"ground_foot",d*.66,2.1,(0,0,1.05),metal,48,1)
 cylinder(o,"upright_housing",d*.40,h-15.5,(0,0,(h-15.5)/2+2),metal,48,1.3)
 cylinder(o,"diffuser_shell",d*.34,10,(0,0,h-9.5),lens,48,.5)
 for j in range(3):
  z=h-14.7+4*j
  cylinder(o,"shield_ring_%d"%j,d*.46,1.0,(0,0,z),metal,48,.4)
 cylinder(o,"cutoff_top_cap",d*.58,3.0,(0,0,h-1.5),metal,48,1.5)
 cylinder(o,"underside_light_surface",d*.30,.6,(0,0,h-3.5),"bulb_opal",48,.2)
 set_dynamic(o,component_rules={"fixed_parts":["ground_foot","upright_housing","diffuser_shell","cutoff_top_cap"],"repeat_modules":["shield_ring_%d"%j for j in range(3)],"material_slots":{"housing":"metal","diffuser":"opal_glass","light_surface":"opal"},"anchor_rules":{"floor_contact":[0,0,0],"external_electrical_rating_unverified":True}})
 return o
def install(register):
 p={"height":number("height",63,45,88,"Bollard total exposed height"),"diameter":number("diameter",14,12,19,"Lantern housing outside diameter"),"housing":choice("metal_dark",("metal_dark","brass","stainless"),"Weather finish approximation"),"diffuser":choice("glass_opal",("glass_opal","ceramic"),"Light-scattering panel")}
 md={"bbox_cm":{"min":[-9,-9,0],"max":[9,9,63],"size":[18,18,63]},"mount":"floor","role":"lighting","clearance_cm":{"perimeter":15},"support_surfaces":[],"description":"Short outdoor pathway bollard with stable plate, obscured opal diffuser and cutoff top; no IP rating or electrical compliance asserted."}
 register("garden_bollard","short",short,p,md,[{"relation":"floor","description":"Fix on appropriate exterior footing, separate electrician-rated installation needed."}],catalog_label_params=["height","diameter","housing"])
