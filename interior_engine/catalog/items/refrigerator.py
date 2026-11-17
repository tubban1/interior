"""Freestanding bottom-freezer fridge: door-matched cabinet wrap, thick radiused doors on dark
gaskets with real seams, hinge covers, stand-off bar handles and a louvred toe grille."""
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items.lamp import rod
def freestanding(p):
 o=root("refrigerator_freestanding");w=p["width"];d=p["depth"];h=p["height"];body=p["body"];door=p["door"];trim=p["trim"]
 # 2026-11-17 repair r4 (cream doors on a dark stainless box, dark band / separate top cap,
 # flat seamless doors with thin bar handles, invisible louvres, plain slab sides):
 # - the visible cabinet wrap (side panels and top) is finished like the doors, as on real
 #   colour-matched fridges; the `body` finish is the inner cabinet: front flange seen in the
 #   door seams, rear face and hinge covers;
 # - doors are 5 cm thick with an 8 mm edge radius, run up to 14 mm under the top, and sit on
 #   black gaskets with an 8 mm seam between fridge and freezer;
 # - vertical fridge bar and horizontal freezer-drawer bar on stand-offs; hinge covers;
 # - a dark toe grille recessed 3 cm with six proud louvre slats, on four levelling feet.
 cab=door;yf=-d/2;DT=5.0;yc0=yf+DT+.6;cd=d/2-yc0
 for s,nm in ((-1,"left"),(1,"right")):
  cube(o,"side_panel_"+nm,(2.0,cd,h-3.0),(s*(w/2-1),(yc0+d/2)/2,1.0+(h-3.0)/2),cab,2.0)
 cube(o,"top_panel",(w,cd,2.0),(0,(yc0+d/2)/2,h-1.0),cab,2.0)
 cube(o,"insulated_carcass",(w-4,cd-.1,h-3.0),(0,(yc0+d/2-.1)/2,1.0+(h-3.0)/2),body,1.0)
 for i,(x,y) in enumerate(((-w/2+4,yc0+4),(w/2-4,yc0+4),(-w/2+4,d/2-5),(w/2-4,d/2-5))):
  cylinder(o,"levelling_foot_%d"%i,1.6,1.1,(x,y,.55),"metal_dark",20,.3)
 cube(o,"lower_vent_plinth",(w-4.1,yc0+.1-(yf+3),8.7),(0,(yf+3+yc0+.1)/2,1.3+8.7/2),"metal_dark",.4)
 for i in range(6):
  cube(o,"vent_louvre_%d"%i,(w-8,.8,.6),(0,yf+2.75,2.5+i*1.35),trim,.2)
 Z0=10.5;Z1=h-1.4;S=Z1-Z0;fz=Z0+S*p["freezer_fraction"]
 for nm,za,zb in (("freezer",Z0,fz-.4),("fridge",fz+.4,Z1)):
  cube(o,nm+"_door",(w-.6,DT,zb-za),(0,yf+DT/2,(za+zb)/2),door,8)
  cube(o,nm+"_door_seal",(w-3,.8,zb-za-1.5),(0,yf+DT+.3,(za+zb)/2),"rubber_black",.3)
 yh=yf-4.0
 # Fridge: vertical bar near the free edge, low on the door.
 hx=w/2-6;za=fz+.4+6;Lf=min(.45*(Z1-fz),60.0);zb=za+Lf
 rod(o,"front_handle_fridge",(hx,yh,za),(hx,yh,zb),1.1,1.1,trim,24,.6)
 for i,z in enumerate((za+2.5,zb-2.5)):
  rod(o,"front_handle_fridge_post_%d"%i,(hx,yf+.3,z),(hx,yh,z),.8,.8,trim,16,.1)
 # Freezer drawer: horizontal bar under its top edge.
 hz=fz-.4-5.0;L=w*.6
 rod(o,"front_handle_freezer",(-L/2,yh,hz),(L/2,yh,hz),1.1,1.1,trim,24,.6)
 for i,x in enumerate((-L/2+2.5,L/2-2.5)):
  rod(o,"front_handle_freezer_post_%d"%i,(x,yf+.3,hz),(x,yh,hz),.8,.8,trim,16,.1)
 # Hinge covers on the left (top, middle, bottom).
 for nm,za_,zb_ in (("top",Z1,Z1+1.0),("middle",fz-.4,fz+.4),("bottom",Z0-1.0,Z0)):
  cube(o,"hinge_cover_"+nm,(5,yc0+.2-(yf+.6),zb_-za_),(-w/2+3.5,(yf+.6+yc0+.2)/2,(za_+zb_)/2),body,.3)
 set_dynamic(o,component_rules={"fixed_parts":["insulated_carcass","freezer_door","fridge_door"],"repeat_modules":["vent_louvre_%d"%i for i in range(6)],"material_slots":{"carcass":"metal","doors":"metal_or_lacquer","handles":"metal"},"anchor_rules":{"coolant_electrical_rating_unverified":True}})
 return o
def install(register):
 p={"width":number("width",65,56,80,"Full refrigerator width"),"depth":number("depth",66,59,76,"Appliance body depth"),"height":number("height",180,160,205,"Standing height"),"freezer_fraction":{"type":"number","default":.28,"minimum":.22,"maximum":.40,"description":"Freezer compartment share of visible body height","unit":"unitless"},"body":choice("stainless",("stainless","lacquer_cream","metal_dark"),"Insulated housing proxy"),"door":choice("lacquer_cream",("lacquer_cream","stainless","metal_dark"),"Door front material"),"trim":choice("stainless",("stainless","metal_dark"),"Handles and ventilation")}
 md={"bbox_cm":{"min":[-32.5,-38.1,0],"max":[32.5,33,180],"size":[65,71.1,180]},"mount":"floor","role":"appliances","clearance_cm":{"front":95,"behind":15,"side":8},"support_surfaces":[],"description":"Standalone double-zone refrigerator with distinct upper and freezer doors, seals, handles and toe ventilation. Cooling functions not simulated."}
 register("refrigerator","freestanding",freestanding,p,md,[{"relation":"floor","description":"Maintain rear ventilation and front door access; no actual refrigerant or power specification."}],catalog_label_params=["width","height","door"])
