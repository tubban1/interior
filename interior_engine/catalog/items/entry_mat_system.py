"""Recessed modular doorway entrance mat system with metal receiving frame and replaceable inserts.

2026-11-18 repair r12: ribbed pile cartridges, real aluminium carrier rails with rubber scraper
inserts and one satin frame finish (see recessed()).
2026-11-17 repair r10: the inserts now fill the well edge to edge as one mat: every pile cartridge
overlaps the receiving frame and the aluminium scraper bars that separate the cartridges (no air
gaps, no floorboard look). The bars sit just below the pile so they read as bright scraper lines.
The pile uses Form-local tufted / coir variants (fabric_ink -> deep ink tufted pile on the wool-rug
graph, linen_oat -> natural coir on the jute graph) so the fibre texture reads at room distance."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic,boxes
from interior_engine.catalog.items.tableware import material_variant,use_material


def _pile(name):
 if name=="fabric_ink":
  return material_variant("wool_rug_charcoal","entry_mat_ink_pile_r12",ramp=("#1A2029","#4C586A"))
 if name=="linen_oat":
  return material_variant("jute_rug","entry_mat_coir_r10",ramp=("#7A5E3B","#B99A6A"))
 return None


def _frame(name):
 # Round-12: one satin (low-metallic) finish for the receiving frame and every rail, so the trim
 # keeps the same tone from every view instead of mirroring the sky pale from above.
 m=material_variant(name,"entry_mat_frame_satin_r12_"+name,rough=.55)
 for n in m.node_tree.nodes:
  if n.type=="BSDF_PRINCIPLED":n.inputs["Metallic"].default_value=.35
 m.metallic=.35
 return m


def recessed(p):
 """Round-12 repair (review: the pile read as flat slate felt, the divider strips as thin bright
 inlaid lines and the trim changed tone between views). Now a conventional aluminium-rail
 entrance mat in its receiving frame:
 - each cartridge is a ribbed (corduroy) tufted pile: a base pad with rounded pile ribs ~1.7 cm
   apart running front to back, 5.5 mm proud of the pad, in the tufted / coir fibre material;
 - the dividers are real 2.4 cm aluminium carrier rails: a body between the cartridges, two
   raised side lips and a black rubber scraper insert recessed between them;
 - frame and rails share one satin finish."""
 o=root("entry_mat_system_recessed");w=p["width"];d=p["depth"];depth=p["recess_depth"];n=p["inserts"];edge=p["frame"]
 fw=3.0;ix,iy=w/2-fw,d/2-fw
 fm=_frame(edge)
 cube(o,"recessed_underpan",(w-1,d-1,.6),(0,0,.3),p["backing"],.5)
 for y,s in ((-d/2+fw/2,"front"),(d/2-fw/2,"rear")):
  use_material(cube(o,"steel_border_"+s,(w,fw,depth),(0,y,depth/2),edge,.8),fm)
 for x,s in ((-w/2+fw/2,"left"),(w/2-fw/2,"right")):
  use_material(cube(o,"steel_border_"+s,(fw,d-2*fw,depth),(x,0,depth/2),edge,.8),fm)
 bar=2.4;cw=(2*ix-(n-1)*bar)/n;z0=.5
 zp=depth-.6;ztop=depth-.05            # pile pad top / pile rib top (border is the highest part)
 zr=depth-.2                           # rail lip top, just below the pile
 pile=_pile(p["pile"])
 for i in range(n):
  x=-ix+i*(cw+bar)+cw/2
  ins=cube(o,"replaceable_inset_%02d"%i,(cw+.2,2*iy+.2,zp-z0),(x,0,(zp+z0)/2),p["pile"],1.5)
  nr=max(3,int(cw/1.7));pitch=cw/nr
  ribs=[((pitch*.74,2*iy+.1,ztop-zp+.1),(x-cw/2+(k+.5)*pitch,0,(zp-.1+ztop)/2)) for k in range(nr)]
  rb=boxes(o,"replaceable_inset_%02d_pile_ribs"%i,ribs,p["pile"],2.6,3)
  if pile is not None:
   use_material(ins,pile);use_material(rb,pile)
  if i<n-1:
   xc=x+cw/2+bar/2
   use_material(cube(o,"scraper_bar_%02d"%i,(bar,2*iy+.4,zp+.05-z0),(xc,0,(zp+.05+z0)/2),edge,.6),fm)
   for k,sx in enumerate((-1,1)):
    use_material(cube(o,"scraper_bar_%02d_lip_%d"%(i,k),(.55,2*iy+.3,zr-zp+.1),(xc+sx*(bar/2-.275),0,(zp-.1+zr)/2),edge,.8),fm)
   cube(o,"scraper_bar_%02d_rubber"%i,(bar-1.0,2*iy+.2,zr-.25-zp+.1),(xc,0,(zp-.1+zr-.25)/2),"rubber_black",.5)
 set_dynamic(o,component_rules={"fixed_parts":["recessed_underpan","steel_border_front","steel_border_rear","steel_border_left","steel_border_right"],"repeat_modules":["replaceable_inset_%02d"%i for i in range(n)],"material_slots":{"receiving_frame":"metal","insets":"fibrous_mat","scraper_bars":"aluminium","base":"rubber_proxy"},"anchor_rules":{"floor_recess_depth_cm":depth,"anti_slip_certification":False}})
 return o
def install(register):
 p={"width":number("width",120,90,190,"Recessed entrance well width"),"depth":number("depth",74,55,95,"Well outside depth"),"recess_depth":number("recess_depth",2.5,1.8,3.8,"In-floor metal receiver depth"),"inserts":{"type":"integer","default":8,"minimum":6,"maximum":14,"description":"Real independently removable mat inserts","unit":"count"},"frame":choice("metal_dark",("metal_dark","stainless"),"Recess metal rail"),"pile":choice("fabric_ink",("fabric_ink","linen_oat","wool_rug"),"Mat insert fibres"),"backing":choice("metal_dark",("metal_dark","ceramic_charcoal"),"Support pan proxy")}
 md={"bbox_cm":{"min":[-60,-37,0],"max":[60,37,2.5],"size":[120,74,2.5]},"mount":"floor","role":"circulation","clearance_cm":{"front":0,"behind":0},"support_surfaces":[],"description":"Architectural recessed entry-well with true metal receiving channel and eight independent fibrous mat cartridges. Slip resistance not verified."}
 register("entry_mat_system","recessed",recessed,p,md,[{"relation":"floor","description":"Requires a verified construction-floor cutout and flush accessible threshold."}],catalog_label_params=["width","depth","inserts"])
