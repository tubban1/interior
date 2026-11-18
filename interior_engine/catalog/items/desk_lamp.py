"""Gooseneck desk lamp with smooth curved flexible stem, socketed tilted cone shade and weighted base."""
import math
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items.lamp import lathe,ring,rod,_round
from interior_engine.catalog.items._casework import set_dynamic

TILT=math.radians(25)   # shade axis leans back toward the stem; the opening faces down and forward
SHADE_L=14.0            # shade length along its axis (opening rim -> top cap)
COLLAR=3.0              # head socket collar length above the shade cap


def _catmull(pts,per=10):
 """Smooth Catmull-Rom through 3D control points (cm)."""
 P=[pts[0]]+list(pts)+[pts[-1]];out=[]
 for k in range(len(pts)-1):
  p0,p1,p2,p3=P[k],P[k+1],P[k+2],P[k+3]
  for i in range(per):
   t=i/per
   out.append(tuple(.5*((2*p1[c])+(-p0[c]+p2[c])*t+(2*p0[c]-5*p1[c]+4*p2[c]-p3[c])*t*t
                        +(-p0[c]+3*p1[c]-3*p2[c]+p3[c])*t**3) for c in range(3)))
 out.append(tuple(pts[-1]));return out


def _head(p):
 """Opening centre O, shade axis a (opening -> cap) and collar top S of the default geometry."""
 h=p["height"];reach=p["reach"]
 a=(-math.sin(TILT),0.0,math.cos(TILT))
 # collar top sits at ~83 % of the lamp height; the opening centre follows from the axis
 S_z=h*.83
 O=(reach*.92,0.0,S_z-(SHADE_L+COLLAR)*a[2])
 S=tuple(O[i]+(SHADE_L+COLLAR)*a[i] for i in range(3))
 return O,a,S


def _place(ob,O):
 """Lathe parts are built around local +Z; tilt them onto the shade axis at opening centre O."""
 ob.rotation_euler=(0.0,-TILT,0.0);ob.location=tuple(v/100 for v in O)
 return ob


