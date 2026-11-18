"""Tripod guitar stand: turned hub, three splayed legs on rubber feet, one continuous U-shaped
foam-sleeved lower cradle, and a straight telescoping mast ending in a foam-padded neck yoke."""
import math
from interior_engine.catalog.modeling import root,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form

def single(p):
 # 2026-11-18 repair r12: simplified to the conventional tripod stand and made symmetric about
 # x=0. The turned round hub sits at the point where all three legs have the same plan length, the
 # mast rises exactly vertically from it, the lower cradle is ONE bent tube passing through the hub
 # (mirror-symmetric arms with upturned lips), and the neck yoke is a bent foam-covered U on a
 # turned collar. Tubes are powder-coated (trim), hub/clamp castings take the body finish, foam has
 # a textured variant. Front is -y. Outer size = width x depth x height (feet reach +-w/2 and
 # +-d/2, yoke foam tops out at h).
 o=root("guitar_stand_single")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 from interior_engine.catalog.items.tableware import material_variant,use_material
 foam=material_variant("rubber_black","guitar_stand_foam_r12",ramp=("#1A1C1F","#383B40"),rough=.95,bump_strength=.55)
 fr=2.6                               # rubber foot radius
 fx,fy=w/2-fr,d/2-fr
 # hub y where the two front legs and the rear leg have equal plan length
 y0=-fx*fx/(4*fy)
 hz=h*.26                             # hub centre height
 cylinder(o,"turned_leg_hub",3.4,7.5,(0,y0,hz),b,32,1.2)
 cylinder(o,"hub_top_cap",2.2,1.2,(0,y0,hz+4.1),b,32,.4)
 feet=[(-fx,-fy),(fx,-fy),(0,fy)]
 for i,(x,y) in enumerate(feet):
  cylinder(o,"rubber_foot_%d"%i,fr,2.4,(x,y,1.2),"rubber_black",32,6)
  dx,dy=x,y-y0;L=math.hypot(dx,dy)
  # leg starts 1.6 cm inside the hub wall, ends inside the foot
  line(o,"splayed_leg_%d"%i,[(dx/L*1.8,y0+dy/L*1.8,hz-2.0),(x,y,1.8)],11,t)
  cylinder(o,"leg_end_cap_%d"%i,1.4,1.0,(x,y,2.6),"rubber_black",24,.3)
 # straight telescoping mast: lower tube, clamp with knob, upper tube, yoke collar
 zc=h-10.0
 zk=hz+(zc-hz)*.45
 line(o,"mast_lower_tube",[(0,y0,hz+3.5),(0,y0,zk+1.0)],13,t)
 cylinder(o,"height_clamp",1.9,3.2,(0,y0,zk),b,32,.6)
 kn=cylinder(o,"clamp_knob_stem",.5,2.6,(0,y0+2.9,zk),t,16,.2);kn.rotation_euler[0]=math.pi/2
 kb=cylinder(o,"clamp_knob",1.3,1.2,(0,y0+4.6,zk),b,24,.4);kb.rotation_euler[0]=math.pi/2
 line(o,"mast_upper_tube",[(0,y0,zk-1.0),(0,y0,zc+.5)],10,t)
 cylinder(o,"yoke_collar",1.7,3.4,(0,y0,zc),b,32,.6)
 # foam U-yoke: rounded bottom bar sits in the collar top, prongs rise to z=h
 yw=3.8;rr=1.3
 use_material(line(o,"padded_neck_yoke",[(-yw,y0,h-rr),(-yw,y0,zc+3.6),(-yw+.6,y0,zc+2.2),(-yw+1.8,y0,zc+1.6),
      (yw-1.8,y0,zc+1.6),(yw-.6,y0,zc+2.2),(yw,y0,zc+3.6),(yw,y0,h-rr)],rr*10,"rubber_black"),foam)
 # one continuous bent cradle tube through the hub, mirror-symmetric arms with upturned lips
 ya=y0-11.0;za=hz+3.0;yl=-(d/2)+2.4
 ax=9.5
 tube=[(-ax,yl,za+7.0),(-ax,yl+.6,za+1.4),(-ax+.8,ya,za),(-4.5,y0-4.5,hz+1.2),(-1.5,y0-2.0,hz+1.0),
       (1.5,y0-2.0,hz+1.0),(4.5,y0-4.5,hz+1.2),(ax-.8,ya,za),(ax,yl+.6,za+1.4),(ax,yl,za+7.0)]
 line(o,"cradle_tube",tube,8,t)
 for s,n in ((-1,"left"),(1,"right")):
  sleeve=[(s*4.2,y0-4.9,hz+1.25),(s*(ax-.8),ya,za),(s*ax,yl+.6,za+1.4),(s*ax,yl,za+6.4)]
  use_material(line(o,"cradle_foam_"+n,sleeve,18,"rubber_black"),foam)
 return o

def install(register):
 install_form(register,"guitar_stand","single",single,[42, 39, 77],"Distinct original geometry for guitar_stand single",role="equipment")
