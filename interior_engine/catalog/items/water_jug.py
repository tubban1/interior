"""ChatGPT-authored original topology for water_jug/glass; non-certified visual model."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def glass(p):
 o=root("water_jug_glass")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]

 cylinder(o,"glass_vessel",w*.34,h*.78,(0,0,h*.42),"glass",64,1)
 cylinder(o,"thick_glass_base",w*.33,h*.06,(0,0,h*.055),"glass",64,1)
 cylinder(o,"upper_rim",w*.35,h*.035,(0,0,h*.82),"glass",64,.4)
 line(o,"glass_pouring_lip",[(w*.24,-d*.17,h*.82),(w*.42,-d*.12,h*.86),(w*.46,0,h*.84)],4,"glass")
 line(o,"large_glass_handle",[(-w*.32,0,h*.69),(-w*.50,0,h*.66),(-w*.55,0,h*.38),(-w*.35,0,h*.31)],10,"glass")
 for j in range(3):
  z=h*(.24+.17*j)
  line(o,"volume_mark_"+str(j),[(w*.32,-d*.08,z),(w*.33,d*.08,z)],1.1,t)

 return o

def install(register):
 install_form(register,"water_jug","glass",glass,[22, 18, 30],'Transparent tall water jug with pour lip and handle',role='equipment')
