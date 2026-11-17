"""Freestanding dishwasher: full-height side panels and worktop lid, inset door and control banner
with real reveals, recessed toe kick, bar handle and a flush control panel."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items.lamp import rod
def freestanding(p):
 o=root("dishwasher_freestanding");w=p["width"];d=p["depth"];h=p["height"];body=p["body"]
 # 2026-11-17 repair r4 (door + banner a detached plate 3 cm proud of the carcass, no seam,
 # barely visible handle, narrow disconnected black plinth block, floating white pills):
 # the side panels run floor to lid and to the front plane; door and control banner sit
 # BETWEEN them, flush with their front edges, with 3 mm reveals (sides, door/banner seam,
 # banner/lid); the toe kick is recessed 4 cm between the sides; a bar handle on stand-offs;
 # a black glass display and round push buttons set into the banner.
 st=1.2;zp=9.0;LT=2.2;g=.3;yf=-d/2
 for s,nm in ((-1,"left"),(1,"right")):
  cube(o,"side_panel_"+nm,(st,d,h-LT),(s*(w/2-st/2),0,(h-LT)/2),body,1.2)
 cube(o,"worktop_lid",(w+.4,d,LT),(0,-.6,h-LT/2),body,1.5)
 # Sealed tub between the sides (its front shows through the reveals).
 cube(o,"sealed_carcass",(w-2*st,d-4.5,h-LT-zp),(0,yf+4+(d-4.5)/2,(zp+h-LT)/2),body,.8)
 cube(o,"black_recessed_toe",(w-2*st-.1,1.5,zp+.3-.5),(0,yf+4.2+.75,.5+(zp+.3-.5)/2),"metal_dark",.4)
 xo=w/2-st-g;zb1=h-LT-g;zb0=zb1-10.0;zd1=zb0-g;zd0=zp+g;T=4.1
 cube(o,"front_hinged_door",(2*xo,T,zd1-zd0),(0,yf+T/2,(zd0+zd1)/2),p["front"],1.5)
 cube(o,"control_banner",(2*xo,T,zb1-zb0),(0,yf+T/2,(zb0+zb1)/2),p["control"],1.2)
 zc=(zb0+zb1)/2
 cube(o,"display_window",(w*.2,.3,3.6),(-w*.2,yf-.05,zc),"glass_ceramic_black",.4)
 for j in range(5):
  x=w*.03+j*w*.085
  rod(o,"program_indicator_%d"%j,(x,yf+.1,zc),(x,yf-.45,zc),.75,.75,"stainless",20,.12)
 L=w*.62;yh=yf-3.0;hz=zd1-5.0
 rod(o,"integral_door_handle",(-L/2,yh,hz),(L/2,yh,hz),.9,.9,"stainless",24,.5)
 for i,x in enumerate((-L/2+2,L/2-2)):
  rod(o,"door_handle_post_%d"%i,(x,yf+.3,hz),(x,yh,hz),.65,.65,"stainless",16,.1)
 set_dynamic(o,component_rules={"fixed_parts":["sealed_carcass","front_hinged_door","control_banner"],"repeat_modules":["program_indicator_%d"%j for j in range(5)],"material_slots":{"carcass":"metal","door":"metal_or_lacquer","controls":"metal"},"anchor_rules":{"electrical_plumbing_certification":False}})
 return o
def install(register):
 p={"width":number("width",60,45,65,"Appliance outside width"),"depth":number("depth",60,55,69,"Freestanding washer depth"),"height":number("height",85,80,91,"Standard workingtop height"),"body":choice("stainless",("stainless","metal_dark","lacquer_cream"),"Carcass"),"front":choice("stainless",("stainless","lacquer_cream","metal_dark"),"Door front"),"control":choice("metal_dark",("metal_dark","stainless"),"Control panel strip")}
 md={"bbox_cm":{"min":[-30.2,-33.9,0],"max":[30.2,30,85],"size":[60.4,63.9,85]},"mount":"floor","role":"appliances","clearance_cm":{"front":85,"behind":10},"support_surfaces":[],"description":"Freestanding dishwasher with actual door panel, control strip and vented kick plate. Plumbing and electrical systems illustrative only."}
 register("dishwasher","freestanding",freestanding,p,md,[{"relation":"floor","description":"Keep front door swing and hose/access gap; no real plumbing connections."}],catalog_label_params=["width","height","front"])
