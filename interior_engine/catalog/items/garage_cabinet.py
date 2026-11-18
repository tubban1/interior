"""Tall garage cabinet: two-door steel-look locker cabinet with louvred, stamped door panels.

2026-11-17 repair round 3 (review: flat near-black carcass read as a placeholder and heavy next to
sage doors; no vents or panel detail; thin handles; brass lock disc proud between the doors;
doors also floated 2.5 cm in front of the carcass and the handles poked outside the bbox).
Now:
- default carcass is cream powder-coat lacquer (lacquer_cream: sheen + fine texture) with sage
  doors; metal_dark stays an option;
- full-overlay doors sit ON the carcass front (no gap), 3 mm reveals;
- each door has a raised stamped centre panel and two louvred vent banks (vent plate + angled
  slats), a solid stainless bar pull on standoffs, and the right door a flush lock cylinder;
- carcass: sides, top, bottom, recessed back, toe-kick plinth, internal reinforced shelves with
  front stiffener lips, levelling feet (rubber pad + threaded stainless stem).
The whole cabinet including handles fits the declared width x depth x height.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic


def _vent(o,name,x,z,width,face_y,door_mat,rows=6):
    """Louvred vent bank on a door face at y=face_y (front is -Y)."""
    pitch=1.6;hgt=rows*pitch+1.4
    cube(o,name+"_plate",(width,.6,hgt),(x,face_y-.1,z),"metal_dark",bevel_mm=1.5)
    for k in range(rows):
        zz=z-(rows-1)*pitch/2+k*pitch
        s=cube(o,name+"_louvre_%d"%k,(width-1.4,.9,.45),(x,face_y-.55,zz),door_mat,bevel_mm=1)
        s.rotation_euler[0]=math.radians(-40)        # slats tilt down-out like stamped louvres


def tall(p):
    o=root("garage_cabinet_tall");w=p["width"];d=p["depth"];h=p["height"];m=p["body"];door=p["door"];n=p["shelves"]
    base=9;t=2.0
    yh=-d/2                      # front of the bar pulls
    yd0=-d/2+3.2                 # door front face
    yc0=-d/2+5.1                 # carcass front edge (doors overlap it by 1 mm)
    cd=d/2-yc0;yc=(yc0+d/2)/2    # carcass depth and centre
    # ---- carcass --------------------------------------------------------------------
    for sx,name in ((-1,"left"),(1,"right")):
        cube(o,"upright_side_"+name,(t,cd,h-base),(sx*(w/2-t/2),yc,(h+base)/2),m,1.5)
    for z,name in ((base+1.2,"bottom"),(h-1.2,"top")):
        cube(o,"carcass_"+name,(w-2*t,cd,2.4),(0,yc,z),m,1)
    cube(o,"full_back_panel",(w-2*t,1.4,h-base-4.8),(0,d/2-.7,(h+base)/2),m,.5)
    cube(o,"toe_kick_plinth",(w-2*t-14,1.6,base-2),(0,yc0+9,2+(base-2)/2),"metal_dark",.8)
    for i in range(n):
        z=base+2.4+(h-base-4.8)*(i+1)/(n+1)
        cube(o,"reinforced_shelf_%02d"%i,(w-2*t,cd-2.4,2.0),(0,yc+.5,z),m,.8)
        cube(o,"shelf_stiffener_%02d"%i,(w-2*t,2.0,3.6),(0,yc0+2.2,z-1.4),m,.6)
    for s,side in ((-1,"left"),(1,"right")):
        for j,y in enumerate((yc0+5,d/2-5)):
            cylinder(o,"levelling_foot_%s_%d"%(side,j),2.4,1.2,(s*(w/2-5),y,.6),"rubber_black",24,.4)
            cylinder(o,"levelling_stem_%s_%d"%(side,j),.8,base-1.0,(s*(w/2-5),y,(1.0+base)/2),"stainless",16,.2)
    # ---- doors (full overlay, 3 mm reveals) -----------------------------------------
    dw=w/2-.3;hd=h-base-.6;zc=(h+base)/2;dt=yd0+1.0
    hz=h*.52
    lo_v=base+14;hi_v=h-16
    for s,side in ((-1,"left"),(1,"right")):
        x=s*(dw/2+.2)
        cube(o,"front_door_"+side,(dw,2.0,hd),(x,dt,zc),door,1.5)
        # stamped raised centre panel between the vent banks
        pz0=lo_v+7;pz1=hi_v-7
        cube(o,"door_panel_"+side,(dw-11,.5,pz1-pz0),(x,yd0-.15,(pz0+pz1)/2),door,2)
        _vent(o,"door_vent_upper_"+side,x,hi_v,dw*.56,yd0,door)
        _vent(o,"door_vent_lower_"+side,x,lo_v,dw*.56,yd0,door)
        # solid bar pull on two standoffs at the meeting stiles
        hx=s*5.0
        cylinder(o,"door_handle_"+side,.85,32,(hx,yh+.85,hz),"stainless",24,1.5)
        for k,zz in enumerate((hz-12.5,hz+12.5)):
            st=cylinder(o,"door_handle_%s_standoff_%d"%(side,k),.6,yd0-yh-.6,(hx,(yh+.85+yd0+.2)/2,zz),"stainless",16,.3)
            st.rotation_euler[0]=math.pi/2
    # flush lock cylinder in the right door, above its pull
    lk=cylinder(o,"cabinet_lock_cylinder",1.4,.5,(3.2,yd0-.1,hz+21),"stainless",32,.8)
    lk.rotation_euler[0]=math.pi/2
    cube(o,"cabinet_lock_keyway",(.25,.3,1.3),(3.2,yd0-.35,hz+21),"rubber_black",0)
    set_dynamic(o,support_surfaces=[{"name":"shelves","kind":"storage","surface_height_cm":round(base+2.4+(h-base-4.8)/(n+1)+1.0,2),"size_cm":[w-2*t,cd-2.4],"center_cm":[0,yc+.5,round(base+2.4+(h-base-4.8)/(n+1)+1.0,2)],"max_load_kg":25}],
                component_rules={"fixed_parts":["full_back_panel","front_door_left","front_door_right"],
                                 "repeat_modules":["reinforced_shelf_%02d"%i for i in range(n)],
                                 "door_details":["door_panel","door_vent_upper","door_vent_lower","door_handle","cabinet_lock_cylinder"],
                                 "material_slots":{"body":"powder_coat_lacquer_or_metal","doors":"metal_or_lacquer","handles":"stainless"},
                                 "anchor_rules":{"tipover_anchors_required":True}})
    return o


def install(register):
    p={"width":number("width",105,82,130,"Garage cabinet outside width"),"depth":number("depth",55,48,67,"Cabinet overall depth including door pulls"),"height":number("height",187,170,210,"Outside height"),"shelves":{"type":"integer","default":4,"minimum":3,"maximum":6,"description":"True internal reinforced shelves","unit":"count"},"body":choice("lacquer_cream",("metal_dark","lacquer_sage","lacquer_cream"),"Cabinet carcass"),"door":choice("lacquer_sage",("lacquer_sage","metal_dark","lacquer_cream"),"Front door panels")}
    md={"bbox_cm":{"min":[-52.5,-27.5,0],"max":[52.5,27.5,187],"size":[105,55,187]},"mount":"floor","role":"storage","clearance_cm":{"front":100,"behind":10},"support_surfaces":[],"description":"Workshop utility cabinet: cream powder-coat carcass, two sage full-overlay doors with stamped panels, louvred vents, bar pulls and flush lock, internal reinforced shelves and levelling feet; real load certification excluded."}
    register("garage_cabinet","tall",tall,p,md,[{"relation":"floor","description":"Install on level floor and use wall anti-tip anchoring."}],catalog_label_params=["width","height","shelves"])
