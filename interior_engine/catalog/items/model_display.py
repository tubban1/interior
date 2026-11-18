"""Distinct ChatGPT-authored parametric model_display/cabinet Form."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def cabinet(p):
 o=root("model_display_cabinet")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 for s in (-1,1):
  cube(o,"upright_"+str(s),(3,d,h*.96),(s*w*.47,0,h*.52),b,1)
 for i,z in enumerate((h*.12,h*.33,h*.54,h*.75,h*.95)):
  cube(o,"shelf_"+str(i),(w*.89,d*.86,2.2),(0,0,z),b,.5)
 cube(o,"back_panel",(w*.89,1.8,h*.86),(0,d*.45,h*.53),b,.5)
 for s in (-1,1):
  x=s*w*.24
  cube(o,"glass_panel_"+str(s),(w*.38,.7,h*.69),(x,-d*.46,h*.535),"glass",.1)
  for z in (h*.16,h*.91):
   cube(o,"door_rail_%d_%d"%(s,int(z)),(w*.44,2.5,3),(x,-d*.46,z),t,.5)
  for q in (-1,1):
   cube(o,"door_stile_%d_%d"%(s,q),(2.5,2.5,h*.75),(x+q*w*.20,-d*.46,h*.535),t,.5)
  cube(o,"handle_"+str(s),(1.5,4,12),(s*w*.045,-d*.52,h*.54),t,.4)
 return o

def install(register):
 install_form(register,"model_display","cabinet",cabinet,[94, 40, 182],"Distinct original geometry for model_display cabinet",role="equipment")
