"""Office reception return counter: staff workstation, visitor ledge and accessible wing."""
from interior_engine.catalog.modeling import root, cube, line
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic

def return_counter(p):
    ob=root("reception_desk_return_counter")
    w,d,h=p["width"],p["depth"],p["height"]
    ret=p["return_length"]; t=p["top_thickness"]
    body,top,metal=p["body"],p["top"],p["metal"]
    # Public approach is -Y. Main visitor fascia screens the staff worktop.
    cube(ob,"visitor_high_ledge",(w,d*.22,t),(0,-d*.39,h-t/2),top,3)
    cube(ob,"public_privacy_fascia",(w-4,3,h-t-7),(0,-d*.48,(h-t-7)/2+4),body,1.5)
    cube(ob,"staff_keyboard_worktop",(w-12,d*.57,t),(0,d*.12,h-22-t/2),top,2)
    for s,name in ((-1,"left"),(1,"right")):
        cube(ob,name+"_support_panel",(3,d*.76,h-25),(s*(w/2-5),d*.07,(h-25)/2+3),body,1)
        cube(ob,name+"_toe_foot",(9,d*.6,4),(s*(w/2-9),d*.06,2),metal,1)
    # Perpendicular return is an actual second working surface, not a color variant.
    x=w/2-27
    cube(ob,"perpendicular_staff_return",(54,ret,t),(x,d/2+ret/2-16,h-22-t/2),top,2)
    cube(ob,"return_outer_support",(3,ret*.72,h-27),(x+25,d/2+ret/2-16,(h-27)/2+2),body,1)
    cube(ob,"return_low_storage_shelf",(45,ret*.56,2.5),(x,d/2+ret/2-16,26),body,1)
    # Distinct lowered visitor signing surface; not a retail cashwrap/POS.
    cube(ob,"accessible_signing_ledge",(w*.27,d*.32,t),
         (-w*.35,-d*.31,p["signing_height"]-t/2),top,2)
    cube(ob,"signing_support",(2,d*.25,p["signing_height"]-t),
         (-w*.47,-d*.31,(p["signing_height"]-t)/2),metal,1)
    for i in range(3):
        xx=-w*.13+i*w*.13
        cube(ob,"vertical_privacy_slats_"+str(i),(1.8,2,12),
             (xx,-d*.48,h+5),metal,.5)
    set_dynamic(ob,support_surfaces=[
      {"name":"visitor_ledge","kind":"work_surface","surface_height_cm":h,
       "size_cm":[w-8,d*.22],"center_cm":[0,-d*.39,h],"max_load_kg":15},
      {"name":"staff_return","kind":"work_surface","surface_height_cm":h-22,
       "size_cm":[54,ret],"center_cm":[x,d/2+ret/2-16,h-22],"max_load_kg":35}],
      component_rules={"fixed_parts":["public_privacy_fascia","staff_keyboard_worktop",
        "perpendicular_staff_return","accessible_signing_ledge"],
        "material_slots":{"body":"casework","top":"work_surface","metal":"hardware"},
        "anchor_rules":{"floor_mounted":True,"accessible_compliance_certified":False},
        "stretch_zone":["visitor_high_ledge","staff_keyboard_worktop"]})
    return ob

def install(register):
    p={
      "width":number("width",210,175,280,"Overall public-facing width in cm"),
      "depth":number("depth",78,68,95,"Main counter depth in cm"),
      "height":number("height",108,100,116,"Raised visitor counter height in cm"),
      "return_length":number("return_length",100,80,135,"Perpendicular staff return depth in cm"),
      "signing_height":number("signing_height",76,72,82,"Lower visitor signing ledge height in cm"),
      "top_thickness":number("top_thickness",3,2.5,4.5,"Solid worktop thickness in cm"),
      "body":choice("walnut",("walnut","oak","lacquer_cream"),"Reception fascia finish"),
      "top":choice("lacquer_cream",("lacquer_cream","oak","walnut"),"Reception worktop finish"),
      "metal":choice("metal_dark",("metal_dark","metal_light"),"Structural metal finish")}
    metadata={"bbox_cm":{"min":[-105,-39,0],"max":[105,123,120],
      "size":[210,162,120]},"mount":"floor","role":"work",
      "clearance_cm":{"front":120,"behind":110,"left":90,"right":90},
      "support_surfaces":[],
      "description":"Office reception desk with raised visitor privacy fascia, perpendicular staff return, keyboard worktop and lower signing ledge; accessibility requires local validation."}
    register("reception_desk","return_counter",return_counter,p,metadata,
      [{"relation":"floor","description":"Visitor approach at front; keep rear staff access and return clear."}],
      catalog_label_params=["width","depth","return_length","body"])
