"""ChatGPT-authored independent geometry napkin_holder/box."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def box(p):
 o=root("napkin_holder_box")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 cube(o,"base_plate",(w,d,2),(0,0,1),b,.7)
 for s in (-1,1):
  cube(o,"end_panel_"+str(s),(2,d,h*.85),(s*w*.45,0,h*.53),b,.7)
 for s in (-1,1):
  cube(o,"long_rail_"+str(s),(w*.85,2,h*.30),(0,s*d*.44,h*.18),b,.6)
 for j in range(7):
  cube(o,"folded_napkin_"+str(j),(w*.70,d*.60,.5),(0,0,3+j*.68),"linen_oat",.2)
 line(o,"side_handle",[(-w*.41,0,h*.93),(-w*.41,0,h),(w*.41,0,h),(w*.41,0,h*.93)],4,t)
 return o

def install(register):
 install_form(register,"napkin_holder","box",box,[22, 13, 12],"ChatGPT-authored distinct topology for napkin_holder/box; geometry is a visual reference, not a safety-certified product",role="equipment")
