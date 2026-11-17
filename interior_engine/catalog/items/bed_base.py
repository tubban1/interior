"""Slatted adjustable double bed base: six height-adjustable telescoping legs and a three-section
slat deck (foot / seat / head) whose hinged head section is raised by a motor-driven actuator."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items.lamp import rod,tube

HEAD_TILT=math.radians(14)   # raised back-rest angle shown in the catalogue pose
SLATS=(5,4,5)                # foot / seat / head

def _leg(o,tag,x,y,H,mat,sx):
 """Telescoping leg of total height H under the frame: glide, inner tube, outer sleeve, lock collar + knob."""
 cylinder(o,"leg_glide_"+tag,3.4,1.4,(x,y,.7),"rubber_black",24,.6)
 cube(o,"telescoping_inner_"+tag,(4.4,4.4,H*.55),(x,y,1.0+H*.275),mat,1.0)
 cube(o,"telescoping_outer_"+tag,(6.2,6.2,H*.56+.4),(x,y,H*.44+(H*.56+.4)/2),mat,1.3)
 cube(o,"height_lock_"+tag,(7.6,7.6,2.4),(x,y,H*.44+1.2),mat,.9)
 rod(o,"lock_knob_"+tag,(x+sx*3.6,y,H*.44+1.2),(x+sx*5.4,y,H*.44+1.2),1.3,1.5,mat,20,.3)

def adjustable(p):
 o=root("bed_base_adjustable");w=p["width"];l=p["length"];h=p["height"];m=p["frame"];sl=p["slats"];r=p["risers"]
 zf=h-6            # top of the fixed frame; the deck sections lie on it
 H=zf-10           # leg height = underside of the frame
 for side,v in (("left",-1),("right",1)):
  cube(o,"side_stringer_"+side,(5,l,10),(v*(w/2-2.5),0,zf-5),m,2.5)
 for side,v in (("foot",-1),("head",1)):
  cube(o,"end_brace_"+side,(w-9.4,5,10),(0,v*(l/2-2.7),zf-5),m,2.5)
 cube(o,"central_load_rail",(5,l-9.8,7),(0,0,zf-6.5),m,1.5)
 # six telescoping legs: four corners + two under the central load rail
 for i,sx in enumerate((-1,1)):
  for j,sy in enumerate((-1,1)):
   _leg(o,"%d_%d"%(i,j),sx*(w/2-6),sy*(l/2-6),H,r,sx)
 for j,sy in enumerate((-1,1)):
  _leg(o,"mid_%d"%j,0,sy*l*.25,H,r,1)
 # articulated deck: each section = two side rails carrying its own slats; pivot on the rail axis
 zh=h-4;yA=-l*.10;yB=l*.14
 sections=(("foot",-l/2+3,yA-1,SLATS[0],0.0),("seat",yA+1,yB-1,SLATS[1],0.0),("head",yB+1,l/2-3,SLATS[2],HEAD_TILT))
 idx=0
 for name,y0,y1,n,ang in sections:
  L=y1-y0;yp=y0-1;ca,sa=math.cos(ang),math.sin(ang)
  def place(part,size,x,sd,t,mat,bev):
   ob=cube(o,part,size,(x,yp+sd*ca-t*sa,zh+sd*sa+t*ca),mat,bev)
   ob.rotation_euler[0]=ang
   return ob
  for side,v in (("left",-1),("right",1)):
   place("deck_rail_%s_%s"%(name,side),(4,L,4.3),v*(w/2-2.5),1+L/2,-.15,m,1.5)
  for i in range(n):
   place("support_slat_%02d"%idx,(w-2,7,2.2),0,1+3.5+i*(L-7)/(n-1),2.9,sl,1);idx+=1
 # hinge knuckles on both articulation lines
 for name,yh in (("foot",yA),("head",yB)):
  for side,v in (("left",-1),("right",1)):
   rod(o,"section_hinge_%s_%s"%(name,side),(v*(w/2-5.0),yh,zh),(v*(w/2-.15),yh,zh),2.3,2.3,r,24,.3)
 # head lift: torque tube between the head rails, motor on the central rail, two-stage actuator
 Lh=l/2-3-(yB+1);sd=1+Lh*.5
 yt=yB+sd*math.cos(HEAD_TILT);zt=zh+sd*math.sin(HEAD_TILT)
 rod(o,"head_lift_tube",(-(w/2-4.2),yt,zt),(w/2-4.2,yt,zt),1.5,1.5,r,24,.2)
 cube(o,"lift_motor_housing",(15,24,9.5),(0,yB-20,zf-6.2),"vinyl_charcoal",6)
 ax=4.6;a0=(ax,yB-9,zf-4);a1=(ax,yt,zt)
 mid=lambda f:tuple(a0[k]+(a1[k]-a0[k])*f for k in range(3))
 rod(o,"lift_actuator_body",a0,mid(.56),2.0,2.0,r,24,.3)
 rod(o,"lift_actuator_rod",mid(.5),a1,1.1,1.1,"stainless",20,.2)
 # mattress retainer bar on the foot slat
 yr=-l/2+6.5
 tube(o,"mattress_retainer",[(-22,yr,h-1.2),(-22,yr,h+4.5),(-20.5,yr,h+6),(20.5,yr,h+6),(22,yr,h+4.5),(22,yr,h-1.2)],6,r)
 count=sum(SLATS)
 set_dynamic(o,support_surfaces=[{"name":"slats","kind":"bed_base","surface_height_cm":h,"size_cm":[w-9,l-9],"center_cm":[0,0,h],"max_load_kg":200}],component_rules={"fixed_parts":["central_load_rail","lift_motor_housing"],"repeat_modules":["support_slat_%02d"%i for i in range(count)],"reposition_supports":["telescoping_outer_0_0","telescoping_outer_0_1","telescoping_outer_1_0","telescoping_outer_1_1","telescoping_outer_mid_0","telescoping_outer_mid_1"],"hinged_sections":{"head_tilt_deg":round(math.degrees(HEAD_TILT),1),"hinge_y_cm":[round(yA,2),round(yB,2)]},"material_slots":{"frame":"wood","slats":"wood","height_risers":"metal"}})
 return o
def install(register):
 p={"width":number("width",160,120,200,"Slatted mattress-support width"),"length":number("length",200,190,220,"Bed outside length"),"height":number("height",35,26,47,"Slat deck adjustable elevation"),"frame":choice("walnut",("walnut","oak","dark_wood"),"Surround rails"),"slats":choice("oak",("oak","walnut"),"Independent fixed-thickness slats"),"risers":choice("metal_dark",("metal_dark","stainless"),"Telescoping leg pieces")}
 md={"bbox_cm":{"min":[-80,-100,0],"max":[80,100,51.6],"size":[160,200,51.6]},"mount":"floor","role":"sleeping","clearance_cm":{"front":40,"side":45,"behind":15},"support_surfaces":[],"description":"Slatted adjustable bed base: six telescoping height-adjustable legs with lock collars, central bearer, fourteen slats on three hinged deck sections and a motor-driven actuator that raises the head section (shown raised); load capacity illustrative only."}
 register("bed_base","adjustable",adjustable,p,md,[{"relation":"floor","description":"Support on level floor with mattress above and ventilation underneath."}],catalog_label_params=["width","length","height"])
