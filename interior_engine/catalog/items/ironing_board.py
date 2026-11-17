"""Foldable ironing board with tapered padded top and crossed collapsible legs."""
from interior_engine.catalog.modeling import root,cube,soft,line
from interior_engine.catalog.items._night14_contract import install_form
def foldable(p):
 o=root("ironing_board_foldable");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 soft(o,"padded_tapered_work_surface",(w*.92,d*.87,5),(0,0,h-2.5),"linen_oat",2.5)
 cube(o,"steel_underframe",(w*.84,d*.75,2),(0,0,h-7),t,1)
 for s in (-1,1):
  line(o,"crossed_support_"+str(s),[(s*w*.37,-d*.29,2),(s*w*.18,d*.18,h-8)],8,t)
  line(o,"opposed_support_"+str(s),[(s*w*.37,d*.29,2),(s*w*.18,-d*.18,h-8)],8,t)
  cube(o,"rubber_foot_"+str(s),(9,7,4),(s*w*.37,-d*.29,2),b,1)
 cube(o,"iron_rest_wire_frame",(w*.15,d*.78,1.5),(w*.48,0,h-5),t,.6)
 for j in range(3):
  line(o,"rest_wire_%d"%j,[(w*.44,-d*.3+j*d*.3,h-4),(w*.57,-d*.3+j*d*.3,h-4)],2,t)
 return o
def install(register):install_form(register,"ironing_board","foldable",foldable,(123,39,89),"Padded ironing surface, ventilated iron rest, crossed collapsing support legs and nonslip feet",role="equipment")
