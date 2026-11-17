"""Home smart hub, compact cylindrical controller with perforated sound grille."""
from interior_engine.catalog.modeling import root,cylinder,cube,line
from interior_engine.catalog.items._night14_contract import install_form
def tabletop(p):
 o=root("smart_hub_tabletop");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 r=min(w,d)*.43
 cylinder(o,"main_cylindrical_hub",r,h*.78,(0,0,h*.48),b,64,2)
 cylinder(o,"lower_acoustic_band",r*1.02,h*.30,(0,0,h*.22),t,64,1)
 cylinder(o,"top_touch_disc",r*.88,.8,(0,0,h*.88),b,64,.3)
 cylinder(o,"light_ring",r*.92,.6,(0,0,h*.87),"brass",64,.2)
 for j in range(20):
  import math
  a=2*math.pi*j/20
  cylinder(o,"acoustic_grille_%02d"%j,.43,h*.035,(r*.91*math.cos(a),r*.91*math.sin(a),h*.25),t,8,.1)
 for j in range(4):
  cube(o,"top_touch_mark_%d"%j,(w*.04,d*.015,.3),((-1.5+j)*w*.13,0,h*.89),t,.1)
 return o
def install(register):install_form(register,"smart_hub","tabletop",tabletop,(15,15,17),"Compact smart-home hub with cylindrical body, acoustic perforation, touch top and indicator ring",role="equipment")
