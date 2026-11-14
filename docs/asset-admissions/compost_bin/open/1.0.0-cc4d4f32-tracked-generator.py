"""Outdoor open-top compost bin with spaced timber slats, ventilated walls and corner stakes."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def open(p):
 o=root("compost_bin_open");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 for sx in (-1,1):
  for sy in (-1,1):cube(o,"corner_post_%s_%s"%(sx,sy),(5,5,h),(sx*(w/2-2.5),sy*(d/2-2.5),h/2),t,1)
 for j in range(9):
  z=8+j*(h-13)/9
  for sy in (-1,1):cube(o,"front_back_slatted_wall_%s_%s"%(sy,j),(w-10,2.8,6.5),(0,sy*(d/2-2.4),z),b,.8)
  for sx in (-1,1):cube(o,"side_slatted_wall_%s_%s"%(sx,j),(2.8,d-10,6.5),(sx*(w/2-2.4),0,z),b,.8)
 for sy in (-1,1):cube(o,"base_runner_%s"%sy,(w-10,4,4),(0,sy*d*.31,2),t,.5)
 return o
def install(register):
 install_form(register,"compost_bin","open",open,[70,62,86],"Outdoor open-top compost bin with spaced timber slats, ventilated walls and corner stakes",role="storage")
