"""Distinct ChatGPT-authored parametric incense_holder/ceramic Form."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def ceramic(p):
 o=root("incense_holder_ceramic")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 soft(o,"ceramic_boat",(w,d,3.3),(0,0,1.65),b,1.2)
 cube(o,"ash_channel",(w*.83,d*.62,.7),(0,0,3.5),t,.2)
 for s in (-1,1):
  line(o,"rolled_rim_"+str(s),[(-w*.46,s*d*.44,3.2),(w*.46,s*d*.44,3.2)],2.2,b)
 cylinder(o,"incense_socket",2.2,2,(w*.34,0,4.3),b,24,.3)
 line(o,"incense_stick",[(w*.34,0,5),(-w*.30,0,h*1.5)],1.4,"oak")
 return o

def install(register):
 install_form(register,"incense_holder","ceramic",ceramic,[28, 12, 8],"Distinct original geometry for incense_holder ceramic",role="equipment")
