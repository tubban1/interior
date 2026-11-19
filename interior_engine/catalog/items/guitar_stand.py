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
 blk=material_variant("metal_dark","guitar_stand_satin_black_r16",ramp=("#0F1012","#1E2024"),rough=.30)
 foam=material_variant("rubber_black","guitar_stand_foam_r16",ramp=("#34363A","#505357"),rough=.98,
                       noise_scale=900,bump_strength=.9)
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
 # --- tripod
 fr=2.6
 feet=[(-(w/2-fr),-(d/2-fr-1.0)),((w/2-fr),-(d/2-fr-1.0)),(0,d/2-fr)]
 hw(cylinder(o,"cast_leg_hub",3.4,7.0,(0,yh,zh),"metal_dark",40,1.5))
 cylinder(o,"hub_accent_band",3.52,.9,(0,yh,zh+1.6),b,40,.2)
 hw(cylinder(o,"hub_bottom_cap",2.4,1.4,(0,yh,zh-3.9),"metal_dark",32,.4))
 for i,(fx,fy) in enumerate(feet):
  L0=math.hypot(fx,fy-yh);ux,uy=fx/L0,(fy-yh)/L0
  sx,sy,sz=2.0*ux,yh+2.0*uy,zh-1.6
  cylinder(o,"rubber_foot_%d"%i,fr,2.4,(fx,fy,1.2),"rubber_black",32,6)
  tube(line(o,"splayed_leg_%d"%i,[(sx,sy,sz),(fx,fy,2.0)],11,t))
  vx,vy,vz=sx-fx,sy-fy,sz-2.0;L=math.sqrt(vx*vx+vy*vy+vz*vz);q=5.5/L
  fm(line(o,"leg_rubber_boot_%d"%i,[(fx,fy,1.9),(fx+vx*q,fy+vy*q,2.0+vz*q)],15,"rubber_black"))
 # --- telescoping mast with chrome height clamp, body-finish knob and a foam back rest
 zk=h*.60
 tube(line(o,"mast_lower_tube",[mp(zb),mp(zk+1.2)],14,t))
 tube(line(o,"mast_upper_tube",[mp(zk-1.0),mp(zt)],11,t))
 onmast(cylinder(o,"height_clamp",1.95,3.4,mp(zk),"stainless",32,.6))
 kn=cylinder(o,"clamp_knob_stem",.45,2.6,(2.8,my(zk),zk),"stainless",16,.2);kn.rotation_euler[1]=math.pi/2
 kb=cylinder(o,"clamp_knob_accent",1.5,1.1,(4.4,my(zk),zk),b,12,.3);kb.rotation_euler[1]=math.pi/2
 zr0,zr1=h*.43,h*.55
 fm(line(o,"mast_back_rest_foam",[mp(zr0),mp(zr1)],19,"rubber_black"))
 # --- neck yoke: cast mount + rounded U fork (metal core) with a foam lining
 yt=my(zt)
 onmast(hw(cylinder(o,"yoke_mount",1.7,3.6,mp(zt-.6),"metal_dark",32,.6)))
 onmast(cylinder(o,"yoke_mount_band",1.85,.8,mp(zt-1.8),"stainless",32,.2))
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
 # --- lower cradle: wide V bent tube clamped in front of the mast, long foam arms + front lips
 zc=h*.325
 ym=my(zc)
 onmast(cylinder(o,"cradle_collar",2.0,3.6,mp(zc),"stainless",32,.6))
 hw(cube(o,"cradle_bracket",(5.6,3.0,3.0),(0,ym-2.6,zc),"metal_dark",3))
 fo=2.0                               # foam sleeve radius
 ex=w*.345                            # arm front half-spread
 ey=-d/2+fo+1.7                       # arm front (before the lip)
 def side(s):
  return [(s*.6,ym-2.6,zc),(s*2.6,ym-3.6,zc),(s*ex*.55,(ym-3.6+ey)/2-1.0,zc+.3),(s*ex,ey,zc+.6),
          (s*(ex+.3),ey-1.0,zc+2.2),(s*(ex+.4),ey-1.6,zc+4.4),(s*(ex+.4),ey-1.7,zc+6.0)]
 left,right=side(-1),side(1)
 tube(line(o,"cradle_tube",left[::-1]+right[1:],10,t))
 for s,n in ((-1,"left"),(1,"right")):
  sv=side(s)
  fm(line(o,"cradle_foam_"+n,[(s*3.4,ym-4.0,zc+.05)]+sv[2:-1]+[(s*(ex+.4),ey-1.7,zc+6.3)],fo*10,"rubber_black"))
 return o

def install(register):
 install_form(register,"guitar_stand","single",single,[42, 39, 77],"Distinct original geometry for guitar_stand single",role="equipment")
