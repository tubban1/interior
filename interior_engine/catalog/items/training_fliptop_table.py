"""Mobile nesting training table with pivoting top, wheel brakes and underframe."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

def flip_top(p):
    ob=root("training_fliptop_table_flip_top")
    w,d,h=p["width"],p["depth"],p["height"]
    t=p["top_thickness"]; inset=p["leg_inset"]
    top=p["top"]; frame=p["frame"]
    radius=p["wheel_radius"]
    foot_z=2*radius+4
    cube(ob,"hinged_worktop",(w,d,t),(0,0,h-t/2),top,3)
    for side,tag in ((-1,"left"),(1,"right")):
        x=side*(w/2-inset)
        leg_h=h-t-2-foot_z
        cube(ob,tag+"_vertical_trestle",(4.5,5,leg_h),(x,0,foot_z+leg_h/2),frame,1)
        cube(ob,tag+"_rolling_foot",(8,d*.77,5),(x,0,foot_z),frame,1)
        cube(ob,tag+"_pivot_hinge",(8,10,5),(x,0,h-t-2),frame,1)
        for yside,yn in ((-1,"front"),(1,"rear")):
            y=yside*d*.36
            wheel=cylinder(ob,tag+"_"+yn+"_caster",radius,4,(x,y,radius),"metal_dark",32,.5)
            wheel.rotation_euler[0]=math.pi/2
            for face in (-1,1):
                cube(ob,tag+"_"+yn+"_fork_"+str(face),(3,.8,radius+2),
                     (x,y+face*2.4,radius+(radius+2)/2),frame,.4)
            cube(ob,tag+"_"+yn+"_brake_tab",(5,7,1),(x,y,2*radius+1.5),"metal_light",.4)
    cube(ob,"cross_tie",(w-2*inset,4,4),(0,0,h*.4),frame,1)
    cube(ob,"pivot_lock_handle",(12,3,3),(w/2-inset,0,h-9),"metal_light",1)
    set_dynamic(ob,component_rules={"fixed_parts":["hinged_worktop","cross_tie"],"material_slots":{"top":"work_surface","frame":"metal_structure"},"anchor_rules":{"mobile":True,"floor_contact":"four_casters","folding_motion":"concept_only_static_pose"},"stretch_zone":["hinged_worktop","cross_tie"]},support_surfaces=[{"name":"training_top","kind":"work_surface","surface_height_cm":h,"size_cm":[w,d],"center_cm":[0,0,h],"max_load_kg":35}])
    return ob

def install(register):
    p={"width":number("width",140,110,180,"Table width cm"),
       "depth":number("depth",65,55,75,"Worktop depth cm"),
       "height":number("height",74,70,78,"Worktop height cm"),
       "top_thickness":number("top_thickness",2.8,2.2,4,"Panel thickness cm"),
       "leg_inset":number("leg_inset",18,13,26,"Support offset from ends cm"),
       "wheel_radius":number("wheel_radius",4,3,5,"Caster radius cm"),
       "top":choice("oak",("oak","walnut","lacquer_cream"),"Worktop finish"),
       "frame":choice("metal_dark",("metal_dark","metal_light"),"Support finish")}
    meta={"bbox_cm":{"min":[-70,-32.5,0],"max":[70,32.5,74],"size":[140,65,74]},"mount":"floor","role":"work","clearance_cm":{"front":85,"behind":85,"left":60,"right":60},"support_surfaces":[],"description":"Commercial training fliptop table with four braked caster wheels, transverse trestle, pivot axle and latch. Static horizontal locked pose; folding motion not simulated."}
    register("training_fliptop_table","flip_top",flip_top,p,meta,[{"relation":"floor","description":"Maintain aisle clearance and lock casters in use."}],catalog_label_params=["width","depth","height","top"])
