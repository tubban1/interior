"""Tripod guitar stand: satin black tubular steel on a low cast hub with three wide splayed legs on
rubber boots, a backward-leaning telescoping mast with a chrome height clamp, a wide foam-sleeved
lower cradle (two long arms with upturned front lips) and a rounded U-shaped foam-lined neck yoke."""
import math
from interior_engine.catalog.modeling import root,cylinder,line,cube
from interior_engine.catalog.items._night14_contract import install_form

def single(p):
 # 2026-11-19 repair r16: reads as a real tripod guitar stand (Hercules / K&M type), not a camera
 # tripod. Low hub with a wide, flat leg splay (two front feet at the full width, rear foot at the
 # back edge); the mast leans back ~7 deg so a guitar rests against it; the lower cradle is a wide
 # bent-tube V with thick foam sleeves and upturned front lips spanning ~33 cm; the neck yoke is a
 # rounded tubular U fork with a foam lining. Satin black powder coat, chrome clamp collars, grey
 # open-cell foam and black rubber feet give distinct materials. The body finish is a small accent
 # (height-clamp knob + hub band). Front is -y. Outer size = width x depth x height.
 o=root("guitar_stand_single")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 from interior_engine.catalog.items.tableware import material_variant,use_material
 # 2026-11-20 repair r26 (f18 review): one coherent U cradle (crossbar + two parallel forward
 # arms) instead of the irregular V that read as three arms near the hub; all three mast collars
 # share one dark-collar + stainless-ring style; the hub ends in a flush base flange (no tube
 # poking below); a slim concentric back-rest sleeve; textured open-cell foam; a wider sage band.
 blk=material_variant("metal_dark","guitar_stand_satin_black_r26",ramp=("#111215","#2D2F34"),rough=.27)
 foam=material_variant("rubber_black","guitar_stand_foam_r26",ramp=("#17181B","#4B4E54"),rough=.97,
                       noise_scale=260,noise_detail=6,bump_strength=1.0,bump_distance=.0007)
 def hw(ob):return use_material(ob,blk)
 def tube(ob):return ob if t!="metal_dark" else use_material(ob,blk)
 def fm(ob):return use_material(ob,foam)
 # --- mast axis: leans back (+y) from the hub to the yoke
 yh=-2.0                              # hub centre y
 zh=h*.21                             # hub centre height (low, wide splay)
 zb=zh+3.0                            # mast foot (inside hub top)
 zt=h-14.0                            # mast top (inside yoke mount)
 k=5.0/(zt-zb)                        # lean: +5 cm over the mast length
 th=-math.atan(k)
 def my(z):return yh+(z-zb)*k
 def mp(z):return (0,my(z),z)
 def onmast(ob):ob.rotation_euler[0]=th;return ob
 def collar(name,z,dz):
  # matching mast collar: satin black body with one stainless ring at its top edge
  onmast(hw(cylinder(o,name,2.0,dz,mp(z),"metal_dark",32,.6)))
  zr=z+dz/2-.45
  onmast(cylinder(o,name+"_ring",2.1,.5,mp(zr),"stainless",32,.15))
 # --- tripod
 fr=2.6
 feet=[(-(w/2-fr),-(d/2-fr-1.0)),((w/2-fr),-(d/2-fr-1.0)),(0,d/2-fr)]
 hw(cylinder(o,"cast_leg_hub",3.4,7.0,(0,yh,zh),"metal_dark",40,1.5))
 cylinder(o,"hub_accent_band",3.6,1.6,(0,yh,zh+1.5),b,40,.3)
 # flush base flange: bottom 2 mm above the hub floor, nothing hangs below the hub
 hw(cylinder(o,"hub_bottom_cap",3.55,.9,(0,yh,zh-3.5+.65),"metal_dark",40,.3))
 for i,(fx,fy) in enumerate(feet):
  L0=math.hypot(fx,fy-yh);ux,uy=fx/L0,(fy-yh)/L0
  sx,sy,sz=2.0*ux,yh+2.0*uy,zh-1.6
  cylinder(o,"rubber_foot_%d"%i,fr,2.4,(fx,fy,1.2),"rubber_black",32,6)
  tube(line(o,"splayed_leg_%d"%i,[(sx,sy,sz),(fx,fy,2.0)],11,t))
  vx,vy,vz=sx-fx,sy-fy,sz-2.0;L=math.sqrt(vx*vx+vy*vy+vz*vz);q=5.5/L
  fm(line(o,"leg_rubber_boot_%d"%i,[(fx,fy,1.9),(fx+vx*q,fy+vy*q,2.0+vz*q)],15,"rubber_black"))
 # --- telescoping mast with height clamp (thumb screw with body-finish knob) and a back-rest sleeve
 zk=h*.60
 tube(line(o,"mast_lower_tube",[mp(zb),mp(zk+1.2)],14,t))
 tube(line(o,"mast_upper_tube",[mp(zk-1.0),mp(zt)],11,t))
 collar("height_clamp",zk,3.4)
 kn=cylinder(o,"clamp_knob_stem",.45,1.8,(2.75,my(zk),zk),"stainless",16,.2);kn.rotation_euler[1]=math.pi/2
 kb=cylinder(o,"clamp_knob_accent",1.35,1.0,(4.0,my(zk),zk),b,12,.3);kb.rotation_euler[1]=math.pi/2
 zr0,zr1=h*.44,h*.53
 # slim sleeve, concentric with the 14 mm tube (17 mm radius), well above the cradle lips
 fm(line(o,"mast_back_rest_foam",[mp(zr0),mp(zr1)],17,"rubber_black"))
 # --- neck yoke: mount collar + rounded U fork (metal core) with a foam lining
 yt=my(zt)
 collar("yoke_mount",zt-.6,3.6)
 rU=4.2;cz=h-8.0                      # U arc radius and centre height
 arc=[(rU*math.cos(math.radians(a)),cz-rU*math.sin(math.radians(a))) for a in range(0,181,15)]
 def U(tip):
  r=[(-rU-.8,h-1.0 if tip else h),(-rU-.8,h-1.8),(-rU-.3,cz+3.6),(-rU,cz+2.2)]
  r+=[(-x,z) for x,z in arc]
  r+=[(rU,cz+2.2),(rU+.3,cz+3.6),(rU+.8,h-1.8),(rU+.8,h-1.0 if tip else h)]
  return [(x,yt,z) for x,z in r]
 hw(line(o,"yoke_fork",U(True),10,"metal_dark"))
 fm(line(o,"yoke_foam_lining",U(False),15,"rubber_black"))
 # cast web joining the fork bottom to the mount
 hw(cube(o,"yoke_web",(3.2,2.2,2.6),(0,yt,cz-rU-.6),"metal_dark",3))
 # --- lower cradle: one bent tube, a straight crossbar in front of the mast and two parallel
 # forward arms with upturned lips (a symmetric U seen from above), foam on the arms
 zc=h*.325
 ym=my(zc)
 collar("cradle_collar",zc,3.6)
 hw(cube(o,"cradle_bracket",(4.4,3.6,3.0),(0,ym-3.2,zc),"metal_dark",3))
 fo=2.0                               # foam sleeve radius
 ex=w*.345                            # arm half-spread
 ey=-d/2+fo+1.7                       # arm front (before the lip)
 yb=ym-5.4                            # crossbar centre line (tube front of the bracket)
 rc,rl=3.5,3.0                        # bend radii (> foam radius: no self-overlap)
 y0=ey+rl-1.7                         # lip ends at ey-1.7 (same front extent as before)
 def side(s):
  # crossbar -> round 90 deg corner -> straight forward arm -> round 90 deg upturn -> lip
  pts=[(s*(ex-rc-2.0),yb,zc)]
  for a in range(0,91,15):
   r=math.radians(a)
   pts.append((s*(ex-rc+rc*math.sin(r)),yb-rc+rc*math.cos(r),zc+.25*a/90))
  for a in range(0,91,15):
   r=math.radians(a)
   pts.append((s*ex,y0-rl*math.sin(r),zc+.6+rl*(1-math.cos(r))))
  pts.append((s*ex,y0-rl,zc+6.0))
  return pts
 left,right=side(-1),side(1)
 tube(line(o,"cradle_tube",left[::-1]+right,10,t))
 for s,n in ((-1,"left"),(1,"right")):
  sv=side(s)
  fm(line(o,"cradle_foam_"+n,[(s*4.2,yb,zc)]+sv[:-1]+[(s*ex,y0-rl,zc+6.3)],fo*10,"rubber_black"))
 return o

def install(register):
 install_form(register,"guitar_stand","single",single,[42, 39, 77],"Distinct original geometry for guitar_stand single",role="equipment")
