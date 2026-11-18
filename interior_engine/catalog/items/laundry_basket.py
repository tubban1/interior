"""Rectangular slatted laundry hamper with open top, handles and ventilated panels."""
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.items._night14_contract import install_form
def rect(p):
 o=root("laundry_basket_rect");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cube(o,"solid_floor",(w,d,2.3),(0,0,1.15),b,1)
 for s in (-1,1):
  for i in range(8):
   z=5+i*(h-8)/8
   cube(o,"x_slatted_panel_%s_%d"%(s,i),(2,d*.92,2.5),(s*w*.48,0,z),b,.6)
   cube(o,"y_slatted_panel_%s_%d"%(s,i),(w*.9,2,2.5),(0,s*d*.47,z),b,.6)
  cube(o,"rim_x_"+str(s),(3,d+2,3),(s*w*.48,0,h-1.5),t,.9)
  cube(o,"rim_y_"+str(s),(w+2,3,3),(0,s*d*.47,h-1.5),t,.9)
  line(o,"handle_"+str(s),[(s*w*.47,-d*.18,h),(s*w*.52,0,h+4),(s*w*.47,d*.18,h)],4,t)
 for x in (-1,1):
  for y in (-1,1):
   cube(o,"corner_post_%s_%s"%(x,y),(3,3,h-3),(x*w*.46,y*d*.45,(h+3)/2),t,.7)
 return o
def install(register):install_form(register,"laundry_basket","rect",rect,(48,36,56),"Rectangular ventilated laundry basket with 32 real horizontal slats, reinforced corners and carrying handles")
