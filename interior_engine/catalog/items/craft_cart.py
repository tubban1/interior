"""Original independent topology: Rolling craft supply trolley with three open trays and four castors."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def rolling(p):
 o=root("craft_cart_rolling")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 for i,z in enumerate((h*.20,h*.48,h*.76)):
  cube(o,"tray_floor_%d"%i,(w*.88,d*.85,1.7),(0,0,z),b,.6)
  for s in (-1,1):
   cube(o,"tray_long_rail_%d_%d"%(i,s),(w*.88,1.5,8),(0,s*d*.42,z+4),b,.5)
   cube(o,"tray_end_rail_%d_%d"%(i,s),(1.5,d*.78,8),(s*w*.43,0,z+4),b,.5)
 for s in (-1,1):
  for q in (-1,1):
   cylinder(o,"castor_%d_%d"%(s,q),3.4,2.6,(s*w*.39,q*d*.35,3.4),t,20,.5).rotation_euler[1]=math.pi/2
   line(o,"upright_%d_%d"%(s,q),[(s*w*.39,q*d*.35,7),(s*w*.39,q*d*.35,h*.91)],3.5,t)
 line(o,"push_handle",[(-w*.38,d*.37,h*.92),(-w*.38,d*.37,h*.98),(w*.38,d*.37,h*.98),(w*.38,d*.37,h*.92)],4,t)
 return o

def install(register):
 install_form(register,"craft_cart","rolling",rolling,[47, 34, 83],'Rolling craft supply trolley with three open trays and four castors',role="equipment")
