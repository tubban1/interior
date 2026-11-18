"""Overhead garage ladder storage: three braced U hangers on bolted ceiling shoes carrying a railed, rubber-capped rung deck."""
from interior_engine.catalog.modeling import root,cube,line,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def ceiling(p):
 # 2026-11-18 repair r11: reads as a real overhead ladder rack instead of an upside-down bench.
 # Three U hangers (left, right and a mid support at x=0) each drop from a stepped ceiling shoe
 # with four visible hex bolt heads and are braced by a cross tie at 62 % of the drop. Two side
 # rails run through the lower U corners and the `crossbars` transverse rungs (rubber-capped)
 # sit on them, so the ladder rests on a ladder-like deck. The asymmetric brass blocks are gone.
 o=root("ladder_rack_ceiling");w=p["width"];d=p["depth"];drop=p["drop"];m=p["metal"]
 X=w/2-6.5;yl=d/2-3
 for x,side in ((-X,"left"),(X,"right"),(0.0,"mid")):
  # stepped shoe: 1.2 cm ceiling plate (full 13 cm) over a 7 cm channel that grips the hanger
  cube(o,"ceiling_shoe_"+side,(13,d,1.2),(x,0,drop+2.4),m,.6)
  cube(o,"shoe_channel_"+side,(7,d-1,1.9),(x,0,drop+.85),m,.6)
  line(o,"overhead_hanger_"+side,[(x,-yl,drop+1),(x,-yl,5),(x,yl,5),(x,yl,drop+1)],24,m)
  line(o,"hanger_cross_tie_"+side,[(x,-yl,drop*.62),(x,yl,drop*.62)],11,m)
  for i,(sx,sy) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1))):
   # hex bolt heads under the plate flanges, beside the channel (visible from below and the side)
   cylinder(o,"ceiling_bolt_%s_%d"%(side,i),1.1,.9,(x+sx*4.9,sy*d*.36,drop+1.42),"stainless",6,.2)
 for s,name in ((-1,"front"),(1,"rear")):
  # side rails pass through the lower U corners of all three hangers
  cube(o,"side_rail_"+name,(2*X+4,3.0,3.0),(0,s*yl,5.0),m,.5)
 n=p["crossbars"]
 for i in range(n):
  x=-X+(i+.5)*2*X/n
  cube(o,"cross_support_%d"%i,(2.6,2*yl+2.4,2.4),(x,0,7.4),m,.4)
  cube(o,"rung_rubber_cap_%d"%i,(2.8,2*yl-4,.6),(x,0,8.7),"rubber_black",.2)
 # 2026-11-16 compatible contract clarification (ladder_rack v1, no schema change): the registered
 # parameter text "Overall two-hanger clear span" stays byte-identical and the geometry for every
 # width value is unchanged, so existing clients see identical results. Machine-readable
 # semantics state what `width` measures and what the usable span between hanger tubes is.
 width_semantics={"parameter":"width","measures":"overall outside width across both ceiling shoes",
                  "hanger_centre_span_cm":round(w-13,2),"usable_clear_span_cm":round(w-13-2*2.4,2),
                  "contract_version":"ladder_rack/ceiling@1 (unchanged)"}
 set_dynamic(o,width_semantics=width_semantics,support_surfaces=[{"name":"ladder_support","kind":"overhead_rack","surface_height_cm":6,"size_cm":[w-13,d-8],"center_cm":[0,0,6],"max_load_kg":0}],component_rules={"fixed_parts":["ceiling_shoe_left","ceiling_shoe_right","ceiling_shoe_mid"],"repeat_modules":["cross_support_%d"%i for i in range(p["crossbars"])],"material_slots":{"hangers":"metal","rung_caps":"rubber_black"},"anchor_rules":{"load_certificate_required":True,"overhead_structure_unverified":True}})
 return o
def install(register):
 p={"width":number("width",135,105,180,"Overall two-hanger clear span"),"depth":number("depth",47,35,66,"Overhead ladder rack outside depth"),"drop":number("drop",42,30,58,"Ceiling shoe to hanger base drop"),"crossbars":{"type":"integer","default":4,"minimum":3,"maximum":6,"description":"Independent rack transverse supports","unit":"count"},"metal":choice("metal_dark",("metal_dark","stainless"),"Ceiling hanger material")}
 md={"bbox_cm":{"min":[-67.5,-23.5,3.386],"max":[67.5,23.5,45.0],"size":[135,47,41.614]},"mount":"ceiling","role":"storage","clearance_cm":{"below":65},"support_surfaces":[],"description":"True hanging overhead ladder rack: three braced U hangers on bolted ceiling shoes, two side rails and four rubber-capped transverse rungs forming the ladder deck, with load-warning metadata."}
 register("ladder_rack","ceiling",ceiling,p,md,[{"relation":"ceiling","description":"Requires certified attachment to known ceiling structure, never infer permitted load from model."}],catalog_label_params=["width","drop","metal"])
