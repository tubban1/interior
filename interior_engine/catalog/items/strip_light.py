"""Linear cove LED rail as continuous nested extrusion with capped ends and mounting clips."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def cove(p):
 o=root("strip_light_cove");l=p["length"];w=p["channel_width"];h=p["height"];f=p["frame"]
 cube(o,"channel_back",(l,w,1.4),(0,0,.7),f,.7)
 for side,y in (("left",-w/2+.8),("right",w/2-.8)):
  cube(o,"side_wall_"+side,(l,1.6,h-1.4),(0,y,h/2+.7),f,.5)
 cube(o,"diffusing_cover",(l-1,w-4.2,.9),(0,0,h-.45),p["diffuser"],.3)
 cube(o,"led_strip_inside",(l-2,w-5,.6),(0,0,2.5),"bulb_opal",.2)
 for side,x in (("left",-l/2+.7),("right",l/2-.7)):
  cube(o,"seal_cap_"+side,(1.4,w,h),(x,0,h/2),f,.3)
 count=max(2,int(l/62)+1)
 for i in range(count):
  x=-l/2+18+(l-36)*i/(count-1)
  cube(o,"mounting_clip_%02d"%i,(4,w+2,2.0),(x,0,1),p["clips"],.5)
 set_dynamic(o,component_rules={"fixed_parts":["channel_back","diffusing_cover","led_strip_inside"],"stretch_zone":["channel_back","side_wall_left","side_wall_right","diffusing_cover"],"repeat_modules":["mounting_clip_%02d"%i for i in range(count)],"material_slots":{"rail":"metal","diffuser":"opal","clips":"metal"},"anchor_rules":{"concealed_power_supply_required":True}})
 return o
def install(register):
 p={"length":number("length",185,70,310,"Linear cove fixture length"),"channel_width":number("channel_width",6.5,5,10,"U profile outside width"),"height":number("height",3.5,3,5,"Cove profile depth"),"frame":choice("metal_dark",("metal_dark","stainless"),"Aluminium channel approximation"),"diffuser":choice("glass_opal",("glass_opal","bulb_opal"),"Translucent lens"),"clips":choice("stainless",("stainless","metal_dark"),"Separate installation clip finish")}
 md={"bbox_cm":{"min":[-92.5,-3.25,0],"max":[92.5,3.25,3.5],"size":[185,6.5,3.5]},"mount":"ceiling","role":"lighting","clearance_cm":{"above":8},"support_surfaces":[],"description":"Linear LED cove channel with real U profile, separate opal diffuser and repeated mounting clips; power and thermal calculations not certified."}
 register("strip_light","cove",cove,p,md,[{"relation":"ceiling","description":"Conceal in cove with power-supply and service access; never claim electrical approval."}],catalog_label_params=["length","frame","diffuser"])
