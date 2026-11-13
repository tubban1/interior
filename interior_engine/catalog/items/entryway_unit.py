"""Combined wall wardrobe with physical hooks and shoe-seating bench in one coherent entry unit."""
from interior_engine.catalog.modeling import root,cube,soft,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def bench_hooks(p):
 o=root("entryway_unit_bench_hooks");w=p["width"];d=p["depth"];h=p["height"];m=p["wood"];cloth=p["seat"]
 cube(o,"vertical_hook_wall",(w-8,3.3,h-51),(0,d/2-2,(h+51)/2),m,1.5)
 for side,x in (("left",-w/2+4),("right",w/2-4)):
  cube(o,"wardrobe_upright_"+side,(7,d-2,h),(x,0,h/2),m,2)
 cube(o,"bench_base",(w-7,d-7,37),(0,0,18.5),m,1.5)
 soft(o,"bench_top_pad",(w-7,d-7,7),(0,0,41.5),cloth,2.5)
 for i in range(p["hooks"]):
  x=-w/2+15+i*(w-30)/(p["hooks"]-1)
  line(o,"real_coat_hook_%02d"%i,[(x,d/2-4,h-29),(x,d/2-13,h-26),(x,d/2-14,h-21)],11,p["hardware"])
 for i in range(3):
  y=-d/2+7+i*(d-14)/2
  cube(o,"open_shoe_slats_%d"%i,(w-16,2.5,1.6),(0,y,10),m,.6)
 cube(o,"top_hat_shelf",(w-7,d*.50,2.9),(0,d*.18,h-2.1),m,1)
 set_dynamic(o,support_surfaces=[{"name":"seat","kind":"seat","surface_height_cm":45,"size_cm":[w-12,d-12],"center_cm":[0,0,45],"max_load_kg":140}],component_rules={"fixed_parts":["vertical_hook_wall","bench_base","bench_top_pad","top_hat_shelf"],"repeat_modules":["real_coat_hook_%02d"%i for i in range(p["hooks"])],"material_slots":{"carcass":"wood","seat":"fabric","hooks":"metal"},"anchor_rules":{"wall_anchoring_required":True}})
 return o
def install(register):
 p={"width":number("width",139,110,180,"Integrated entrance furniture span"),"depth":number("depth",44,38,53,"Bench and wall depth"),"height":number("height",196,173,225,"Full vertical coat board height"),"hooks":{"type":"integer","default":5,"minimum":4,"maximum":7,"description":"Actually modeled fixed coat hooks","unit":"count"},"wood":choice("oak",("oak","walnut","lacquer_cream"),"Structural wood"),"seat":choice("linen_oat",("linen_oat","sofa_fabric","fabric_clay"),"Bench upholstery"),"hardware":choice("brass",("brass","metal_dark"),"Hook metal")}
 md={"bbox_cm":{"min":[-69.5,-22,0],"max":[69.5,22,196],"size":[139,44,196]},"mount":"floor","role":"storage","clearance_cm":{"front":65,"side":15},"support_surfaces":[],"description":"Real tall integrated entry wardrobe with multiple coat hooks, independent shoe bench and upper shelf; wall tipping fixings required."}
 register("entryway_unit","bench_hooks",bench_hooks,p,md,[{"relation":"against_wall","description":"Flush against hallway wall with front access to shoes and coat hooks."}],catalog_label_params=["width","hooks","wood"])
