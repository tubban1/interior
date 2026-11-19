"""Tripod guitar stand: matte black cast hub over three 120-degree splayed legs on rubber boots,
a V-shaped bent-tube lower cradle clamped to the mast with two long foam-sleeved upturned arms, and
a telescoping mast ending in a foam-lined cast neck fork with a wire safety latch."""
import math
from interior_engine.catalog.modeling import root,cylinder,line,cube
from interior_engine.catalog.items._night14_contract import install_form

def single(p):
 # 2026-11-19 repair r14: the mast stands exactly on the hub, which sits at the centroid of a true
 # 120-degree tripod (rear foot on +y, two front feet at +-60 degrees). The lower cradle is a real
 # V/U bent-tube yoke in front of the mast (clamped by a collar + bracket) whose two long arms run
 # out over the front legs and curve up into foam-covered lips. The neck yoke is a cast saddle with
 # two prongs, foam lining and a wire safety latch. All main hardware is matte black powder-coated
 # metal; the body finish is only a small accent (clamp knob + thin hub band), trim tints the tubes
 # when it is not the default dark metal, foam
 # is dark grey rubber. Front is -y. Outer size = width x depth x height.
 o=root("guitar_stand_single")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 from interior_engine.catalog.items.tableware import material_variant,use_material
 blk=material_variant("metal_dark","guitar_stand_matte_black_r14",ramp=("#141517","#26282B"),rough=.48)
 foam=material_variant("rubber_black","guitar_stand_foam_r14",ramp=("#2A2C30","#3D4045"),rough=.96,bump_strength=.6)
 def hw(ob):return use_material(ob,blk)
 def tube(ob):return ob if t!="metal_dark" else use_material(ob,blk)
 # --- tripod: rear foot reaches +d/2, front feet reach +-w/2, all three at the same radius R
 fr=2.6
 R=(w/2-fr)/math.sin(math.radians(60))
 yh=d/2-fr-R                          # hub (and mast) centre
 hz=h*.285                            # hub centre height
 hw(cylinder(o,"cast_leg_hub",3.2,7.0,(0,yh,hz),"metal_dark",40,1.5))
 # small body-finish accent band around the hub (the knob takes the same finish)
 cylinder(o,"hub_accent_band",3.32,.9,(0,yh,hz+1.4),b,40,.2)
 hw(cylinder(o,"hub_bottom_cap",2.3,1.4,(0,yh,hz-3.9),"metal_dark",32,.4))
 for i,a in enumerate((90,210,330)):
  ux,uy=math.cos(math.radians(a)),math.sin(math.radians(a))
  x,y=R*ux,yh+R*uy
  cylinder(o,"rubber_foot_%d"%i,fr,2.4,(x,y,1.2),"rubber_black",32,6)
  tube(line(o,"splayed_leg_%d"%i,[(1.8*ux,yh+1.8*uy,hz-2.0),(x,y,2.0)],11,t))
  # rubber boot sleeved over the last 5 cm of the leg, seated in the foot
  L=math.hypot(R-1.8,hz-4.0);k=5.0/L
  use_material(line(o,"leg_rubber_boot_%d"%i,[(x,y,1.9),(x-(R-1.8)*ux*k,y-(R-1.8)*uy*k,2.0+(hz-4.0)*k)],15,"rubber_black"),foam)
 # --- telescoping mast, exactly vertical above the hub centre
 zs=h-10.0                            # yoke saddle bottom
 zk=hz+(zs-hz)*.48                    # height clamp
 tube(line(o,"mast_lower_tube",[(0,yh,hz+3.0),(0,yh,zk+1.0)],13,t))
 tube(line(o,"mast_upper_tube",[(0,yh,zk-1.0),(0,yh,zs-1.0)],10,t))
 hw(cylinder(o,"height_clamp",1.8,3.2,(0,yh,zk),"metal_dark",32,.6))
 kn=hw(cylinder(o,"clamp_knob_stem",.45,2.4,(0,yh+2.6,zk),"metal_dark",16,.2));kn.rotation_euler[0]=math.pi/2
 kb=cylinder(o,"clamp_knob_accent",1.3,1.0,(0,yh+4.1,zk),b,12,.3);kb.rotation_euler[0]=math.pi/2
 # --- neck yoke: collar, cast saddle, two prongs, foam lining, safety latch
 hw(cylinder(o,"yoke_collar",1.7,3.0,(0,yh,zs-1.3),"metal_dark",32,.6))
 hw(cube(o,"yoke_saddle",(10.4,3.8,2.2),(0,yh,zs+1.1),"metal_dark",4))
 px=4.35;pt=zs+8.3                    # prong centre x, prong top
 for s,n in ((-1,"left"),(1,"right")):
  hw(cube(o,"yoke_prong_"+n,(1.3,3.4,pt-zs-1.3),(s*px,yh,(zs+1.3+pt)/2),"metal_dark",4))
  use_material(cube(o,"yoke_foam_side_"+n,(1.0,2.8,5.0),(s*3.25,yh,pt-2.6),"rubber_black",3),foam)
 use_material(cube(o,"yoke_foam_bottom",(7.6,3.0,1.4),(0,yh,zs+2.8),"rubber_black",3),foam)
 lr=.35;lt=h-lr
 hw(line(o,"yoke_safety_latch",[(-px,yh,pt-.5),(-px,yh,lt-1.4),(-px+.35,yh,lt-.6),(-px+1.0,yh,lt),
     (px-1.0,yh,lt),(px-.35,yh,lt-.6),(px,yh,lt-1.4),(px,yh,pt-.5)],lr*10,"metal_dark"))
 for s,n in ((-1,"left"),(1,"right")):
  pv=hw(cylinder(o,"latch_pivot_"+n,.55,3.8,(s*px,yh,pt-.9),"metal_dark",16,.2));pv.rotation_euler[0]=math.pi/2
 # --- lower cradle: V bent tube clamped in front of the mast, long foam arms with upturned lips
 zc=hz+6.0
 hw(cylinder(o,"cradle_collar",1.9,3.4,(0,yh,zc),"metal_dark",32,.6))
 hw(cube(o,"cradle_bracket",(4.0,2.6,2.4),(0,yh-2.9,zc),"metal_dark",3))
 fo=1.5                               # foam sleeve radius
 ex=w*.22                             # arm end half-spread
 ax0,ay0=2.2,yh-5.3                   # where the V bend turns into the arm
 ey=-d/2+fo+3.0
 for _ in range(6):                   # arm end y so the foam lip just reaches -d/2
  L=math.hypot(ex-ax0,ey-ay0);ux,uy=(ex-ax0)/L,(ey-ay0)/L
  ey=-d/2+fo-2.7*uy
 lip=lambda s,k,dz:(s*(ex+ux*k),ey+uy*k,zc+dz)
 def side(s):
  return [(s*.9,yh-4.4,zc),(s*ax0,ay0,zc),(s*(ax0+(ex-ax0)*.5),(ay0+ey)/2,zc+.2),(s*ex,ey,zc+.4),
          lip(s,1.5,1.0),lip(s,2.3,2.6),lip(s,2.6,4.6)]
 left,right=side(-1),side(1)
 tube(line(o,"cradle_tube",left[::-1]+right,9,t))
 for s,n in ((-1,"left"),(1,"right")):
  sv=side(s)
  use_material(line(o,"cradle_foam_"+n,[(s*2.9,ay0+uy/ux*.7,zc+.03)]+sv[2:-1]+[lip(s,2.7,5.2)],fo*10,"rubber_black"),foam)
 return o

def install(register):
 install_form(register,"guitar_stand","single",single,[42, 39, 77],"Distinct original geometry for guitar_stand single",role="equipment")
