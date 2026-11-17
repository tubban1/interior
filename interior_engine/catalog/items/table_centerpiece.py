"""ChatGPT-authored original topology for table_centerpiece/candle; non-certified visual model."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def candle(p):
 o=root("table_centerpiece_candle")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]

 cube(o,"low_tray",(w*.90,d*.83,h*.07),(0,0,h*.05),b,2)
 for j,(x,y,scale) in enumerate(((-w*.26,0,.64),(0,d*.10,.92),(w*.25,-d*.09,.76))):
  cylinder(o,"candle_body_"+str(j),w*.075,h*scale,(x,y,h*.075+h*scale/2),"lacquer_cream",48,1)
  line(o,"unlit_wick_"+str(j),[(x,y,h*.075+h*scale),(x,y,h*.095+h*scale)],1,"metal_dark")
 for j in range(3):
  cylinder(o,"decorative_pebble_"+str(j),w*.045,h*.035,(-w*.32+j*w*.25,-d*.28,h*.10),t,24,1)

 return o

def install(register):
 install_form(register,"table_centerpiece","candle",candle,[38, 22, 26],'Three unlit candles on a low decorative centerpiece tray',role='decor')
