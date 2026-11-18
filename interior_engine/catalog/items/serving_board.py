"""ChatGPT-authored original topology for serving_board/stone; non-certified visual model."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def stone(p):
 o=root("serving_board_stone")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]

 cube(o,"stone_slab",(w*.96,d*.96,h*.65),(0,0,h*.67),b,3)
 for x in (-w*.36,w*.36):
  for y in (-d*.33,d*.33):
   cylinder(o,"underside_foot_%d_%d"%(int(x>0),int(y>0)),w*.04,h*.28,(x,y,h*.14),t,20,.3)
 line(o,"serving_edge_inlay",[(-w*.40,-d*.40,h*.98),(w*.40,-d*.40,h*.98)],1.1,t)

 return o

def install(register):
 install_form(register,"serving_board","stone",stone,[36, 24, 2.5],'Solid stone serving slab with beveled edge and feet',role='decor')
