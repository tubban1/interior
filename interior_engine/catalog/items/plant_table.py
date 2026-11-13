"""Round indoor plant stand: moisture lip, open shelving and three fixed-section legs."""
import math
from interior_engine.catalog.modeling import root,cylinder,line,tapered_leg
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def round(p):
 o=root("plant_table_round");d=p["diameter"];h=p["height"];mat=p["wood"];rim=p["rim"]
 cylinder(o,"upper_platter",d/2,3.2,(0,0,h-1.6),mat,64,2)
 radius=d/2-1.2
 line(o,"spill_guard_lip",[(radius*math.cos(t*2*math.pi/96),radius*math.sin(t*2*math.pi/96),h+.4) for t in range(97)],5,rim)
 # Drip saucer inside the lip says "plant goes here" and stays within the old height bound.
 cylinder(o,"plant_drip_saucer",d*.21,1.2,(0,0,h+.3),"terracotta",48,1.5)
 leg_r=d/2-6;zs=h*.34
 # Lower shelf reaches the legs (leg axes sit 0.5 cm inside its rim) and each leg gets a collar,
 # so the shelf is carried by the legs instead of tiny stubs.
 cylinder(o,"lower_pot_shelf",leg_r-.5,2.3,(0,0,zs),mat,64,1.2)
 for i in range(3):
  a=i*math.tau/3
  x=leg_r*math.cos(a);y=leg_r*math.sin(a)
  tapered_leg(o,"turned_leg_%d"%i,4.4,2.7,h-4,(x,y,(h-4)/2),mat,12)
  cylinder(o,"shelf_collar_%d"%i,2.7,3.4,(x,y,zs),mat,24,1)
 set_dynamic(o,support_surfaces=[{"name":"plant_tray","kind":"shelf","surface_height_cm":h,"size_cm":[d-4,d-4],"center_cm":[0,0,h],"max_load_kg":12},{"name":"lower_pot_shelf","kind":"shelf","surface_height_cm":zs+1.15,"size_cm":[2*(leg_r-.5),2*(leg_r-.5)],"center_cm":[0,0,zs+1.15],"max_load_kg":8}],component_rules={"fixed_parts":["turned_leg_0","turned_leg_1","turned_leg_2"],"stretch_zone":["upper_platter","lower_pot_shelf"],"material_slots":{"platform":"wood","guard":"metal_or_wood","saucer":"terracotta"}})
 return o
def install(register):
 p={"diameter":number("diameter",52,42,66,"Round outer diameter"),"height":number("height",67,54,80,"Plant tray height"),"wood":choice("oak",("oak","walnut","dark_wood"),"Shelving and leg wood"),"rim":choice("brass",("brass","metal_dark","walnut"),"Water-spill rim material")}
 md={"bbox_cm":{"min":[-26,-26,0],"max":[26,26,67],"size":[52,52,67]},"mount":"floor","role":"decor","clearance_cm":{"perimeter":20},"support_surfaces":[],"description":"Two-tier round plant stand with real guard lip, drip saucer, leg-collared lower shelf and three fixed-section legs. Moisture protection must be verified."}
 register("plant_table","round",round,p,md,[{"relation":"floor","description":"Keep plant stand on dry level floor and avoid blocking sunlight or access."}],catalog_label_params=["diameter","height","wood"])
