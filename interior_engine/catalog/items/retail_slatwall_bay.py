"""Wall-backed retail slatwall bay: routed channels, removable hooks and merchandise shelf."""
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

def t_slot(p):
    ob=root("retail_slatwall_bay_t_slot")
    w,d,h=p["width"],p["depth"],p["height"]
    n=int(p["slot_rows"]); pitch=(h-32)/(n+1)
    frame=p["frame"]; panel=p["panel"]
    cube(ob,"left_post",(4,7,h),( -w/2+2,d/2-3.5,h/2),frame,1)
    cube(ob,"right_post",(4,7,h),(w/2-2,d/2-3.5,h/2),frame,1)
    cube(ob,"rear_panel",(w-8,2.4,h-12),(0,d/2-5,h/2),panel,1)
    cube(ob,"toe_kick",(w,d,9),(0,0,4.5),frame,1)
    for i in range(n):
        z=16+(i+1)*pitch
        # A routed horizontal dark recess with independent bright lip profiles.
        cube(ob,"slot_recess_%02d"%i,(w-12,1.0,1.7),(0,d/2-6.6,z),"metal_dark",.3)
        cube(ob,"slot_lower_lip_%02d"%i,(w-12,1.1,.55),(0,d/2-7.4,z-1.0),frame,.3)
    shelf_z=round(h*.42,2)
    cube(ob,"display_shelf",(w-15,d-10,2.5),(0,-3,shelf_z),p["shelf"],1)
    for side in (-1,1):
        x=side*(w/2-12)
        cube(ob,"shelf_bracket_%s"%side,(2,d-14,3),(x,-2,shelf_z-3),frame,.5)
    for j in range(int(p["hook_count"])):
        x=(j-(int(p["hook_count"])-1)/2)*(w-28)/max(1,int(p["hook_count"]))
        z=16+(n-1)*pitch
        cube(ob,"hook_arm_%02d"%j,(1.5,d*.38,1.5),(x,d/2-5-d*.19,z),frame,.5)
        cube(ob,"hook_tip_%02d"%j,(1.5,1.5,3.2),(x,d/2-5-d*.38,z+1.1),frame,.5)
    set_dynamic(ob,component_rules={"fixed_parts":["rear_panel","left_post","right_post"],"stretch_zone":["rear_panel","display_shelf"],"material_slots":{"panel":"routed_display_panel","frame":"metal_extrusion","shelf":"merchandise_surface"},"anchor_rules":{"floor_contact":"toe_kick","wall_back":True,"hook_load_rating":"not_certified"}},support_surfaces=[{"name":"display_shelf","kind":"display","surface_height_cm":shelf_z+1.25,"size_cm":[w-15,d-10],"center_cm":[0,-3,shelf_z+1.25],"max_load_kg":10}])
    return ob

def install(register):
    p={"width":number("width",120,90,180,"Bay width cm"),"depth":number("depth",42,35,55,"Total depth cm"),"height":number("height",200,160,240,"Bay height cm"),"slot_rows":{"type":"integer","default":12,"minimum":8,"maximum":16,"unit":"count","description":"Horizontal channel count"},"hook_count":{"type":"integer","default":4,"minimum":2,"maximum":7,"unit":"count","description":"Detachable peg hook count"},"frame":choice("metal_light",("metal_light","metal_dark"),"Extrusion finish"),"panel":choice("oak",("oak","walnut","lacquer_cream"),"Slatwall panel finish"),"shelf":choice("lacquer_cream",("lacquer_cream","oak","walnut"),"Display shelf finish")}
    m={"bbox_cm":{"min":[-60,-21,0],"max":[60,21,200],"size":[120,42,200]},"mount":"floor","role":"storage","clearance_cm":{"front":110,"behind":0,"left":45,"right":45},"support_surfaces":[],"description":"Wall-backed T-slot merchandising bay with repeated routed slot channels, hook arms and shelf brackets. Static display; load rating unverified."}
    register("retail_slatwall_bay","t_slot",t_slot,p,m,[{"relation":"wall","description":"Align rear panel to wall and preserve shopper aisle clearance."}],catalog_label_params=["width","depth","height","slot_rows","panel"])
