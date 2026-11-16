"""Overhead garage ladder storage with twin curved hangers, ceiling shoes and stop pins."""
from interior_engine.catalog.modeling import root,cube,line,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def ceiling(p):
 o=root("ladder_rack_ceiling");w=p["width"];d=p["depth"];drop=p["drop"];m=p["metal"]
 for sx,side in ((-1,"left"),(1,"right")):
  # The declared width is the *actual outer edge* of both ceiling shoes.
  # Keep the two hanger tubes aligned with full-width cross-braces.
  x=sx*(w/2-6.5)
  # Full-depth overhead fixing rail physically captures both upper hanger ends;
  # the former 28 cm plate left the two upper U-bends detached at large depths.
  cube(o,"ceiling_shoe_"+side,(13,d,3.0),(x,0,drop+1.5),m,.8)
  line(o,"overhead_hanger_"+side,[(x,-d/2+3,drop+1),(x,-d/2+3,5),(x,d/2-3,5),(x,d/2-3,drop+1)],24,m)
  # Put actual ladder anti-slip stops at the lower support, not the ceiling.
  cube(o,"end_safety_retainer_"+side,(8,6,3),(x,d/2-3,7),"brass",.7)
  for i,y in enumerate((-d*.26,d*.26)):
   # Real underside-visible countersunk head: overlaps the fixing rail by 2mm.
   # Nothing protrudes through the ceiling-contacting TOP face (z=drop+3).
   cylinder(o,"ceiling_bolt_%s_%d"%(side,i),1.8,.6,(x,y,drop-.1),"stainless",20,.3)
 for i in range(p["crossbars"]):
  y=-d*.3+i*(d*.6)/(p["crossbars"]-1)
  # Ends overlap the U-hanger centreline on both sides, instead of floating.
  cube(o,"cross_support_%d"%i,(w-13,2.8,2.8),(0,y,6.4),m,.4)
 # 2026-11-16 compatible contract clarification (ladder_rack v1, no schema change): the registered
 # parameter text "Overall two-hanger clear span" stays byte-identical and the geometry for every
 # width value is unchanged, so existing clients see identical results. Machine-readable
 # semantics state what `width` measures and what the usable span between hanger tubes is.
 width_semantics={"parameter":"width","measures":"overall outside width across both ceiling shoes",
                  "hanger_centre_span_cm":round(w-13,2),"usable_clear_span_cm":round(w-13-2*2.4,2),
                  "contract_version":"ladder_rack/ceiling@1 (unchanged)"}
 set_dynamic(o,width_semantics=width_semantics,support_surfaces=[{"name":"ladder_support","kind":"overhead_rack","surface_height_cm":6,"size_cm":[w-13,d-8],"center_cm":[0,0,6],"max_load_kg":0}],component_rules={"fixed_parts":["ceiling_shoe_left","ceiling_shoe_right"],"repeat_modules":["cross_support_%d"%i for i in range(p["crossbars"])],"material_slots":{"hangers":"metal","retainers":"metal"},"anchor_rules":{"load_certificate_required":True,"overhead_structure_unverified":True}})
 return o
def install(register):
 p={"width":number("width",135,105,180,"Overall two-hanger clear span"),"depth":number("depth",47,35,66,"Overhead ladder rack outside depth"),"drop":number("drop",42,30,58,"Ceiling shoe to hanger base drop"),"crossbars":{"type":"integer","default":4,"minimum":3,"maximum":6,"description":"Independent rack transverse supports","unit":"count"},"metal":choice("metal_dark",("metal_dark","stainless"),"Ceiling hanger material")}
 md={"bbox_cm":{"min":[-67.5,-23.5,3.386],"max":[67.5,23.5,45.0],"size":[135,47,41.614]},"mount":"ceiling","role":"storage","clearance_cm":{"below":65},"support_surfaces":[],"description":"True hanging overhead ladder rack with four structural crossbars, twin ceiling shoes, two lower corner safety collars and load-warning metadata."}
 register("ladder_rack","ceiling",ceiling,p,md,[{"relation":"ceiling","description":"Requires certified attachment to known ceiling structure, never infer permitted load from model."}],catalog_label_params=["width","drop","metal"])
