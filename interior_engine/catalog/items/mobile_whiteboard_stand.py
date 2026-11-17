"""Double-sided mobile whiteboard on braked caster frame, static educational fixture."""
import math
from interior_engine.catalog.modeling import root, cube, cylinder
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic

def double_sided(p):
    ob=root("mobile_whiteboard_stand_double_sided")
    w,d,h=p["width"],p["depth"],p["height"]
    board_w=w-8
    board_h=p["board_height"]
    bottom=h-3-board_h
    zc=bottom+board_h/2
    frame=p["frame"]; face=p["face"]
    # Two genuine writing faces separated by a solid rigid core; visible from either side.
    cube(ob,"board_core",(board_w,2.4,board_h),(0,0,zc),"metal_dark",.4)
    for side,tag in ((-1,"front"),(1,"rear")):
        cube(ob,tag+"_writing_surface",(board_w-2,0.55,board_h-2),(0,side*1.48,zc),face,.5)
        cube(ob,tag+"_marker_tray",(board_w*.55,7,1.7),(0,side*5.3,bottom+1.5),frame,.5)
        cube(ob,tag+"_tray_lip",(board_w*.55,1.2,2),(0,side*8.1,bottom+2),frame,.3)
    for side,tag in ((-1,"left"),(1,"right")):
        x=side*(w/2-4)
        cube(ob,tag+"_vertical_frame",(3.2,4,board_h+4),(x,0,zc),frame,.6)
        cube(ob,tag+"_upright",(4,5,bottom-8),(x,0,(bottom-8)/2+8),frame,.5)
        cube(ob,tag+"_base_foot",(7,d-4.8,5),(x,0,10),frame,.6)
        for yside,name in ((-1,"front"),(1,"back")):
            y=yside*(d/2-2.4)
            wheel=cylinder(ob,tag+"_"+name+"_caster",4,3.2,(x,y,4),"metal_dark",32,.5)
            wheel.rotation_euler[0]=math.pi/2
            for face_side in (-1,1):
                cube(ob,tag+"_"+name+"_fork_"+str(face_side),(3,.8,4.5),
                     (x,y+face_side*2,6.25),frame,.4)
            cube(ob,tag+"_"+name+"_brake",(4.5,4.8,1.5),(x,y,8),frame,.4)
    for tag,z in (("top",h-1.5),("bottom",bottom-1.5)):
        cube(ob,tag+"_rail",(board_w+6,4,3),(0,0,z),frame,.6)
    cube(ob,"top_crown",(w-12,3,3),(0,0,h-1.5),frame,.4)
    cube(ob,"center_crossbrace",(board_w+5,3,3),(0,0,28),frame,.5)
    set_dynamic(ob,component_rules={"fixed_parts":["board_core","top_rail","bottom_rail"],"stretch_zone":["board_core","front_writing_surface","rear_writing_surface","center_crossbrace"],"material_slots":{"face":"dry_erase_surface","frame":"metal_frame"},"anchor_rules":{"floor_contact":"four_casters","mobile":True,"double_sided":True,"brakes":"visual_only_not_certified"}},support_surfaces=[])
    return ob

def install(register):
    p={"width":number("width",120,90,180,"Total width cm"),"depth":number("depth",58,45,75,"Caster footprint depth cm"),"height":number("height",185,165,210,"Total stand height cm"),"board_height":number("board_height",112,90,135,"Writing panel height cm, must leave room for caster base"),"frame":choice("metal_light",("metal_light","metal_dark"),"Frame finish"),"face":choice("ceramic_white",("ceramic_white","lacquer_cream"),"Writable face finish (enamel-like dry-erase)")}
    m={"bbox_cm":{"min":[-60,-29,0],"max":[60,29,185],"size":[120,58,185]},"mount":"floor","role":"office","clearance_cm":{"front":85,"behind":85,"left":45,"right":45},"support_surfaces":[],"description":"Mobile double-sided whiteboard with independently visible writing faces, dual trays, four braked casters and static metal frame; no rolling simulation or certified braking."}
    register("mobile_whiteboard_stand","double_sided",double_sided,p,m,[{"relation":"floor","description":"Keep writing access on both faces and avoid blocking circulation."}],catalog_label_params=["width","depth","height","board_height","frame"])
