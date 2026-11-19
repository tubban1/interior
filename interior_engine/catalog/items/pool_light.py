"""Recessed underwater pool light facade with actual bezel, lens and radial clamp screws.

Wall-mount convention (as step_light / mirror): the pool-wall plane is y=0. Only the spun
faceplate, gasket, retaining rim, domed lens and screws stand proud toward -Y (2.5 cm); the
niche can runs back into the wall toward +Y. The lamp axis is horizontal and the face is
centred at z=diameter/2, so the item spans z 0..diameter.
"""
import math
import bpy
from interior_engine.catalog.modeling import root,cylinder,cube,attach
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items.lamp import lathe
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.materials.pbr import create

FRONT=2.5  # cm the lens dome stands proud of the wall plane


def _lathe_y(o,part,profile,mat,zc,seg=96):
    """Closed (r,a) profile revolved about the lamp axis; a = world y."""
    ob=lathe(o,part,profile,mat,seg)
    ob.rotation_euler[0]=-math.pi/2;ob.location=(0,0,zc/100)
    return ob


def _ycyl(o,part,r,length,x,a,z,mat,seg=48,bev=.4):
    c=cylinder(o,part,r,length,(x,a,z),mat,seg,bev)
    c.rotation_euler[0]=-math.pi/2
    return c


def _torus_y(o,part,major,minor,a,zc,mat,seg=96):
    """Manifold torus (gasket / rim / bead) in a plane facing the viewer, axis along +Y."""
    bpy.ops.mesh.primitive_torus_add(major_radius=major/100,minor_radius=minor/100,
                                     major_segments=seg,minor_segments=16,location=(0,a/100,zc/100))
    t=attach(bpy.context.object,o,part)
    t.rotation_euler[0]=-math.pi/2
    t.data.materials.append(create(mat))
    for f in t.data.polygons:f.use_smooth=True
    return t


def recessed(p):
 o=root("pool_light_recessed");d=p["diameter"];dep=p["depth"];body=p["housing"];lens=p["lens"]
 R=d/2;zc=R
 # Spun faceplate: chamfered outer edge, flat screw band at a=-1.4, shallow pocket behind the lens.
 bez=[(0,-.2),(R*.63,-.2),(R*.66,-1.4),(R*.80,-1.4),(R*.93,-1.15),(R*.985,-.75),(R,-.35),(R,0),(0,0)]
 _lathe_y(o,"circular_face_bezel",bez,body,zc)
 # Polished conical reflector in the pocket carrying a warm LED cluster that glows through the lens.
 rd=R*.62
 _lathe_y(o,"reflector_dish",[(0,-.5),(rd,-1.35),(rd,-.15),(0,-.15)],"stainless",zc,64)
 leds=[(0,0)]+[(R*.30*math.cos(math.tau*k/6),R*.30*math.sin(math.tau*k/6)) for k in range(6)]
 for i,(x,z) in enumerate(leds):
  a=-.5-.85*math.hypot(x,z)/rd
  _ycyl(o,"led_emitter_%d"%i,.85,.5,x,a-.12,zc+z,"bulb_string_lit",24,.15)
 # Black rubber gasket under the lens and the polished retaining rim clamping the lens edge.
 _torus_y(o,"inner_gasket_ring",R*.685,.36,-1.45,zc,"rubber_black")
 _torus_y(o,"lens_retaining_rim",R*.645,.42,-1.85,zc,"stainless")
 # Thick domed lens (1 cm at the centre) with moulded Fresnel prism rings.
 dome=[(0,-FRONT),(R*.30,-2.42),(R*.50,-2.2),(R*.62,-1.9),(R*.64,-1.5),(0,-1.5)]
 _lathe_y(o,"watertight_lens_proxy",dome,lens,zc)
 # Lit LED diffusion disc moulded just under the lens front face: the frosted lens reads as
 # a glowing lamp in both EEVEE and three.js (only one lens surface lies in front of it).
 _ycyl(o,"lens_glow_disc",R*.40,.3,0,-2.05,zc,"bulb_string_lit",64,.3)
 def dome_a(r):
  for (r0,a0),(r1,a1) in zip(dome,dome[1:4]):
   if r0<=r<=r1:return a0+(a1-a0)*(r-r0)/(r1-r0)
  return dome[3][1]
 for i,f in enumerate((.20,.36,.50)):
  _torus_y(o,"lens_prism_ring_%d"%i,R*f,.09,dome_a(R*f)+.04,zc,lens)
 # Six slotted clamp screws on the flat faceplate band.
 for i in range(6):
  th=math.tau*i/6+math.pi/6
  x=R*.76*math.cos(th);z=zc+R*.76*math.sin(th)
  _ycyl(o,"radial_fastener_%d"%i,.55,.4,x,-1.55,z,"stainless",24,.12)
  cube(o,"fastener_slot_%d"%i,(.8,.08,.14),(x,-1.76,z),"metal_dark",0)
 # In-wall niche can (starts inside the faceplate) with two rolled beads, rear gland and cord stub.
 back=dep-FRONT
 can_end=back-1.8
 _ycyl(o,"recess_shell",R*.84,can_end+.1,0,(can_end-.1)/2,zc,body,96,1)
 for i,a in enumerate((1.4,max(2.4,can_end-1.0))):
  _torus_y(o,"can_bead_%d"%i,R*.84,.22,a,zc,body)
 _ycyl(o,"cable_gland",1.45,1.3,0,can_end+.5,zc,"metal_dark",32,.3)
 _ycyl(o,"cable_stub",.75,1.0,0,back-.5,zc,"rubber_black",24,.2)
 set_dynamic(o,component_rules={"fixed_parts":["recess_shell","circular_face_bezel","watertight_lens_proxy"],"repeat_modules":["radial_fastener_%d"%i for i in range(6)],"material_slots":{"housing":"metal","lens":"glass","gasket":"dark_metal"},"anchor_rules":{"underwater_IP_certification":False,"electrical_code_review_required":True}})
 return o
def install(register):
 p={"diameter":number("diameter",22,17,31,"External underwater lamp diameter"),"depth":number("depth",12,9,18,"Pool-wall can depth"),"housing":choice("stainless",("stainless","metal_dark","brass"),"Pool lamp metal"),"lens":choice("glass_opal",("glass_opal","glass"),"Underwater lens approximation")}
 md={"bbox_cm":{"min":[-11,-2.5,0],"max":[11,9.5,22],"size":[22,12,22]},"mount":"wall","role":"lighting","clearance_cm":{"behind":18},"support_surfaces":[],"description":"Pool recessed light with bezel gasket, real glass lens shell and six fixing screws; not a functional certified underwater electrical product."}
 register("pool_light","recessed",recessed,p,md,[{"relation":"wall","description":"Do not use as engineering cutout or electrical product without pool-specific code and watertight qualification."}],catalog_label_params=["diameter","depth","lens"])
