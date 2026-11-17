"""ChatGPT-authored original topology for pan_set/saucepan; non-certified visual model."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def saucepan(p):
 o=root("pan_set_saucepan")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]

 cylinder(o,"pan_base",w*.30,h*.10,(0,0,h*.10),t,64,1)
 cylinder(o,"pan_sidewall",w*.32,h*.49,(0,0,h*.36),b,64,1)
 cylinder(o,"inner_cooking_surface",w*.29,h*.025,(0,0,h*.57),"metal_dark",64,.3)
 cylinder(o,"lid_dome",w*.33,h*.07,(0,0,h*.69),t,64,1)
 cylinder(o,"lid_grip",w*.06,h*.12,(0,0,h*.78),t,32,.8)
 line(o,"long_insulated_handle",[(w*.27,0,h*.40),(w*.50,0,h*.40),(w*.61,0,h*.44)],10,t)
 line(o,"side_lifting_handle",[(-w*.28,0,h*.40),(-w*.40,0,h*.46),(-w*.47,0,h*.42)],7,t)

 return o

def install(register):
 install_form(register,"pan_set","saucepan",saucepan,[42, 28, 18],'Cookware nested saucepan and detachable lid',role='equipment')
