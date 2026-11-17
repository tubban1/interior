"""Cork pinboard with framed edge, paper notes and coloured pushpins."""
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._night14_contract import install_form
def cork(p):
 o=root("pinboard_cork");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cube(o,"cork_fibre_core",(w*.92,d*.56,h*.92),(0,0,h/2),"oak",.3)
 for s in (-1,1):
  cube(o,"frame_vertical_"+str(s),(3,d,h),(s*(w/2-1.5),0,h/2),t,.8)
  cube(o,"frame_horizontal_"+str(s),(w-6,d,3),(0,0,h/2+s*(h/2-1.5)),t,.8)
 for j in range(6):
  x=(j%3-1)*w*.26;z=h*(.28+(j//3)*.40)
  cube(o,"paper_note_%d"%j,(w*.18,d*.08,h*.20),(x,-d*.30,z),"lacquer_cream",.15)
  c=cylinder(o,"pushpin_head_%d"%j,1.1,1.5,(x,-d*.38,z+h*.09),b,20,.2);c.rotation_euler[0]=1.5707963
 return o
def install(register):install_form(register,"pinboard","cork",cork,(84,4.5,65),"Cork pinboard with genuine inset cork, timber border, six paper notes and individual pushpins",mount="wall",role="decor")
