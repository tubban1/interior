"""Built-in breakfast nook: L-shaped booth and separate rectangular pedestal table."""
from interior_engine.catalog.modeling import root,cube,soft,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def fixed(p):
 o=root("breakfast_nook_fixed");w=p["width"];d=p["depth"];h=p["seat_height"];wood=p["wood"];fabric=p["fabric"]
 # 2026-11-13 Claude P1 (Mac QA: declared 225x165 footprint measured 205.3x152.0):
 # the L booth now runs wall-to-wall so its outer faces define the declared footprint
 # exactly: long run spans the full width against the back wall (+y), the return spans
 # the remaining depth against the side wall (-x). Section sizes are unchanged.
 seat_d=39;back_t=12;kick=8;kick_in=6
 back_y=d/2-seat_d/2;long_len=w
 # 2026-11-14 form QA r2: base is no longer one plain box -> recessed toe-kick plinth +
 # carcass + applied raised door panels on the room-facing fronts; cushions are split into
 # separate piped cushions; both backrests share one height and meet without a gap.
 cube(o,"long_banquette_plinth",(long_len,seat_d-kick_in,kick),(0,back_y+kick_in/2,kick/2),wood,1.5)
 cube(o,"long_banquette_storage",(long_len,seat_d,h-9-kick),(0,back_y,kick+(h-9-kick)/2),wood,2.5)
 end_x=-w/2+seat_d/2;ret_len=d-seat_d;ret_y=-d/2+ret_len/2
 cube(o,"corner_return_plinth",(seat_d-kick_in,ret_len,kick),(end_x-kick_in/2,ret_y,kick/2),wood,1.5)
 cube(o,"corner_return_storage",(seat_d,ret_len,h-9-kick),(end_x,ret_y,kick+(h-9-kick)/2),wood,2.5)
 ph=h-9-kick-8;pz=kick+(h-9-kick)/2
 run=w-seat_d;npl=max(2,round(run/62));pw=run/npl
 for i in range(npl):
  cx=-w/2+seat_d+pw*(i+.5)
  cube(o,"long_front_panel_%d"%i,(pw-6,.8,ph),(cx,d/2-seat_d-.4,pz),wood,1.2)
 npr=max(1,round(ret_len/62));pr=ret_len/npr
 for i in range(npr):
  cy=-d/2+pr*(i+.5)
  cube(o,"return_front_panel_%d"%i,(.8,pr-6,ph),(-w/2+seat_d+.4,cy,pz),wood,1.2)
 # Long run: separate seat + back cushions with 0.6 cm gaps and a fabric piping welt.
 run_x0=-w/2+seat_d;nl=max(2,round(run/70));cl=run/nl;gap=.6
 for i in range(nl):
  cx=run_x0+cl*(i+.5);nm="" if i==0 else "_%d"%i
  soft(o,"long_banquette_seat"+nm,(cl-gap,seat_d,9),(cx,back_y,h-4.5),fabric,2.2)
  soft(o,"long_banquette_back"+nm,(cl-gap,back_t,49),(cx,d/2-back_t/2,h+18),fabric,3.0)
  line(o,"long_seat_piping_%d"%i,[(cx-(cl-gap)/2+2,d/2-seat_d+.25,h-4.5),(cx+(cl-gap)/2-2,d/2-seat_d+.25,h-4.5)],3.5,fabric)
 # Corner square: one seat cushion and the long backrest continues into the corner.
 soft(o,"corner_square_seat",(seat_d-gap,seat_d,9),(end_x,back_y,h-4.5),fabric,2.2)
 soft(o,"corner_square_back",(seat_d,back_t,49),(end_x,d/2-back_t/2,h+18),fabric,3.0)
 nr=max(1,round(ret_len/70));cr=ret_len/nr
 for i in range(nr):
  cy=-d/2+cr*(i+.5);nm="" if i==0 else "_%d"%i
  soft(o,"corner_return_seat"+nm,(seat_d,cr-gap,9),(end_x,cy,h-4.5),fabric,2.4)
  line(o,"return_seat_piping_%d"%i,[(-w/2+seat_d-.25,cy-(cr-gap)/2+2,h-4.5),(-w/2+seat_d-.25,cy+(cr-gap)/2-2,h-4.5)],3.5,fabric)
 # Return backrest: same 49 cm height, runs from the front end right up to the long
 # backrest's front face (no notch at the corner).
 soft(o,"corner_return_back",(back_t,d-back_t,49),(-w/2+back_t/2,-back_t/2,h+18),fabric,2.7)
 tw=w*.48;td=d*.38;table_h=p["table_height"]
 x=w*.17;y=-d*.20
 cube(o,"dining_table_surface",(tw,td,3.5),(x,y,table_h-1.75),p["top"],2.0)
 cube(o,"table_pedestal",(12,14,table_h-4),(x,y,(table_h-4)/2),wood,2)
 cube(o,"table_spread_foot",(tw*.46,td*.35,3.5),(x,y,1.75),wood,1)
 set_dynamic(o,support_surfaces=[{"name":"table","kind":"table","surface_height_cm":table_h,"size_cm":[tw-6,td-6],"center_cm":[x,y,table_h],"max_load_kg":20},{"name":"booth_long","kind":"seat","surface_height_cm":h,"size_cm":[w-6,32],"center_cm":[0,back_y,h],"max_load_kg":170}],component_rules={"fixed_parts":["long_banquette_storage","corner_return_storage","long_banquette_plinth","corner_return_plinth","dining_table_surface"],"stretch_zone":["long_banquette_seat","corner_return_seat"],"material_slots":{"wood":"wood","upholstery":"fabric","tabletop":"wood_or_lacquer"}})
 return o
def install(register):
 p={"width":number("width",225,190,275,"Fixed corner breakfast setting footprint width"),"depth":number("depth",165,145,205,"Setting overall footprint depth"),"seat_height":number("seat_height",45,42,48,"Built-in booth seat surface"),"table_height":number("table_height",74,70,78,"Freestanding integrated table height"),"wood":choice("oak",("oak","walnut","lacquer_cream"),"Banquette structure"),"fabric":choice("linen_oat",("linen_oat","sofa_fabric","fabric_clay"),"Booth upholstery"),"top":choice("oak",("oak","walnut","lacquer_cream"),"Dining tabletop")}
 md={"bbox_cm":{"min":[-112.5,-82.5,0],"max":[112.5,82.5,87.5],"size":[225,165,87.5]},"mount":"floor","role":"dining","clearance_cm":{"front":95,"side":50},"support_surfaces":[],"description":"Integrated L corner dining banquette with distinct return cushions, backrests and separate pedestal breakfast table; not simply scaled bench geometry."}
 register("breakfast_nook","fixed",fixed,p,md,[{"relation":"against_wall","description":"Align booth along two orthogonal walls with clear walk-in access to table."}],catalog_label_params=["width","depth","fabric"])
