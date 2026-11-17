"""Freestanding double-sided retail gondola with real uprights, two facing shelf banks and base plinth."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

def double_sided(p):
    ob=root("retail_gondola_unit_double_sided")
    w,d,h=p["width"],p["depth"],p["height"]
    n=int(p["shelf_levels"]); t=p["shelf_thickness"]
    frame=p["frame"]; shelf=p["shelf"]; back=p["back"]
    cube(ob,"base_plinth",(w,d,8),(0,0,4),frame,1)
    cube(ob,"central_double_faced_back",(w-7,3,h-12),(0,0,h/2+2),back,1)
    for side,name in ((-1,"left"),(1,"right")):
        cube(ob,name+"_perforated_upright",(3.5,5,h-8),(side*(w/2-2),0,h/2+4),frame,1)
        cube(ob,name+"_foot",(11,d-4,6),(side*(w/2-6),0,3),frame,1)
    for face,tag in ((-1,"front"),(1,"rear")):
        for i in range(n):
            z=22+i*(h-36)/max(1,n-1)
            cube(ob,tag+"_shelf_"+str(i+1),(w-9,d*.43,t),
                 (0,face*d*.255,z),shelf,1)
            cube(ob,tag+"_price_rail_"+str(i+1),(w-11,1.5,3),
                 (0,face*(d*.46),z+1.5),frame,.5)
            for s,edge in ((-1,"left"),(1,"right")):
                cube(ob,tag+"_"+edge+"_bracket_"+str(i+1),
                     (2,d*.35,3),(s*(w/2-7),face*d*.25,z-2),frame,.5)
    set_dynamic(ob,component_rules={"fixed_parts":["central_double_faced_back","left_perforated_upright","right_perforated_upright"],
      "material_slots":{"frame":"structural_metal","shelf":"merchandise_surface","back":"back_panel"},
      "anchor_rules":{"floor_mounted":True,"free_standing":True},
      "stretch_zone":["central_double_faced_back","base_plinth"]},
      support_surfaces=[{"name":"double_facing_shelves","kind":"display","surface_height_cm":22,
       "size_cm":[w-9,d*.43],"center_cm":[0,-d*.255,22],"max_load_kg":15}])
    return ob

def install(register):
    params={
      "width":number("width",120,90,180,"Fixture span cm"),
      "depth":number("depth",90,70,110,"Total two-sided footprint depth cm"),
      "height":number("height",180,145,210,"Upright height cm"),
      "shelf_levels":{"type":"integer","default":4,"minimum":3,"maximum":6,"unit":"count","description":"Number of shelf levels on each face"},
      "shelf_thickness":number("shelf_thickness",2.5,2,4,"Shelf thickness cm"),
      "frame":choice("metal_dark",("metal_dark","metal_light"),"Frame finish"),
      "shelf":choice("oak",("oak","walnut","lacquer_cream"),"Display shelf finish"),
      "back":choice("lacquer_cream",("lacquer_cream","oak","metal_dark"),"Center back finish")}
    metadata={"bbox_cm":{"min":[-60,-45,0],"max":[60,45,180],"size":[120,90,180]},
      "mount":"floor","role":"storage","clearance_cm":{"front":110,"behind":110,"left":65,"right":65},
      "support_surfaces":[],"description":"Free-standing double-sided gondola with physically distinct front/rear merchandise shelves, brackets, uprights, base and price rails. No aisle-code compliance claim."}
    register("retail_gondola_unit","double_sided",double_sided,params,metadata,
      [{"relation":"floor","description":"Preserve both customer-facing aisles and access to shelf banks."}],
      catalog_label_params=["width","depth","height","shelf_levels","frame"])
