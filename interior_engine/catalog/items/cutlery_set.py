"""ChatGPT-authored independent geometry cutlery_set/fork_knife_spoon."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def fork_knife_spoon(p):
 o=root("cutlery_set_fork_knife_spoon")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 for j,x in enumerate((-w*.31,0,w*.31)):
  cube(o,"handle_"+str(j),(2.0,d*.56,.8),(x,-d*.12,1.1),t,.5)
  if j==0:
   cube(o,"fork_shoulder",(4.4,3,.8),(x,d*.21,1.1),t,.4)
   for k in range(4):
    cube(o,"fork_tine_"+str(k),(.75,d*.16,.65),(x+(k-1.5)*1.1,d*.36,1.1),t,.3)
  elif j==1:
   cube(o,"knife_blade",(3.2,d*.29,.55),(x+1,d*.31,1.1),t,.3)
   line(o,"knife_edge",[(x+2.4,d*.18,1),(x+2.4,d*.45,1)],.8,b)
  else:
   soft(o,"spoon_bowl",(5.2,d*.23,1.1),(x,d*.33,1.3),t,.7)
 for j,x in enumerate((-w*.31,0,w*.31)):
  line(o,"handle_inlay_"+str(j),[(x,-d*.38,1.6),(x,-d*.22,1.6)],.8,b)
 return o

def install(register):
 install_form(register,"cutlery_set","fork_knife_spoon",fork_knife_spoon,[24, 26, 3],"ChatGPT-authored distinct topology for cutlery_set/fork_knife_spoon; geometry is a visual reference, not a safety-certified product",role="equipment")
