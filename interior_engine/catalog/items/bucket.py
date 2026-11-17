"""Open rectangular utility bucket with a continuous rim and metal carry bail."""
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.items._night14_contract import install_form
def rect(p):
 o=root("bucket_rect");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"];wall=1.5
 cube(o,"floor",(w,d,2),(0,0,1),b,1)
 for s in (-1,1):
  cube(o,"side_x_"+str(s),(wall,d,h-2),(s*(w-wall)/2,0,(h+2)/2),b,1)
  cube(o,"side_y_"+str(s),(w-2*wall,wall,h-2),(0,s*(d-wall)/2,(h+2)/2),b,1)
  cube(o,"rolled_rim_x_"+str(s),(2.2,d+2,2.2),(s*w/2,0,h),t,.8)
  cube(o,"rolled_rim_y_"+str(s),(w+2,2.2,2.2),(0,s*d/2,h),t,.8)
 line(o,"swinging_bail",[(-w*.44,0,h*.84),(-w*.44,0,h*1.05),(-w*.25,0,h*1.23),(0,0,h*1.28),(w*.25,0,h*1.23),(w*.44,0,h*1.05),(w*.44,0,h*.84)],3,t)
 cube(o,"handle_grip",(w*.25,3,3),(0,0,h*1.28),t,1)
 return o
def install(register):install_form(register,"bucket","rect",rect,(32,24,31),"Genuinely open rectangular plastic utility bucket with rolled rim and pivoting metal bail")
