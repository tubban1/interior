"""Rectangular stretched painter's canvas with a floating shadow-gap frame."""
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.items._night14_contract import install_form
def rect(p):
 o=root("canvas_art_rect");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cube(o,"stretched_canvas_front",(w*.91,d*.20,h*.92),(0,-d*.12,h*.52),"linen_oat",.5)
 for s in (-1,1):
  cube(o,"wooden_stretcher_vertical_"+str(s),(2.2,d*.38,h*.88),(s*w*.43,d*.10,h*.52),"oak",.5)
  cube(o,"shadow_frame_side_"+str(s),(2.8,d*.57,h),(s*(w/2-1.4),0,h/2),t,.5)
 for s in (-1,1):cube(o,"shadow_frame_horizontal_"+str(s),(w-5.6,d*.57,2.8),(0,0,h/2+s*(h/2-1.4)),t,.5)
 # Original abstract painted composition, physical raised strokes rather than copied artwork.
 for j in range(8):
  x=(-.31+j*.085)*w
  line(o,"abstract_paint_stroke_%d"%j,[(x,-d*.25,h*(.28+.055*(j%3))),(x+w*.09,-d*.25,h*(.68-.04*(j%4)))],2.5,b)
 return o
def install(register):install_form(register,"canvas_art","rect",rect,(76,5,96),"Original geometric abstract canvas with floating frame, wooden stretcher and raised paint strokes",mount="wall",role="decor")
