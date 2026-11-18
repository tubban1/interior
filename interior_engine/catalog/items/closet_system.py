"""Modular exposed closet: two floor uprights, top shelves, real rail and drawer base."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items.lamp import rod
from interior_engine.catalog.items._casework import set_dynamic
def rail_shelf(p):
 o=root("closet_system_rail_shelf");w=p["width"];d=p["depth"];h=p["height"];m=p["body"];metal=p["rail"];ns=p["shelves"]
 # 2026-11-17 r6 review: uprights now stop under a full-size top board (no stubs above it), the
 # shelves are spaced ~30 cm and fitted tight between the uprights, the 3 cm hanging rail sits
 # 5 cm clear below the lowest shelf in end sockets with a centre hanger, the base is a 27 cm
 # drawer on a plinth with a full-width bar pull and a shoe-cubby row above it, and the back is
 # a recessed panel on three wall cleats. The stray "mount hole" dots are removed.
 T=3.0;iw=w-8                                   # board thickness, clear width between uprights
 yb=d/2-2.2                                     # front face of the recessed back panel
 for x,n in ((-w/2+2,"left"),(w/2-2,"right")):
  cube(o,"upright_end_"+n,(4,d,h-T),(x,0,(h-T)/2),m,1)
 cube(o,"rear_stabiliser",(iw+.2,1.2,h-T-5.8),(0,yb+.6,(h-T+6)/2),m,.6)
 for i,z in enumerate((h-T-9,h*.5,24)):
  cube(o,"wall_cleat_%d"%i,(iw+.2,1.15,8),(0,d/2-.575,z),m,.6)
 # shelves: index 0 is the top board capping the uprights
 step=min(30.0,(h-T/2-152)/(ns-1))
 zc=[h-T/2-i*step for i in range(ns)]
 cube(o,"open_folded_shelf_0",(w,d,T),(0,0,zc[0]),p["shelf"],1.5)
 for i in range(1,ns):
  cube(o,"open_folded_shelf_%d"%i,(iw+.2,d-5.1,T),(0,.45,zc[i]),p["shelf"],1.5)
 # hanging rail in end sockets, 5 cm clear under the lowest shelf, with a centre hanger
 zr=zc[-1]-T/2-6.5;yr=-d*.04
 line(o,"clothing_hanging_bar",[(-iw/2-.1,yr,zr),(iw/2+.1,yr,zr)],15,metal)
 for s,n in ((-1,"left"),(1,"right")):
  c=cylinder(o,"rail_socket_"+n,2.7,1.2,(s*(iw/2-.5),yr,zr),metal,32,1.5);c.rotation_euler[1]=math.pi/2
 cube(o,"rail_centre_hanger",(1.4,2.4,7.2),(0,yr,zr+3.5),metal,1)
 # base: recessed plinth, drawer with a set-back front, deck, shoe-cubby row
 yF=-d/2+3.2                                    # drawer front face (pull stays inside the depth)
 cube(o,"base_plinth",(iw+.2,d-9,6),(0,1.5,3),m,1)
 cube(o,"drawer_box",(iw-1.4,yb+.1-(yF+1.8),27.7),(0,(yb+.1+yF+1.8)/2,19.75),m,.5)
 cube(o,"bottom_shoe_drawer",(iw-.6,2,26.4),(0,yF+1,19.8),m,1.6)
 cube(o,"drawer_deck",(iw+.2,yb+.1-(yF-.2),2.5),(0,(yb+.1+yF-.2)/2,34.75),m,1)
 L=w*.3;zp=27.0;stand=2.2
 rod(o,"lower_pull",(-L/2,yF-stand,zp),(L/2,yF-stand,zp),.6,.6,metal,20,.35)
 for i,x in enumerate((-L/2+1.6,L/2-1.6)):
  rod(o,"lower_pull_post_%d"%i,(x,yF+.2,zp),(x,yF-stand,zp),.42,.42,metal,16,.1)
  rod(o,"lower_pull_rosette_%d"%i,(x,yF+.05,zp),(x,yF-.18,zp),.85,.72,metal,20,.08)
 yc0=-d/2+7.9                                   # shoe cubby front edge
 for i in range(5):
  x=-iw/2+(i+1)*iw/6
  cube(o,"shoe_slot_divider_%d"%i,(1.5,yb-yc0-.4,14.2),(x,(yb+yc0)/2+.2,43.0),p["shelf"],.8)
 cube(o,"shoe_cubby_top",(iw+.2,yb+.1-yc0,2),(0,(yb+.1+yc0)/2,51),p["shelf"],1)
 zs=zc[1]+T/2
 set_dynamic(o,support_surfaces=[{"name":"folded_shelves","kind":"shelf","surface_height_cm":zs,"size_cm":[iw,d-5.2],"center_cm":[0,.45,zs],"max_load_kg":18}],component_rules={"fixed_parts":["upright_end_left","upright_end_right","clothing_hanging_bar"],"repeat_modules":["open_folded_shelf_%d"%i for i in range(ns)],"material_slots":{"case":"wood_or_lacquer","shelves":"wood","hanging_rail":"metal"},"anchor_rules":{"anti_tip_wall_anchors_required":True}})
 return o
def install(register):
 p={"width":number("width",145,115,200,"Clothes rail bay full width"),"depth":number("depth",55,48,70,"Wardrobe system depth"),"height":number("height",219,190,248,"Open closet panel height"),"shelves":{"type":"integer","default":3,"minimum":2,"maximum":4,"description":"True upper shelves in clothing bay","unit":"count"},"body":choice("lacquer_cream",("lacquer_cream","oak","walnut"),"Open wardrobe framework"),"shelf":choice("oak",("oak","walnut","lacquer_sage"),"Independent storage boards"),"rail":choice("brass",("brass","stainless","metal_dark"),"Continuous clothing hanger rod")}
 md={"bbox_cm":{"min":[-72.5,-27.5,0],"max":[72.5,27.5,219],"size":[145,55,219]},"mount":"floor","role":"storage","clearance_cm":{"front":95,"behind":8},"support_surfaces":[],"description":"Exposed clothing wardrobe bay with real clothes rail, folded shelves, ventilated open front and separate shoe-drawer storage. Wall bracing required."}
 register("closet_system","rail_shelf",rail_shelf,p,md,[{"relation":"against_wall","description":"Fix tall wardrobe uprights against wall with user-accessible clothes hanging front."}],catalog_label_params=["width","height","shelves"])
