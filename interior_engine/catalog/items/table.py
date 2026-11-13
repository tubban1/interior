"""Individually exported parametric tables; all dimensions in centimetres."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,tapered_leg,line
from interior_engine.catalog.registry import number,choice

def round_table(p):
    o=root("table_round")
    d,h=p["diameter"],p["height"];wood=p["wood"]
    cylinder(o,"circular_top",d/2,3.2,(0,0,h-1.6),wood,96,3)
    cylinder(o,"underside_apron",d*.385,2.4,(0,0,h-4.6),wood,64,2)
    if p["base"]=="pedestal":
        cylinder(o,"pedestal_column",d*.065,h-9,(0,0,(h-9)/2+3),wood,32,3)
        cylinder(o,"pedestal_foot",d*.30,3.5,(0,0,1.75),wood,64,3)
        # 2026-11-11 P2: the ribs were exactly flush with the foot disc (coplanar tops rendered as
        # black slots) and poked past its rim; now a raised cross brace sitting on the disc.
        for a in range(4):
            x=math.cos(a*math.pi/2)*d*.155;y=math.sin(a*math.pi/2)*d*.155
            cube(o,"foot_rib_%d"%a,(d*.27,3.6,2.4),(x,y,3.5+1.2-.2),wood,2.5).rotation_euler[2]=a*math.pi/2
    else:
        r=d*.5-9
        for i,a in enumerate((45,135,225,315)):
            x=r*math.cos(math.radians(a));y=r*math.sin(math.radians(a))
            tapered_leg(o,"tapered_leg_%d"%i,5.8,3.2,h-4.4,(x,y,(h-4.4)/2),wood)
    return o

def rect_table(p):
    o=root("table_rect")
    w,d,h=p["width"],p["depth"],p["height"];wood=p["wood"]
    cube(o,"top",(w,d,3.6),(0,0,h-1.8),wood,3.5)
    for i,x in enumerate((-w/2+8,w/2-8)):
        for j,y in enumerate((-d/2+8,d/2-8)):
            tapered_leg(o,"leg_%d_%d"%(i,j),5.5,3.2,h-6,(x,y,(h-6)/2),wood)
    for j,y in enumerate((-d/2+5.5,d/2-5.5)):
        cube(o,"long_apron_%d"%j,(w-14,2.4,8),(0,y,h-7),wood,2)
    for i,x in enumerate((-w/2+5.5,w/2-5.5)):
        cube(o,"short_apron_%d"%i,(2.4,d-14,8),(x,0,h-7),wood,2)
    return o

def drop_leaf(p):
    o=root("table_drop_leaf")
    w,d,h=p["width"],p["depth"],p["height"];wood=p["wood"];state=p["leaf_state"]
    wing=min(25,w*.20)
    body=w-2*wing
    cube(o,"fixed_center_leaf",(body,d,3.3),(0,0,h-1.65),wood,3)
    for s,name in ((-1,"left"),(1,"right")):
        opened=(state=="both_open" or state=="left_open" and s==-1 or state=="right_open" and s==1)
        panel=cube(o,name+"_hinged_leaf",(wing,d,3.0),(s*(body/2+wing/2),0,h-1.65),wood,2.4)
        if not opened:
            # Swing downward about the hinge, with outward edge hanging below tabletop.
            panel.location.x=s*(body/2+1.5)/100
            panel.location.z=(h-1.65-wing/2)/100
            panel.rotation_euler[1]=s*math.pi/2
        line(o,name+"_brass_hinge",[ (s*(body/2-1),-d/2+8,h-3.5),(s*(body/2-1),d/2-8,h-3.5)],1.5,"brass")
    for i,x in enumerate((-body/2+7,body/2-7)):
        for j,y in enumerate((-d/2+7,d/2-7)):
            tapered_leg(o,"leg_%d_%d"%(i,j),5,3,h-5,(x,y,(h-5)/2),wood)
    cube(o,"central_underframe",(body-10,3,7),(0,0,h-7),wood,2)
    # 2026-11-11 P2 (audit: check support of the opened leaves): end aprons between the legs carry a
    # pivoting fly bracket that swings out under each opened leaf (folded flat against the apron
    # when the leaf is down). A wooden pivot block shows the joint.
    for s,name in ((-1,"left"),(1,"right")):
        xa=s*(body/2-6.2)
        cube(o,name+"_end_apron",(2.2,d-19,7),(xa,0,h-7),wood,2)
        opened=(state=="both_open" or state=="left_open" and s==-1 or state=="right_open" and s==1)
        if opened:
            L=wing*.78+6
            cube(o,name+"_fly_bracket",(L,2.2,5.5),(xa+s*(L/2-1.1),-3.4,h-3.3-2.75),wood,1.5)
        else:
            cube(o,name+"_fly_bracket",(2.0,14,5.5),(xa-s*2.1,-3.4-6,h-3.3-2.75),wood,1.5)
        cube(o,name+"_bracket_pivot",(4.2,4.2,1.8),(xa-s*1.0,-3.4,h-3.3-.9),wood,1.2)
    return o

def square_table(p):
    """Square table with four clean tapered legs and visible rail joinery.

    Distinct construction rather than a rectangular parameter alias.
    """
    o=root("table_square")
    side,h=p["side"],p["height"];wood=p["wood"]
    cube(o,"square_top",(side,side,3.8),(0,0,h-1.9),wood,3.5)
    for i,x in enumerate((-side/2+7.5,side/2-7.5)):
        for j,y in enumerate((-side/2+7.5,side/2-7.5)):
            tapered_leg(o,"corner_leg_%d_%d"%(i,j),5.7,3.1,h-5,(x,y,(h-5)/2),wood)
    for i,y in enumerate((-side/2+6,side/2-6)):
        cube(o,"front_back_stretcher_%d"%i,(side-17,2.9,7),(0,y,h-7),wood,1.3)
    for i,x in enumerate((-side/2+6,side/2-6)):
        cube(o,"side_stretcher_%d"%i,(2.9,side-17,7),(x,0,h-7),wood,1.3)
    return o

def oval_table(p):
    """Elliptical top with rounded perimeter and paired trestle supports."""
    o=root("table_oval")
    w,d,h=p["width"],p["depth"],p["height"];wood=p["wood"]
    top=cylinder(o,"true_ellipse_top",w/2,3.8,(0,0,h-1.9),wood,96,2.5)
    top.scale.y=d/w
    apron=cylinder(o,"underside_oval_frame",(w-10)/2,3.1,(0,0,h-5.5),wood,96,2)
    apron.scale.y=(d-10)/(w-10)
    for i,x in enumerate((-w*.29,w*.29)):
        cube(o,"trestle_support_%d"%i,(8,d*.57,h-8.5),(x,0,(h-8.5)/2+2),wood,3)
        cube(o,"trestle_foot_%d"%i,(15,d*.67,4),(x,0,2),wood,4)
    cube(o,"middle_joiner",(w*.58+6,5.0,5.0),(0,0,h*.34),wood,2.5)
    for side in (-1,1):
        cube(o,"mortise_joint_cover_%s"%("l" if side<0 else "r"),
             (7,8.5,8.5),(side*w*.29,0,h*.34),wood,1.8)
    return o

def extendable_table(p):
    """Two real movable halves, stored leaf and telescoping supports."""
    o=root("table_extendable")
    w,d,h=p["width"],p["depth"],p["height"];wood=p["wood"]
    extra=p["extension_length"] if p["extended"] else 0
    half=w/2
    for side,label in ((-1,"left"),(1,"right")):
        center=side*(half/2+extra/2)
        cube(o,label+"_movable_top",(half-.25,d,3.8),
             (center,0,h-1.9),wood,3)
        for y,name in ((-d/2+8,"front"),(d/2-8,"rear")):
            cube(o,label+"_"+name+"_leg",(5.6,5.6,h-5),
                 (side*(w/2-8+extra/2),y,(h-5)/2),wood,2.5)
    if p["extended"]:
        cube(o,"inset_center_extension_leaf",(extra-.15,d,3.8),
             (0,0,h-1.9),wood,3)
        line(o,"leaf_joinery_left",[(-extra/2, -d/2+3,h-1.9),
                                    (-extra/2,d/2-3,h-1.9)],.9,"brass")
        line(o,"leaf_joinery_right",[(extra/2,-d/2+3,h-1.9),
                                     (extra/2,d/2-3,h-1.9)],.9,"brass")
    else:
        cube(o,"stowed_extension_leaf",(extra or 34,d*.55,2.5),
             (0,0,h-15),wood,2)
    for y,tag in ((-d/2+8,"front"),(d/2-8,"rear")):
        cube(o,tag+"_telescoping_apron",(w+extra-19,3.8,10),
             (0,y,h-10),wood,1.8)
        cube(o,tag+"_inner_slide",(w*.68+extra,2.4,3.4),
             (0,y,h-16),wood,1.1)
    for xx in (-extra*.25,extra*.25):
        cube(o,"mid_leaf_cross_support_%s"%("l" if xx<0 else "r"),
             (4.8,d*.72,7.0),(xx,0,h-11),wood,1.5)
    return o

def install(register):
    def meta(w,d,h):
        return {"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":"floor","clearance_cm":{"perimeter":75},"support_surfaces":[{"name":"table_top","max_load_kg":40,"surface_height_cm":h}],"role":"dining","description":"A standalone wood table with real joinery-inspired details"}
    rule=[{"relation":"zone","description":"Use dining zone; keep 75 cm chair pullback corridor","room_functions":["dining","living","multi_use"]},{"relation":"floor","description":"Four-point or pedestal support on floor"}]
    register("table","round",round_table,{"diameter":number("diameter",112,78,155,"Top diameter"),"height":number("height",75,65,82,"Table height"),"base":choice("pedestal",["pedestal","four_legs"],"Underframe"),"wood":choice("oak",["oak","walnut"],"Wood finish")},meta(112,112,75),rule)
    register("table","rect",rect_table,{"width":number("width",160,100,240,"Overall width"),"depth":number("depth",84,65,110,"Overall depth"),"height":number("height",75,65,82,"Table height"),"wood":choice("oak",["oak","walnut"],"Wood finish")},meta(160,84,75),rule)
    register("table","drop_leaf",drop_leaf,{"width":number("width",140,100,180,"Fully opened width"),"depth":number("depth",78,62,100,"Overall depth"),"height":number("height",74,67,82,"Top height"),"leaf_state":choice("both_open",["both_open","left_open","right_open","closed"],"Open hinged panel selection"),"wood":choice("oak",["oak","walnut"],"Wood finish")},meta(140,78,74),rule)
    register("table","square",square_table,{"side":number("side",90,65,125,"Square tabletop side"),"height":number("height",74,65,82,"Top height"),"wood":choice("oak",["oak","walnut"],"Wood finish")},meta(90,90,74),rule)
    register("table","oval",oval_table,{"width":number("width",182,130,240,"Long ellipse axis"),"depth":number("depth",96,70,126,"Short ellipse axis"),"height":number("height",75,65,82,"Top height"),"wood":choice("oak",["oak","walnut"],"Wood finish")},meta(182,96,75),rule)
    register("table","extendable",extendable_table,{"width":number("width",155,110,220,"Closed tabletop width"),"depth":number("depth",85,65,110,"Tabletop depth"),"height":number("height",75,65,82,"Top height"),"extension_length":number("extension_length",40,25,65,"Extra inserted panel width"),"extended":{"type":"boolean","default":True,"description":"Whether middle leaf is fitted","unit":"unitless"},"wood":choice("oak",["oak","walnut"],"Wood finish")},meta(195,85,75),rule)
