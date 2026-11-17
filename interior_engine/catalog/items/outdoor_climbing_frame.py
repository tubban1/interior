"""Distinct ChatGPT-authored parametric outdoor_climbing_frame/metal Form."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def metal(p):
 o=root("outdoor_climbing_frame_metal")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 for s in (-1,1):
  for q in (-1,1):
   line(o,"post_%d_%d"%(s,q),[(s*w*.44,q*d*.40,2),(s*w*.40,q*d*.32,h*.94)],16,t)
  for q in (-1,1):
   line(o,"crossbar_%d_%d"%(s,q),[(s*w*.40,-d*.32,h*.94),(s*w*.40,d*.32,h*.94)],12,t)
  line(o,"brace_"+str(s),[(s*w*.43,d*.38,h*.18),(s*w*.40,-d*.32,h*.74)],8,t)
 for i in range(9):
  z=h*.14+i*h*.083
  line(o,"ladder_rung_"+str(i),[(-w*.40,-d*.32,z),(-w*.20,-d*.32,z)],8,b)
 for q in (-1,1):
  line(o,"long_crossbar_"+str(q),[(-w*.40,q*d*.32,h*.94),(w*.40,q*d*.32,h*.94)],14,t)
 return o

def install(register):
 install_form(register,"outdoor_climbing_frame","metal",metal,[250, 140, 205],"Distinct original geometry for outdoor_climbing_frame metal",role="equipment")
