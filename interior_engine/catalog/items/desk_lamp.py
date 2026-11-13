"""Gooseneck desk lamp with curved flexible stem, tilted cone shade and real weighted base."""
import math,bpy
from interior_engine.catalog.modeling import root,cylinder,line,attach
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.materials.pbr import create
def gooseneck(p):
 o=root("desk_lamp_gooseneck");h=p["height"];reach=p["reach"];body=p["housing"];metal=p["neck"]
 cylinder(o,"weighted_desk_foot",p["base_diameter"]/2,3.7,(0,0,1.85),body,64,1.5)
 cylinder(o,"lower_switch_disc",4.0,.55,(p["base_diameter"]*.22,0,3.8),"brass",32,.3)
 pts=[(0,0,4),(0,0,h*.35),(reach*.20,0,h*.80),(reach*.55,0,h*.95),(reach*.90,0,h*.82)]
 line(o,"true_bent_gooseneck",pts,12,metal)
 # Shade is tapered true cone, not a sphere disguised as a lamp.
 bpy.ops.mesh.primitive_cone_add(vertices=64,radius1=p["shade_diameter"]/200,radius2=p["shade_diameter"]*.30/200,
                                 depth=14/100,location=(reach*.92/100,0,h*.77/100))
 ob=bpy.context.object;attach(ob,o,"tapered_lamp_shade");ob.data.materials.append(create(body))
 cylinder(o,"internal_opal_light",p["shade_diameter"]*.34,1.4,(reach*.92,0,h*.68),p["diffuser"],48,.6)
 line(o,"strain_relief_cord",[(-p["base_diameter"]*.48,0,1),( -p["base_diameter"]*.68,0,0)],3.5,"cable_dark")
 set_dynamic(o,component_rules={"fixed_parts":["weighted_desk_foot","true_bent_gooseneck","tapered_lamp_shade","internal_opal_light"],"material_slots":{"shade":"metal","stem":"metal","diffuser":"opal_glass"},"anchor_rules":{"lumens_and_electrical_rating_unverified":True}})
 return o
def install(register):
 p={"height":number("height",53,42,70,"Desktop lamp top elevation"),"reach":number("reach",36,25,48,"Gooseneck horizontal head extension"),"shade_diameter":number("shade_diameter",17,13,23,"Conical shade opening diameter"),"base_diameter":number("base_diameter",20,17,27,"Heavy weighted-base footprint"),"housing":choice("lacquer_sage",("lacquer_sage","lacquer_cream","metal_dark"),"Shade and foot colour"),"neck":choice("brass",("brass","metal_dark","stainless"),"Flexible stem colour"),"diffuser":choice("glass_opal",("glass_opal","bulb_opal"),"Bulb/diffuser appearance")}
 md={"bbox_cm":{"min":[-11,-11,0],"max":[45,11,53],"size":[56,22,53]},"mount":"surface","role":"lighting","clearance_cm":{"front":20,"side":10},"support_surfaces":[],"description":"Gooseneck desk reading lamp with curved connected stem, actual flared shade, on/off switch and separate diffuser; not an electrical product."}
 register("desk_lamp","gooseneck",gooseneck,p,md,[{"relation":"on","description":"Set on stable desk near work surface; head overhang needs clearance."}],catalog_label_params=["height","reach","housing"])
