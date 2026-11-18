"""Single recessed circular ceiling downlight, shown as it is seen in the room: a low rounded
trim bezel against the ceiling, a shallow dark anti-glare cone and a large opal lens over the lamp.
The Form hangs below its origin (ceiling plane z=0, max z = 0); the can above the ceiling is not
modelled, `depth` only deepens the visible baffle recess."""
import math
from interior_engine.catalog.modeling import root,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items.lamp import lathe
from interior_engine.catalog.items._casework import set_dynamic

def _crisp(ob,deg=35):
 mod=ob.modifiers.new("crisp_edges","EDGE_SPLIT");mod.split_angle=math.radians(deg);return ob

def single(p):
 o=root("ceiling_spot_single");d=p["diameter"];depth=p["depth"];m=p["housing"];diff=p["lens"]
 # Ceiling at z=0, room below. T = how far the trim face sits under the ceiling.
 R=d/2;ri=d*.39;rl=d*.29;T=.7+depth*.07;a,b=1.0,.8
 # Trim bezel: flat room face, quarter-round outer edge, short wall up to the ceiling.
 arc=[(R-a+a*math.sin(t),-T+b-b*math.cos(t)) for t in (math.radians(15*k) for k in range(7))]
 _crisp(lathe(o,"mounting_bezel",[(ri,-T)]+arc+[(R,0),(ri,0),(ri,-T)],m,96))
 # Smooth dark anti-glare cone, its lip set 1.2 mm behind the trim face, rising to the lens.
 _crisp(lathe(o,"inner_dark_baffle",[(ri-.25,-T+.12),(ri+.3,-T+.12),(ri+.3,-.15),(rl,-.15),(rl,-.55),(ri-.25,-T+.12)],"metal_dark",96))
 # Opal lens seated in the cone throat with the warm lamp disc directly behind it.
 cylinder(o,"recessed_opal_lens",rl+.15,.3,(0,0,-.45),diff,64,.5)
 cylinder(o,"lamp_core",rl+.1,.22,(0,0,-.21),"bulb_opal",48,.4)
 # Closed back of the fixture, just under the ceiling plane.
 _crisp(lathe(o,"recess_can",[(0,-.17),(ri+.5,-.17),(ri+.5,-.02),(0,-.02)],m,64))
 set_dynamic(o,component_rules={"fixed_parts":["recess_can","mounting_bezel","recessed_opal_lens","inner_dark_baffle"],"material_slots":{"housing":"metal","lens":"opal","baffle":"dark_metal"},"anchor_rules":{"recess_depth_cm":depth,"electrical_certification":False}})
 return o
def install(register):
 p={"diameter":number("diameter",14,11,21,"Trim outer diameter"),"depth":number("depth",11,8,15,"Depth behind ceiling plane"),"housing":choice("lacquer_cream",("lacquer_cream","metal_dark","brass"),"Exterior trim finish"),"lens":choice("glass_opal",("glass_opal","bulb_opal"),"Downlight diffuser")}
 md={"bbox_cm":{"min":[-7,-7,-1.47],"max":[7,7,0],"size":[14,14,1.47]},"mount":"ceiling","role":"lighting","clearance_cm":{"above":14,"below":10},"support_surfaces":[],"description":"Recessed round ceiling spot with trim, light baffle, lens and clip proxies; installation/electrical ratings not verified."}
 register("ceiling_spot","single",single,p,md,[{"relation":"ceiling","description":"Ceiling cutout and external power require qualified installer; no live electrical connection."}],catalog_label_params=["diameter","depth","housing"])