def gooseneck(p):
 # 2026-11-17 repair r4 (coarse 5-point polyline neck with 3 hard kinks, neck stuck into the
 # side of a solid cone with no socket, cord stub ending in mid-air, plain disc base): smooth
 # Catmull-Rom gooseneck with brass ferrules at both ends, a hollow spun shade (real wall
 # thickness, rolled rim, visible lamp holder and opal bulb inside) on a head socket collar
 # aligned with the shade axis, a turned weighted base with rubber pad and push switch, and a
 # cord that leaves the base through a strain-relief grommet, lies on the desk and ends in a plug.
 o=root("desk_lamp_gooseneck");h=p["height"];body=p["housing"];metal=p["neck"]
 R=p["base_diameter"]/2;rs=p["shade_diameter"]/2;rt=rs*.30
 # --- weighted base: turned body on a recessed rubber pad
 lathe(o,"weighted_desk_foot",_round([(0,.35),(R,.35),(R,2.4),(R*.93,3.4),(R*.6,3.9),(0,4.0)],.5,4),body,96)
 lathe(o,"rubber_foot_pad",[(0,0),(R-1.2,0),(R-1.2,.5),(0,.5)],"rubber_black",64)
 # push switch on the front (-Y) slope of the base, button sunk 0.5 cm into the body
 lathe(o,"lower_switch_disc",_round([(0,3.3),(1.0,3.3),(1.0,4.5),(0,4.6)],.25,3),"brass",32).location=(0,-R*.6/100,0)
 # --- stem ferrule and smooth gooseneck
 rod(o,"stem_ferrule",(0,0,3.2),(0,0,7.5),1.45,1.05,metal,32,.3)
 O,a,S=_head(p)
 down=(-a[0],0.0,-a[2])                       # travel direction where the neck enters the collar
 peak=h-.78                                   # neck radius .7 cm + spline overshoot -> crown at the lamp height
 ctrl=[(0,0,3.6),(0,0,h*.40),(.8,0,h*.70),(S[0]*.20,0,h*.92),(S[0]*.46,0,peak),
       (S[0]*.73,0,peak-1.4),(S[0]-3*down[0],0,S[2]-3*down[2]),S,
       (S[0]+1.5*down[0],0,S[2]+1.5*down[2])]
 line(o,"true_bent_gooseneck",_catmull(ctrl),7,metal)
 # --- head: socket collar on the shade axis, hollow shade, rim bead, lamp holder and bulb
 T=tuple(O[i]+SHADE_L*a[i] for i in range(3))
 rod(o,"head_socket_collar",tuple(T[i]-.6*a[i] for i in range(3)),S,1.7,1.3,metal,32,.3)
 t=.4
 # closed section, counter-clockwise: inner cap centre -> inner wall down -> rim -> outer wall up
 shade=[(0,SHADE_L-t),(rt-.35,SHADE_L-t),(rs-t,0),(rs,0),(rt,SHADE_L),(0,SHADE_L)]
 _place(lathe(o,"tapered_lamp_shade",shade,body,96),O)
 _place(ring(o,"shade_rim_bead",rs-.2,0,.3,body,96),O)
 _place(lathe(o,"lamp_holder",_round([(0,SHADE_L-2.6),(1.5,SHADE_L-2.6),(1.5,SHADE_L-.2),(0,SHADE_L-.2)],.3,3),"metal_dark",32),O)
 bulb=[(0,SHADE_L-7.6),(1.8,SHADE_L-7.2),(2.6,SHADE_L-6.0),(2.6,SHADE_L-4.8),(1.3,SHADE_L-3.2),(1.0,SHADE_L-2.4),(0,SHADE_L-2.4)]
 _place(lathe(o,"internal_opal_light",_round(bulb,.6,4),p["diffuser"],48),O)
 # --- cord: grommet in the back (-X) wall, drops to the desk and ends in a flat plug
 rod(o,"cord_grommet",(-R+.6,0,1.6),(-R-1.0,0,1.6),.65,.5,"rubber_black",24,.2)
 cord=[(-R-.6,0,1.6),(-R-2.2,0,1.3),(-R-3.6,.4,.45),(-R-7,1.6,.38),(-R-11,2.4,.38),(-R-14.6,2.6,.38)]
 line(o,"strain_relief_cord",_catmull(cord,8),3.5,"cable_dark")
 cube(o,"cord_plug",(3.4,2.0,1.6),(-R-15.6,2.6,.8),"rubber_black",3)
 set_dynamic(o,component_rules={"fixed_parts":["weighted_desk_foot","true_bent_gooseneck","tapered_lamp_shade","internal_opal_light"],"material_slots":{"shade":"metal","stem":"metal","diffuser":"opal_glass"},"anchor_rules":{"lumens_and_electrical_rating_unverified":True}})
 return o
def install(register):
 p={"height":number("height",53,42,70,"Desktop lamp top elevation"),"reach":number("reach",36,25,48,"Gooseneck horizontal head extension"),"shade_diameter":number("shade_diameter",17,13,23,"Conical shade opening diameter"),"base_diameter":number("base_diameter",20,17,27,"Heavy weighted-base footprint"),"housing":choice("lacquer_sage",("lacquer_sage","lacquer_cream","metal_dark"),"Shade and foot colour"),"neck":choice("brass",("brass","metal_dark","stainless"),"Flexible stem colour"),"diffuser":choice("glass_opal",("glass_opal","bulb_opal"),"Bulb/diffuser appearance")}
 md={"bbox_cm":{"min":[-27.3,-10,0],"max":[41.1,10,53],"size":[68.4,20,53]},"mount":"surface","role":"lighting","clearance_cm":{"front":20,"side":10},"support_surfaces":[],"description":"Gooseneck desk reading lamp with smooth curved stem in brass ferrules, socketed hollow tilted shade with lamp holder and opal bulb, weighted base with push switch and a desk-lying cord with plug; not an electrical product."}
 register("desk_lamp","gooseneck",gooseneck,p,md,[{"relation":"on","description":"Set on stable desk near work surface; head overhang needs clearance."}],catalog_label_params=["height","reach","housing"])
