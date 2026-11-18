"""Distinct ChatGPT-authored parametric outdoor_pingpong/fixed Form."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def fixed(p):
 o=root("outdoor_pingpong_fixed")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 cube(o,"court_top",(w,d,4),(0,0,h-2),b,1)
 for s in (-1,1):
  cube(o,"pedestal_"+str(s),(w*.12,d*.53,h*.83),(s*w*.30,0,h*.415),t,1)
  cube(o,"pedestal_foot_"+str(s),(w*.26,d*.60,5),(s*w*.30,0,2.5),t,.8)
  line(o,"side_line_"+str(s),[(-w*.47,s*d*.46,h+.1),(w*.47,s*d*.46,h+.1)],3,"lacquer_cream")
  line(o,"net_post_"+str(s),[(0,s*d*.49,h-1),(0,s*d*.49,h+16)],5,t)
 line(o,"court_center",[(0,-d*.47,h+.1),(0,d*.47,h+.1)],3,"lacquer_cream")
 for i in range(16):
  y=-d*.47+i*d*.94/15
  line(o,"net_vertical_"+str(i),[(0,y,h+1),(0,y,h+15)],1.3,"lacquer_cream")
 line(o,"net_top",[(0,-d*.48,h+15),(0,d*.48,h+15)],3,t)
 return o

def install(register):
 install_form(register,"outdoor_pingpong","fixed",fixed,[274, 152, 77],"Distinct original geometry for outdoor_pingpong fixed",role="equipment")
