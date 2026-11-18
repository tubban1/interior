"""Slatted adjustable double bed base: six height-adjustable telescoping legs under a solid wooden
surround, and a three-section slat deck (foot / seat / head) carried inside it on hinged inner
rails. The hinged head section is driven by a motor and linear actuator; the catalogue pose is
FLAT (head tilt 0) so a mattress lies level on the slats at the reported support height."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items.lamp import rod
from interior_engine.catalog.items.tableware import material_variant,use_material

HEAD_TILT=0.0                # catalogue pose: flat deck (the head section is hinged and motor-driven)
SLATS=(5,4,5)                # foot / seat / head
RAIL_T=4.0                   # surround rail thickness
RAIL_H=12.0                  # surround rail height
SLAT_W=8.0;SLAT_T=2.2
SLAT_RAMP={"oak":("#8F6338","#DDB888"),"walnut":("#4A301D","#93694C")}

def _leg(o,tag,x,y,H,mat,sx):
 """Telescoping leg of total height H under the frame: glide, inner tube, outer sleeve, lock collar + knob."""
 cylinder(o,"leg_glide_"+tag,3.4,1.4,(x,y,.7),"rubber_black",24,.6)
 cube(o,"telescoping_inner_"+tag,(4.4,4.4,H*.55),(x,y,1.0+H*.275),mat,1.0)
 cube(o,"telescoping_outer_"+tag,(6.2,6.2,H*.56+.4),(x,y,H*.44+(H*.56+.4)/2),mat,1.3)
 cube(o,"height_lock_"+tag,(7.6,7.6,2.4),(x,y,H*.44+1.2),mat,.9)
 rod(o,"lock_knob_"+tag,(x+sx*3.6,y,H*.44+1.2),(x+sx*5.4,y,H*.44+1.2),1.3,1.5,mat,20,.3)

def adjustable(p):
 o=root("bed_base_adjustable");w=p["width"];l=p["length"];h=p["height"];m=p["frame"];sl=p["slats"];r=p["risers"]
 # ---- fixed surround: four solid rails, top 1 cm below the slat surface, standing on the legs
 zb=h-1-RAIL_H     # underside of the surround = top of the legs
 zr=zb+RAIL_H/2
 for side,v in (("left",-1),("right",1)):
  cube(o,"side_stringer_"+side,(RAIL_T,l,RAIL_H),(v*(w/2-RAIL_T/2),0,zr),m,2.5)
 for side,v in (("foot",-1),("head",1)):
  cube(o,"end_brace_"+side,(w-2*RAIL_T+.2,RAIL_T,RAIL_H),(0,v*(l/2-RAIL_T/2),zr),m,2.5)
 # central bearer between the end rails, and four cross beams that carry the deck sections
 zc=h-7.2          # top of the cross beams = seat of the inner deck rails
 cube(o,"central_load_rail",(5,l-2*RAIL_T+.2,zc-.4-zb),(0,0,(zb+zc-.4)/2+.15),m,1.5)
 # slat layout: one uniform pitch over the whole deck, hinge lines fall in the gaps
 y0=-l/2+RAIL_T+.6;y1=l/2-RAIL_T-.6;n=sum(SLATS)
 pitch=(y1-y0-SLAT_W)/(n-1)
 yA=y0+SLAT_W/2+(SLATS[0]-.5)*pitch
 yB=y0+SLAT_W/2+(SLATS[0]+SLATS[1]-.5)*pitch
 for name,yc in (("foot",-l/2+25),("foot_hinge",yA),("head_hinge",yB),("head",l/2-25)):
  cube(o,"deck_cross_beam_"+name,(w-2*RAIL_T+.2,4.5,5.0),(0,yc,zc-2.5),m,1.5)
 # corner blocks inside the surround take the corner legs
 H=zb;cx=w/2-RAIL_T-4.3;cy=l/2-RAIL_T-4.3
 for i,sx in enumerate((-1,1)):
  for j,sy in enumerate((-1,1)):
   cube(o,"corner_block_%d_%d"%(i,j),(9,9,5),(sx*cx,sy*cy,zb+2.8),m,1.5)
   _leg(o,"%d_%d"%(i,j),sx*cx,sy*cy,H,r,sx)
 for j,sy in enumerate((-1,1)):
  _leg(o,"mid_%d"%j,0,sy*l*.25,H,r,1)
 # ---- articulated deck: each section = two inner rails resting on the cross beams, slats on top
 xi=w/2-RAIL_T-.6-1.3          # inner rail centre (2.6 wide, 6 mm clear of the surround)
 sections=(("foot",y0,yA-.3),("seat",yA+.3,yB-.3),("head",yB+.3,y1))
 for name,ya,yb in sections:
  for side,v in (("left",-1),("right",1)):
   cube(o,"deck_rail_%s_%s"%(name,side),(2.6,yb-ya,5.2),(v*xi,(ya+yb)/2,h-4.7),m,1.2)
 slat_mat=material_variant(sl,"bed_slat_"+sl,ramp=SLAT_RAMP[sl]) if sl in SLAT_RAMP else None
 for i in range(n):
  s=cube(o,"support_slat_%02d"%i,(2*(xi+1.3),SLAT_W,SLAT_T),(0,y0+SLAT_W/2+i*pitch,h-SLAT_T/2),sl,1.5)
  if slat_mat is not None:use_material(s,slat_mat)
 # hinges on both articulation lines: strap plate across the joint + barrel on each inner rail
 for name,yh in (("foot",yA),("head",yB)):
  for side,v in (("left",-1),("right",1)):
   cube(o,"hinge_plate_%s_%s"%(name,side),(2.2,min(5.4,pitch-SLAT_W-.6),.4),(v*xi,yh,h-1.95),r,.8)
   rod(o,"section_hinge_%s_%s"%(name,side),(v*(xi-1.6),yh,h-2.6),(v*(xi+1.6),yh,h-2.6),1.05,1.05,r,24,.25)
 # ---- head lift: cross tube between the head rails, motor on the central bearer, linear actuator
 yt=yB+26;zt=h-5.0
 rod(o,"head_lift_tube",(-(xi-.9),yt,zt),(xi-.9,yt,zt),1.3,1.3,r,24,.2)
 cube(o,"lift_clevis",(3.4,3.6,3.4),(0,yt,zt),r,1.0)
 ym=yB-22
 cube(o,"lift_motor_housing",(14,22,10.5),(0,ym,h-9.25),"vinyl_charcoal",6)
 a0=(0,ym+10,h-5.7);a1=(0,yt,zt)
 mid=lambda f:tuple(a0[k]+(a1[k]-a0[k])*f for k in range(3))
 rod(o,"lift_actuator_body",a0,mid(.6),1.4,1.4,r,24,.3)
 rod(o,"lift_actuator_rod",mid(.55),a1,.85,.85,"stainless",20,.2)
 set_dynamic(o,support_surfaces=[{"name":"slats","kind":"bed_base","surface_height_cm":h,"size_cm":[w-9,l-9],"center_cm":[0,0,h],"max_load_kg":200}],component_rules={"fixed_parts":["central_load_rail","lift_motor_housing"],"repeat_modules":["support_slat_%02d"%i for i in range(n)],"reposition_supports":["telescoping_outer_0_0","telescoping_outer_0_1","telescoping_outer_1_0","telescoping_outer_1_1","telescoping_outer_mid_0","telescoping_outer_mid_1"],"hinged_sections":{"head_tilt_deg":round(math.degrees(HEAD_TILT),1),"hinge_y_cm":[round(yA,2),round(yB,2)]},"material_slots":{"frame":"wood","slats":"wood","height_risers":"metal"}})
 return o
def install(register):
 p={"width":number("width",160,120,200,"Slatted mattress-support width"),"length":number("length",200,190,220,"Bed outside length"),"height":number("height",35,26,47,"Slat deck adjustable elevation"),"frame":choice("walnut",("walnut","oak","dark_wood"),"Surround rails"),"slats":choice("oak",("oak","walnut"),"Independent fixed-thickness slats"),"risers":choice("metal_dark",("metal_dark","stainless"),"Telescoping leg pieces")}
 md={"bbox_cm":{"min":[-80,-100,0],"max":[80,100,35],"size":[160,200,35]},"mount":"floor","role":"sleeping","clearance_cm":{"front":40,"side":45,"behind":15},"support_surfaces":[],"description":"Slatted adjustable bed base: six telescoping height-adjustable legs with lock collars, solid surround with central bearer, fourteen slats on three hinged deck sections and a motor-driven actuator for the head section (shown flat, ready for a mattress); load capacity illustrative only."}
 register("bed_base","adjustable",adjustable,p,md,[{"relation":"floor","description":"Support on level floor with mattress above and ventilation underneath."}],catalog_label_params=["width","length","height"])
