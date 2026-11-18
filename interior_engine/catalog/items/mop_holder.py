"""Freestanding floor mop and broom rack with hanging clamps and drip tray."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def freestanding(p):
 o=root("mop_holder_freestanding");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cube(o,"drip_tray_floor",(w,d,3),(0,0,1.5),b,1.4)
 for s in (-1,1):
  cube(o,"upright_"+str(s),(3.5,3.5,h-4),(s*w*.44,d*.30,(h+4)/2),t,1)
 cube(o,"upper_crossbar",(w*.93,4,4),(0,d*.30,h-3),t,1)
 for i in range(5):
  x=(i-2)*w*.16
  cube(o,"spring_clamp_base_%d"%i,(w*.105,3,4),(x,d*.24,h*.83),b,.7)
  for s in (-1,1):cylinder(o,"rubber_jaw_%d_%d"%(i,s),1.6,4,(x+s*w*.03,d*.21,h*.83),t,12,.3)
  line(o,"hanging_mop_handle_%d"%i,[(x,d*.13,h*.81),(x,d*.13,h*.22)],4,"oak")
  cube(o,"mop_head_%d"%i,(w*.10,d*.13,5),(x,d*.13,h*.19),b,1)
 for s in (-1,1):cube(o,"anti_tip_foot_"+str(s),(12,d*.65,3),(s*w*.4,0,1.5),t,.7)
 return o
def install(register):install_form(register,"mop_holder","freestanding",freestanding,(83,36,155),"Freestanding five-position spring-clamp mop rack with real handles, drip tray and anti-tip feet",role="storage")
