"""ChatGPT-authored original topology for placemat/rect; non-certified visual model."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def rect(p):
 o=root("placemat_rect")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]

 cube(o,"woven_main_panel",(w*.96,d*.94,h*.55),(0,0,h*.36),b,.6)
 for s in (-1,1):
  line(o,"stitched_long_border_"+str(s),[(-w*.46,s*d*.43,h*.62),(w*.46,s*d*.43,h*.62)],1.1,t)
  line(o,"stitched_short_border_"+str(s),[(s*w*.45,-d*.42,h*.62),(s*w*.45,d*.42,h*.62)],1.1,t)
 for j in range(9):
  y=-d*.37+j*d*.09
  line(o,"visible_warp_"+str(j),[(-w*.39,y,h*.68),(w*.39,y,h*.68)],.55,t)

 return o

def install(register):
 install_form(register,"placemat","rect",rect,[46, 34, 1],'Woven rectangular dining placemat with sewn edging',role='decor')
