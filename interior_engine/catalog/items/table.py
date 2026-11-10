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
        for a in range(4):
            x=math.cos(a*math.pi/2)*d*.17;y=math.sin(a*math.pi/2)*d*.17
            cube(o,"foot_rib_%d"%a,(d*.29,4,3.5),(x,y,1.75),wood,2).rotation_euler[2]=a*math.pi/2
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
    return o

def install(register):
    def meta(w,d,h):
        return {"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":"floor","clearance_cm":{"perimeter":75},"support_surfaces":[{"name":"table_top","max_load_kg":40,"surface_height_cm":h}],"role":"dining","description":"A standalone wood table with real joinery-inspired details"}
    rule=[{"relation":"zone","description":"Use dining zone; keep 75 cm chair pullback corridor","room_functions":["dining","living","multi_use"]},{"relation":"floor","description":"Four-point or pedestal support on floor"}]
    register("table","round",round_table,{"diameter":number("diameter",112,78,155,"Top diameter"),"height":number("height",75,65,82,"Table height"),"base":choice("pedestal",["pedestal","four_legs"],"Underframe"),"wood":choice("oak",["oak","walnut"],"Wood finish")},meta(112,112,75),rule)
    register("table","rect",rect_table,{"width":number("width",160,100,240,"Overall width"),"depth":number("depth",84,65,110,"Overall depth"),"height":number("height",75,65,82,"Table height"),"wood":choice("oak",["oak","walnut"],"Wood finish")},meta(160,84,75),rule)
    register("table","drop_leaf",drop_leaf,{"width":number("width",140,100,180,"Fully opened width"),"depth":number("depth",78,62,100,"Overall depth"),"height":number("height",74,67,82,"Top height"),"leaf_state":choice("both_open",["both_open","left_open","right_open","closed"],"Open hinged panel selection"),"wood":choice("oak",["oak","walnut"],"Wood finish")},meta(140,78,74),rule)
