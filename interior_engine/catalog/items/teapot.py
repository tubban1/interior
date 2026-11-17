"""ChatGPT-authored original topology for teapot/ceramic; non-certified visual model."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def ceramic(p):
 o=root("teapot_ceramic")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]

 cylinder(o,"pot_body",w*.33,h*.55,(0,0,h*.36),b,64,3)
 cylinder(o,"pot_shoulder",w*.28,h*.11,(0,0,h*.68),b,64,2)
 cylinder(o,"removable_lid",w*.23,h*.055,(0,0,h*.78),b,48,1)
 cylinder(o,"lid_knob",w*.065,h*.095,(0,0,h*.86),t,32,1)
 line(o,"curved_pouring_spout",[(w*.29,0,h*.57),(w*.43,0,h*.63),(w*.53,0,h*.77)],11,b)
 line(o,"ceramic_loop_handle",[(-w*.31,0,h*.65),(-w*.48,0,h*.70),(-w*.54,0,h*.48),(-w*.42,0,h*.30),(-w*.30,0,h*.32)],10,b)

 return o

def install(register):
 install_form(register,"teapot","ceramic",ceramic,[24, 18, 18],'Round ceramic teapot with spout, loop handle and lid',role='equipment')
