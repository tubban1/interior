"""ChatGPT-authored original topology for cabinet_front/flat; non-certified visual model."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def flat(p):
 o=root("cabinet_front_flat")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]

 cube(o,"flat_door_panel",(w*.98,d*.70,h*.99),(0,0,h*.50),b,1.4)
 for z in (h*.18,h*.80):
  cylinder(o,"concealed_hinge_cup_"+str(int(z)),d*.31,d*.17,(-w*.38,d*.34,z),t,24,.5)
 cube(o,"pull_backplate",(w*.05,d*.14,h*.19),(w*.35,-d*.39,h*.51),t,.5)
 line(o,"vertical_pull",[(w*.35,-d*.55,h*.39),(w*.35,-d*.55,h*.63)],6,t)
 line(o,"panel_edge_detail",[(-w*.45,-d*.36,h*.02),(w*.45,-d*.36,h*.02)],.9,t)

 return o

def install(register):
 install_form(register,"cabinet_front","flat",flat,[60, 3, 80],'Single flat cabinet door front with hinge cups and pull',role='storage')
