"""Camping cot: elevated tensioned fabric sling on genuine folding X-frame supports."""
from interior_engine.catalog.modeling import root,line,soft,cylinder,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def camp(p):
 o=root("cot_camp");l=p["length"];w=p["width"];h=p["height"];m=p["metal"];fabric=p["fabric"]
 for side,s in (("left",-1),("right",1)):
  line(o,"side_pole_"+side,[(s*(w/2-3),-l/2+4,h),(s*(w/2-3),l/2-4,h)],18,m)
 soft(o,"raised_fabric_sling",(w-7,l-8,5),(0,0,h-2.5),fabric,2)
 for i,y in enumerate((-l*.36,0,l*.36)):
  for s,side in ((-1,"left"),(1,"right")):
   x=s*(w/2-5)
   line(o,"x_support_%d_%s"%(i,side),[(x,y-9,2),(x*.20,y+9,h-5)],17,m)
   line(o,"x_brace_%d_%s"%(i,side),[(x,y+9,2),(x*.20,y-9,h-5)],17,m)
   cylinder(o,"pivot_pin_%d_%s"%(i,side),1.8,3,(x*.6,y,h*.5),"stainless",20,.3)
 for x,name in ((-w/2+3,"left"),(w/2-3,"right")):
  cube(o,"ground_guard_"+name,(3,l-12,2),(x,0,1),m,.7)
 set_dynamic(o,support_surfaces=[{"name":"sleeping_sling","kind":"bed","surface_height_cm":h,"size_cm":[w-10,l-12],"center_cm":[0,0,h],"max_load_kg":100}],component_rules={"fixed_parts":["raised_fabric_sling"],"repeat_modules":["x_support_%d_left"%i for i in range(3)]+["x_support_%d_right"%i for i in range(3)],"material_slots":{"sling":"fabric","frame":"metal"},"anchor_rules":{"folding_and_load_rating_unverified":True}})
 return o
def install(register):
 p={"length":number("length",193,180,205,"Camp sleeping surface length"),"width":number("width",70,64,86,"Sling width"),"height":number("height",45,37,54,"Elevated sleeping height"),"metal":choice("metal_dark",("metal_dark","stainless"),"Folding aluminium frame proxy"),"fabric":choice("sofa_fabric",("sofa_fabric","linen_oat","fabric_ink"),"Tensioned fabric")}
 md={"bbox_cm":{"min":[-35,-96.5,0],"max":[35,96.5,45],"size":[70,193,45]},"mount":"floor","role":"sleeping","clearance_cm":{"perimeter":45},"support_surfaces":[],"description":"Raised camp cot with real continuous fabric surface, longitudinal poles and three X-frame folding supports. Structural safety unverified."}
 register("cot","camp",camp,p,md,[{"relation":"floor","description":"Use on firm ground and preserve full-height unfolding clearance."}],catalog_label_params=["length","width","metal"])
