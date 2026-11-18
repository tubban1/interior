"""Rectangular hanging planter with real open basket, perforated liner and four suspension chains."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def rect(p):
 o=root("hanging_basket_rect");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"];z=h*.28
 cube(o,"liner_base",(w*.92,d*.88,2),(0,0,z*.35),b,1)
 for sx in (-1,1):
  for j in range(6):cube(o,"slatted_longwall_%s_%s"%(sx,j),(2,d*.86,2.7),(sx*w*.46,0,z*.32+j*3.3),b,.4)
 for sy in (-1,1):
  for j in range(6):cube(o,"slatted_shortwall_%s_%s"%(sy,j),(w*.9,2,2.7),(0,sy*d*.44,z*.32+j*3.3),b,.4)
 for sx in (-1,1):
  for sy in (-1,1):
   line(o,"hanging_chain_%s_%s"%(sx,sy),[(sx*w*.44,sy*d*.42,z*.32+19),(sx*w*.32,sy*d*.25,h*.86),(0,0,h*.97)],3,t)
 line(o,"upper_hook",[(0,0,h*.97),(0,0,h*1.04),(3,0,h*1.06)],4,t)
 return o
def install(register):
 install_form(register,"hanging_basket","rect",rect,[55,30,45],"Rectangular hanging planter with real open basket, perforated liner and four suspension chains",role="storage")
