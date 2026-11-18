"""Floating hallway console: solid top over a closed drawer carcass with two inset drawers, brass
bar pulls, and two low steel wall brackets (wall plate, under-arm and diagonal strut)."""
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def floating(p):
 # 2026-11-17 repair r10: the carcass is now built from real panels directly under the top (no gap),
 # its back flush with the wall (y=+d/2) and its face 1 cm behind the top's front edge; the two
 # drawer fronts sit flush inside their openings with an even 0.3 cm reveal on every side and a
 # central divider, so the face is symmetric. Pulls are brass bars on standoffs. The brackets are
 # short wall-plate / under-arm / strut assemblies screwed under the carcass bottom, not leg-like slabs.
 o=root("hallway_console_floating");w=p["width"];d=p["depth"];h=p["mount_height"];m=p["top"];f=p["brackets"];fr=p["front"]
 T=3.4;CH=14.0;P=1.8;rv=.3
 cube(o,"slim_wall_console_top",(w,d,T),(0,0,h-T/2),m,2)
 X=w/2-2.0;yf=-d/2+1.0;yb=d/2;zt=h-T;zb=zt-CH;dep=yb-yf;yc=(yf+yb)/2
 cube(o,"drawers_carcass",(2*X-2*P,dep,P),(0,yc,zb+P/2),m,.8)          # carcass bottom
 for s in (-1,1):
  cube(o,"carcass_end_%d"%(s>0),(P,dep,CH),(s*(X-P/2),yc,zb+CH/2),m,.8)
 cube(o,"carcass_divider",(P,dep-1.2,CH-P),(0,yc-.6,zb+P+(CH-P)/2),m,.5)
 cube(o,"carcass_back",(2*X-2*P,1.2,CH-P),(0,yb-.6,zb+P+(CH-P)/2),m,.5)
 ow=X-P-P/2;oh=CH-P;zc=zb+P+oh/2           # opening width / height / centre height
 for i,s in enumerate((-1,1)):
  x=s*(P/2+ow/2)
  cube(o,"front_drawer_%d"%i,(ow-2*rv,P,oh-2*rv),(x,yf+P/2,zc),fr,1)
  cube(o,"drawer_box_%d"%i,(ow-2*rv-1,dep-P-2.5,oh-3),(x,yf+P+(dep-P-2.5)/2,zc),m,.5)
  py=yf-1.9;pz=zc+1.2;hw=min(9.0,ow*.16)
  line(o,"drawer_pull_%d"%i,[(x-hw,yf+.6,pz),(x-hw,py,pz),(x+hw,py,pz),(x+hw,yf+.6,pz)],6,"brass")
  # wall bracket under each end of the carcass
  xx=s*(X-16)
  cube(o,"wall_fix_plate_%d"%i,(4.5,.8,14),(xx,yb-.4,zb-7),f,.3)
  arm=yb-.8-(-d/2+9)
  cube(o,"bracket_under_arm_%d"%i,(4.5,arm,.8),(xx,yb-.8-arm/2,zb-.35),f,.3)
  line(o,"triangulated_wall_arm_%d"%i,[(xx,yb-.4,zb-12),(xx,-d/2+11,zb-.4)],9,f)
 set_dynamic(o,support_surfaces=[{"name":"console_top","kind":"shelf","surface_height_cm":h,"size_cm":[w-6,d-5],"center_cm":[0,0,h],"max_load_kg":0}],component_rules={"fixed_parts":["slim_wall_console_top","drawers_carcass"],"reposition_supports":["triangulated_wall_arm_0","triangulated_wall_arm_1"],"material_slots":{"console":"wood","drawers":"wood_or_lacquer","wall_brackets":"metal"},"anchor_rules":{"wall_anchor_engineering_required":True}})
 return o
def install(register):
 p={"width":number("width",136,105,180,"Wall console full width"),"depth":number("depth",32,25,40,"Slim projecting shelf depth"),"mount_height":number("mount_height",79,69,92,"Top of wall console above floor"),"top":choice("oak",("oak","walnut","lacquer_cream"),"Wall furniture wood"),"front":choice("lacquer_sage",("lacquer_sage","lacquer_cream","walnut"),"Drawer faceboards"),"brackets":choice("metal_dark",("metal_dark","brass","stainless"),"Hidden supporting steel")}
 md={"bbox_cm":{"min":[-68,-17.5,47.6],"max":[68,16,79],"size":[136,33.5,31.4]},"mount":"wall","role":"storage","clearance_cm":{"front":70,"below":65},"support_surfaces":[],"description":"Wall-mounted floating foyer console with two distinct drawer fronts, steel triangular brackets and supported stone/wood top; structural wall anchoring unverified."}
 register("hallway_console","floating",floating,p,md,[{"relation":"wall","description":"Secure using engineering-approved anchors at working height and clear open corridor."}],catalog_label_params=["width","mount_height","front"])
