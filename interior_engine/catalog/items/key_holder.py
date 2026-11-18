"""Distinct ChatGPT-authored parametric key_holder/tabletop Form."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def tabletop(p):
 o=root("key_holder_tabletop")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 soft(o,"base_tray",(w,d,3),(0,0,1.5),b,1)
 cube(o,"backboard",(w*.89,2.4,h*.86),(0,d*.4,h*.56),b,1)
 for i in range(5):
  x=-w*.33+i*w*.165
  line(o,"hook_"+str(i),[(x,d*.31,h*.73),(x,-d*.10,h*.69),(x,-d*.14,h*.63),(x,-d*.14,h*.67)],3,t)
 for s in (-1,1):
  cube(o,"tray_end_"+str(s),(2,d*.8,3),(s*w*.45,0,3.4),b,.4)
 return o

def install(register):
 install_form(register,"key_holder","tabletop",tabletop,[29, 13, 25],"Distinct original geometry for key_holder tabletop",role="equipment")
