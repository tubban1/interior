"""Fixed metal window security grille with perimeter frame, six vertical rods and four anchor plates."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def fixed(p):
 o=root("window_guard_fixed");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 for sx in (-1,1):cube(o,"perimeter_vertical_%s"%sx,(4,4,h),(sx*(w/2-2),0,h/2),t,1)
 for z in (3,h-3):cube(o,"perimeter_horizontal_%s"%round(z),(w,4,4),(0,0,z),t,1)
 for i in range(6):
  x=(i-2.5)*w/7
  cylinder(o,"anti_entry_vertical_rod_%s"%i,1.2,h-10,(x,0,h/2),t,20,.3)
 for sx in (-1,1):
  for z in (h*.2,h*.8):
   cube(o,"wall_anchor_%s_%s"%(sx,round(z)),(8,d,3),(sx*w*.49,d*.22,z),b,.5)
 for z in (h*.36,h*.64):cube(o,"cross_brace_%s"%round(z),(w*.94,2.5,2.5),(0,0,z),t,.4)
 return o
def install(register):
 install_form(register,"window_guard","fixed",fixed,[115,12,125],"Fixed metal window security grille with perimeter frame, six vertical rods and four anchor plates",role="storage")
