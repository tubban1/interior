"""Ceiling pendant dome security camera: ceiling rose, slim drop stem, bell shroud and a tilting
eyeball whose flat recessed face carries the lens and IR emitters. The Form hangs below its
origin (ceiling plane z=0, max z = 0)."""
import math
from interior_engine.catalog.modeling import root,cylinder
from interior_engine.catalog.items.lamp import lathe,ring
from interior_engine.catalog.items._night14_contract import install_form

def _crisp(ob,deg=35):
 m=ob.modifiers.new("crisp_edges","EDGE_SPLIT");m.split_angle=math.radians(deg);return ob

def ceiling(p):
 o=root("camera_security_ceiling");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 # Ceiling at z=0, eyeball bottom at z=-h. s scales the shroud/face details with the ball radius R.
 m=min(w,d);R=min(m*.39,h*.3);s=R/7.41;cz=-h+R;zc=cz+R*.3;ro=R*7/6;rn=1.7*s;zt=zc+7.4*s
 cylinder(o,"ceiling_anchor_plate",m*.29,1.6,(0,0,-.8),t,64,1.2)
 z0=zt-.5*s;cylinder(o,"pendant_stem",rn,-1.0-z0,(0,0,(z0-1.0)/2),t,48,0)
 cylinder(o,"stem_collar",rn+1.1*s,1.0*s,(0,0,zt+.1*s),t,48,1.5)
 # Bell shroud: rounded lip around the ball, short wall, shoulder curving in to the stem.
 sh=[(1.2,0),(.5,.2),(.12,.65),(0,1.3),(0,3.0),(.15,4.0),(.6,4.9),(1.4,5.7),(2.6,6.4),(4.2,6.95)]
 _crisp(lathe(o,"drum_housing",[(0,zc)]+[(ro-dr*s,zc+dz*s) for dr,dz in sh]+[(rn+1.5*s,zc+7.25*s),(rn+.9*s,zt),(0,zt)],b,64),40)
 ring(o,"dome_seal_collar",R*.954+.2*s,zc-.02,.3*s,t,64)
 # Eyeball: local +Z is the optical axis, pitched 37.5 deg below horizontal toward the front (-Y).
 # The sphere is truncated by a flat face at 0.8 R with a shallow recess, so nothing sticks out.
 th=math.pi/2+math.radians(37.5);ct,st=math.cos(th),math.sin(th);zf=R*.8;rf=R*.6
 def aim(ob,lx=0,ly=0,lz=0):
  ob.location=(lx/100,(ly*ct-lz*st)/100,(cz+ly*st+lz*ct)/100);ob.rotation_euler[0]=th;return ob
 ball=[(0,-R)]+[(R*math.cos(a),R*math.sin(a)) for a in (math.radians(-90+7.5*k) for k in range(1,20))]
 aim(_crisp(lathe(o,"eyeball_gimbal",ball+[(rf,zf),(rf-.3*s,zf),(rf-.3*s,zf-.3*s),(0,zf-.3*s)],b,64)))
 aim(_crisp(lathe(o,"infrared_window",[(0,zf-.34*s),(rf-.22*s,zf-.34*s),(rf-.22*s,zf-.1*s),(0,zf-.1*s)],"display_gloss_black",64)))
 rl=R*.24;rg=rl-.35*s
 aim(_crisp(lathe(o,"lens_bezel",[(0,zf-.2*s),(rl,zf-.2*s),(rl,zf),(rl-.15*s,zf+.1*s),(0,zf+.1*s)],"stainless",48)))
 aim(lathe(o,"dark_lens",[(0,zf+.04*s),(rg,zf+.04*s),(rg,zf+.14*s),(rg*.8,zf+.22*s),(rg*.45,zf+.28*s),(0,zf+.3*s)],"glass_ceramic_black",48))
 # Four ringed IR emitters set into the black face around the lens.
 rr=R*.4;re=.68*s
 for k in range(4):
  a=math.pi/4+k*math.pi/2;lx,ly,lz=rr*math.cos(a),rr*math.sin(a),zf-.2*s
  aim(_crisp(lathe(o,"infrared_emitter_ring_%d"%k,[(0,0),(re,0),(re,.2*s),(re-.12*s,.27*s),(0,.27*s)],"stainless",32)),lx,ly,lz)
  aim(lathe(o,"infrared_emitter_%d"%k,[(0,.2*s),(re-.2*s,.2*s),(re-.2*s,.3*s),((re-.2*s)*.6,.37*s),(0,.4*s)],"glass_opal",32),lx,ly,lz)
 return o

def _hanging(register):
 """install_form reports a floor-style box (z 0..h); this Form hangs below the ceiling plane."""
 def reg(family,form,fn,params,md,*a,**k):
  # Measured at the default parameters: shroud radius 8.645 cm, ceiling z=0, eyeball bottom z=-27.
  md=dict(md,bbox_cm={"min":[-8.645,-8.645,-27],"max":[8.645,8.645,0],"size":[17.29,17.29,27]})
  return register(family,form,fn,params,md,*a,**k)
 return reg

def install(register):install_form(_hanging(register),"camera_security","ceiling",ceiling,(19,20,27),"Ceiling mounted articulated surveillance camera with optical barrel, IR emitters and swivel mount",mount="ceiling",role="equipment")
