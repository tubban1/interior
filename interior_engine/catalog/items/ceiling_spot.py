"""Single recessed circular ceiling downlight: trim bezel, stepped baffle, recessed lens, ribbed
housing can and wire spring clips. The Form hangs below its origin (max z = 0); the room-facing
trim is the lowest face."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items.lamp import lathe
from interior_engine.catalog.items._casework import set_dynamic

def _crisp(ob,deg=35):
 mod=ob.modifiers.new("crisp_edges","EDGE_SPLIT");mod.split_angle=math.radians(deg);return ob

def single(p):
 o=root("ceiling_spot_single");d=p["diameter"];depth=p["depth"];m=p["housing"];diff=p["lens"]
 # Built with the trim face at z=0 and the can rising to z=depth, then dropped by depth at the end.
 R=d/2;ri=d*.40;rc=d*.43;rl=d*.27;zl=min(3.2,depth*.3);ztop=depth-1.0
 _crisp(lathe(o,"recess_can",[(rc-.35,.3),(rc,.3),(rc,ztop-.4),(rc-.4,ztop),(0,ztop),(0,ztop-.4),(rc-.35,ztop-.4),(rc-.35,.3)],m,64))
 _crisp(lathe(o,"mounting_bezel",[(ri,0),(R-.3,0),(R,.3),(R,.5),(ri,.5),(ri,0)],m,96))
 # Stepped anti-glare baffle: four dark rings narrowing up to the lens aperture.
 pts=[(ri-.05,.2),(ri+.25,.2),(ri+.25,zl+.3),(rl,zl+.3),(rl,zl)]
 for k in range(4):
  r1=rl+(ri-.05-rl)*(k+1)/4
  pts+=[(r1,zl-(zl-.2)*k/4),(r1,zl-(zl-.2)*(k+1)/4)]
 _crisp(lathe(o,"inner_dark_baffle",pts,"metal_dark",96))
 cylinder(o,"recessed_opal_lens",rl+.15,.4,(0,0,zl+.3),diff,64,.5)
 cylinder(o,"lamp_core",rl+.1,.7,(0,0,zl+.8),"bulb_opal",48,.4)
 for i in range(5):
  cylinder(o,"heat_sink_rib_%d"%i,rc+.3,.35,(0,0,depth*(.5+.08*i)),m,64,.8)
 cylinder(o,"driver_cap",rc*.5,1.4,(0,0,depth-.7),"metal_dark",48,1.2)
 z0=depth*.3;x0=rc+.45;x1=R-.12
 for side,s in (("left",-1),("right",1)):
  cube(o,"spring_clip_bracket_"+side,(.5,3.0,1.8),(s*(rc+.15),0,z0),"stainless",.6)
  c=cylinder(o,"spring_clip_coil_"+side,.45,2.6,(s*x0,0,z0),"stainless",24,.6);c.rotation_euler[0]=math.pi/2
  line(o,"spring_clip_"+side,[(s*x0,-1.1,z0),(s*x1,-1.25,z0+4.6),(s*x1,1.25,z0+4.6),(s*x0,1.1,z0)],1.0,"stainless")
 for c in o.children:c.location.z-=depth/100
 set_dynamic(o,component_rules={"fixed_parts":["recess_can","mounting_bezel","recessed_opal_lens","inner_dark_baffle"],"material_slots":{"housing":"metal","lens":"opal","baffle":"dark_metal"},"anchor_rules":{"recess_depth_cm":depth,"electrical_certification":False}})
 return o
def install(register):
 p={"diameter":number("diameter",14,11,21,"Trim outer diameter"),"depth":number("depth",11,8,15,"Depth behind ceiling plane"),"housing":choice("lacquer_cream",("lacquer_cream","metal_dark","brass"),"Exterior trim finish"),"lens":choice("glass_opal",("glass_opal","bulb_opal"),"Downlight diffuser")}
 md={"bbox_cm":{"min":[-7,-7,-11],"max":[7,7,0],"size":[14,14,11]},"mount":"ceiling","role":"lighting","clearance_cm":{"above":14,"below":10},"support_surfaces":[],"description":"Recessed round ceiling spot with trim, light baffle, lens and clip proxies; installation/electrical ratings not verified."}
 register("ceiling_spot","single",single,p,md,[{"relation":"ceiling","description":"Ceiling cutout and external power require qualified installer; no live electrical connection."}],catalog_label_params=["diameter","depth","housing"])
