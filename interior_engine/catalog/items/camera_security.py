"""Ceiling-mounted PTZ security camera: flush ceiling plate, drum housing and a tilting eyeball
with a hooded lens. The Form hangs below its origin (ceiling plane z=0, max z = 0)."""
import math
from interior_engine.catalog.modeling import root,cylinder
from interior_engine.catalog.items.lamp import lathe,ring
from interior_engine.catalog.items._night14_contract import install_form

def _crisp(ob,deg=35):
 m=ob.modifiers.new("crisp_edges","EDGE_SPLIT");m.split_angle=math.radians(deg);return ob

def ceiling(p):
 o=root("camera_security_ceiling");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 # Built with the ceiling at z=h and the eyeball bottom at z=0, then dropped by h at the end.
 m=min(w,d);R=min(m*.39,h*.3);cz=R;ro=m*.455;zc=cz+R*.34;zt=h-1.0
 cylinder(o,"ceiling_anchor_plate",m*.5,1.6,(0,0,h-.8),t,64,1.2)
 lathe(o,"drum_housing",[(0,zc),(ro-1.2,zc),(ro-.5,zc+.2),(ro-.12,zc+.65),(ro,zc+1.3),(ro,zt),(0,zt)],b,64)
 cylinder(o,"housing_seam_band",ro+.12,.7,(0,0,zc+(zt-zc)*.62),t,64,.5)
 ring(o,"dome_seal_collar",R*.94+.25,zc-.05,.38,t,64)
 c=cylinder(o,"status_led",.35,.5,(0,-ro,zc+2.4),"glass_opal",20,.5);c.rotation_euler[0]=math.pi/2
 lathe(o,"eyeball_gimbal",[(0,cz-R)]+[(R*math.cos(a),cz+R*math.sin(a)) for a in (math.radians(-90+7.5*k) for k in range(1,24))]+[(0,cz+R)],t,64)
 # Lens assembly: local +Z is the optical axis, pitched 28 deg below horizontal toward the front (-Y).
 th=math.pi/2+math.radians(28);ct,st=math.cos(th),math.sin(th)
 def aim(ob):
  ob.location=(0,0,cz/100);ob.rotation_euler[0]=th;return ob
 zf=R*.93;rs=R*.60;rl=R*.30;rg=R*.22
 aim(_crisp(lathe(o,"lens_hood",[(0,R*.5),(rs,R*.5),(rs,zf-.12),(rs-.12,zf),(rs-.42,zf),(rs-.42,zf-.7),(0,zf-.7)],t,64)))
 aim(_crisp(lathe(o,"infrared_window",[(0,zf-.8),(rs-.45,zf-.8),(rs-.45,zf-.55),(0,zf-.55)],"display_gloss_black",64)))
 aim(_crisp(lathe(o,"lens_bezel",[(0,zf-.6),(rl,zf-.6),(rl,zf-.3),(rl-.15,zf-.18),(0,zf-.18)],"stainless",48)))
 aim(lathe(o,"dark_lens",[(0,zf-.3),(rg,zf-.3),(rg,zf-.16),(rg*.8,zf-.07),(rg*.45,zf),(0,zf+.03)],"glass_ceramic_black",48))
 rr=R*.455
 for k in range(8):
  a=2*math.pi*(k+.5)/8;lx,ly,lz=rr*math.cos(a),rr*math.sin(a),zf-.5
  c=cylinder(o,"infrared_emitter_%d"%k,.3,.25,(lx,ly*ct-lz*st,cz+ly*st+lz*ct),"glass_opal",16,.4);c.rotation_euler[0]=th
 for c in o.children:c.location.z-=h/100
 return o

def _hanging(register):
 """install_form reports a floor-style box (z 0..h); this Form hangs below the ceiling plane."""
 def reg(family,form,fn,params,md,*a,**k):
  bb=md["bbox_cm"];hz=bb["size"][2]
  md=dict(md,bbox_cm={"min":list(bb["min"][:2])+[-hz],"max":list(bb["max"][:2])+[0],"size":list(bb["size"])})
  return register(family,form,fn,params,md,*a,**k)
 return reg

def install(register):install_form(_hanging(register),"camera_security","ceiling",ceiling,(19,20,27),"Ceiling mounted articulated surveillance camera with optical barrel, IR emitters and swivel mount",mount="ceiling",role="equipment")
