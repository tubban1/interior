"""Built-in breakfast nook: L-shaped booth and separate rectangular pedestal table."""
from interior_engine.catalog.modeling import root,cube,soft
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def fixed(p):
 o=root("breakfast_nook_fixed");w=p["width"];d=p["depth"];h=p["seat_height"];wood=p["wood"];fabric=p["fabric"]
 # 2026-11-13 Claude P1 (Mac QA: declared 225x165 footprint measured 205.3x152.0):
 # the L booth now runs wall-to-wall so its outer faces define the declared footprint
 # exactly: long run spans the full width against the back wall (+y), the return spans
 # the remaining depth against the side wall (-x). Section sizes are unchanged.
 seat_d=39;back_t=12
 back_y=d/2-seat_d/2;long_len=w
 cube(o,"long_banquette_storage",(long_len,seat_d,h-9),(0,back_y,(h-9)/2),wood,2.5)
 soft(o,"long_banquette_seat",(long_len-1,seat_d,9),(0,back_y,h-4.5),fabric,2.2)
 soft(o,"long_banquette_back",(long_len-1,back_t,49),(0,d/2-back_t/2,h+18),fabric,3.0)
 end_x=-w/2+seat_d/2;ret_len=d-seat_d;ret_y=-d/2+ret_len/2
 cube(o,"corner_return_storage",(seat_d,ret_len,h-9),(end_x,ret_y,(h-9)/2),wood,2.5)
 soft(o,"corner_return_seat",(seat_d,ret_len-1,9),(end_x,ret_y-.5,h-4.5),fabric,2.4)
 soft(o,"corner_return_back",(back_t,d-back_t-1,42),(-w/2+back_t/2,-back_t/2-.5,h+17),fabric,2.7)
 tw=w*.48;td=d*.38;table_h=p["table_height"]
 x=w*.17;y=-d*.20
 cube(o,"dining_table_surface",(tw,td,3.5),(x,y,table_h-1.75),p["top"],2.0)
 cube(o,"table_pedestal",(12,14,table_h-4),(x,y,(table_h-4)/2),wood,2)
 cube(o,"table_spread_foot",(tw*.46,td*.35,3.5),(x,y,1.75),wood,1)
 set_dynamic(o,support_surfaces=[{"name":"table","kind":"table","surface_height_cm":table_h,"size_cm":[tw-6,td-6],"center_cm":[x,y,table_h],"max_load_kg":20},{"name":"booth_long","kind":"seat","surface_height_cm":h,"size_cm":[w-6,32],"center_cm":[0,back_y,h],"max_load_kg":170}],component_rules={"fixed_parts":["long_banquette_storage","corner_return_storage","dining_table_surface"],"stretch_zone":["long_banquette_seat","corner_return_seat"],"material_slots":{"wood":"wood","upholstery":"fabric","tabletop":"wood_or_lacquer"}})
 return o
def install(register):
 p={"width":number("width",225,190,275,"Fixed corner breakfast setting footprint width"),"depth":number("depth",165,145,205,"Setting overall footprint depth"),"seat_height":number("seat_height",45,42,48,"Built-in booth seat surface"),"table_height":number("table_height",74,70,78,"Freestanding integrated table height"),"wood":choice("oak",("oak","walnut","lacquer_cream"),"Banquette structure"),"fabric":choice("linen_oat",("linen_oat","sofa_fabric","fabric_clay"),"Booth upholstery"),"top":choice("oak",("oak","walnut","lacquer_cream"),"Dining tabletop")}
 md={"bbox_cm":{"min":[-112.5,-82.5,0],"max":[112.5,82.5,87.5],"size":[225,165,87.5]},"mount":"floor","role":"dining","clearance_cm":{"front":95,"side":50},"support_surfaces":[],"description":"Integrated L corner dining banquette with distinct return cushions, backrests and separate pedestal breakfast table; not simply scaled bench geometry."}
 register("breakfast_nook","fixed",fixed,p,md,[{"relation":"against_wall","description":"Align booth along two orthogonal walls with clear walk-in access to table."}],catalog_label_params=["width","depth","fabric"])
