"""ChatGPT-authored independent geometry pet_run/open."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def open(p):
 o=root("pet_run_open")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 for s in (-1,1):
  for q in (-1,1):
   line(o,"corner_post_%d_%d"%(s,q),[(s*w*.47,q*d*.46,0),(s*w*.47,q*d*.46,h)],12,t)
  for z in (h*.13,h*.52,h*.96):
   line(o,"long_rail_%d_%d"%(s,int(z)),[(-w*.47,s*d*.46,z),(w*.47,s*d*.46,z)],7,t)
 for s in (-1,1):
  for z in (h*.13,h*.52,h*.96):
   line(o,"short_rail_%d_%d"%(s,int(z)),[(s*w*.47,-d*.46,z),(s*w*.47,d*.46,z)],7,t)
 for i in range(13):
  x=-w*.44+i*w*.073
  for s in (-1,1):
   line(o,"mesh_long_%d_%d"%(s,i),[(x,s*d*.46,h*.13),(x,s*d*.46,h*.96)],2,t)
 for i in range(10):
  y=-d*.44+i*d*.098
  for s in (-1,1):
   line(o,"mesh_short_%d_%d"%(s,i),[(s*w*.47,y,h*.13),(s*w*.47,y,h*.96)],2,t)
 cube(o,"gate_latch",(9,5,5),(w*.47,-d*.12,h*.54),b,.5)
 return o

def install(register):
 install_form(register,"pet_run","open",open,[230, 170, 150],"ChatGPT-authored distinct topology for pet_run/open; geometry is a visual reference, not a safety-certified product",role="equipment")
