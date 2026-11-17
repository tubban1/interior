"""Distinct ChatGPT-authored parametric magazine_rack/floor Form."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def floor(p):
 o=root("magazine_rack_floor")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 cube(o,"basket_floor",(w*.85,d*.78,2.3),(0,0,h*.17),b,.6)
 for s in (-1,1):
  line(o,"upright_"+str(s),[(s*w*.41,0,h*.13),(s*w*.45,0,h*.92)],9,t)
  for i in range(7):
   x=-w*.37+i*w*.123
   cube(o,"slat_%d_%d"%(s,i),(2.2,2,h*.46),(x,s*d*.37,h*.43),b,.5)
  cube(o,"end_wall_"+str(s),(2,d*.76,h*.46),(s*w*.42,0,h*.43),b,.5)
 line(o,"carry_handle",[(-w*.45,0,h*.92),(w*.45,0,h*.92)],9,t)
 cube(o,"inner_divider",(w*.8,2,h*.49),(0,0,h*.44),t,.5)
 return o

def install(register):
 install_form(register,"magazine_rack","floor",floor,[42, 31, 56],"Distinct original geometry for magazine_rack floor",role="equipment")
