"""Laundry folding counter with deep worktop, two cubby bays and an open lower shelf."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.items._night14_contract import install_form
def counter(p):
 o=root("folding_station_counter");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cube(o,"full_worktop",(w,d,4),(0,0,h-2),b,1.7)
 for s in (-1,1):
  cube(o,"side_support_"+str(s),(3,d*.85,h-5),(s*(w-3)/2,0,(h-5)/2),b,1)
  cube(o,"folded_linen_shelf_"+str(s),(w*.44,d*.7,2.5),(s*w*.23,0,h*.47),b,.9)
 cube(o,"back_brace",(w-6,2.2,h*.75),(0,d*.42,h*.4),t,1)
 cube(o,"lower_full_shelf",(w-7,d*.75,3),(0,0,h*.18),b,1)
 cube(o,"central_divider",(2.5,d*.7,h*.42),(0,0,h*.64),b,1)
 for i in range(2):
  cube(o,"laundry_pull_basket_"+str(i),(w*.37,d*.58,12),((-1 if i==0 else 1)*w*.24,-d*.02,h*.66),t,1)
 return o
def install(register):install_form(register,"folding_station","counter",counter,(120,61,93),"Laundry folding counter with broad top, separate linen cubbies, basket fronts and open lower shelf")
