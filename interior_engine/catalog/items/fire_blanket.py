"""ChatGPT-authored original topology for fire_blanket/case; non-certified visual model."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def case(p):
 o=root("fire_blanket_case")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]

 cube(o,"wall_mount_case",(w*.94,d*.78,h*.92),(0,0,h*.54),b,2)
 cube(o,"front_recess",(w*.76,d*.07,h*.70),(0,-d*.40,h*.55),t,.7)
 cube(o,"pull_tab_left",(w*.12,d*.20,h*.22),(-w*.22,-d*.48,h*.17),"fabric_clay",.5)
 cube(o,"pull_tab_right",(w*.12,d*.20,h*.22),(w*.22,-d*.48,h*.17),"fabric_clay",.5)
 line(o,"top_case_seam",[(-w*.42,-d*.40,h*.89),(w*.42,-d*.40,h*.89)],1.2,t)

 return o

def install(register):
 install_form(register,"fire_blanket","case",case,[25, 8, 32],'Wall-mounted fire blanket protective case with pull tabs; prop only',role='equipment')
