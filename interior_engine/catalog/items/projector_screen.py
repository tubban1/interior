"""Fixed wall projection screen: fabric field, rigid rails, dark border and tension tabs."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def fixed(p):
 o=root("projector_screen_fixed");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cube(o,"tensioned_white_projection_field",(w*.94,d*.24,h*.83),(0,0,h*.53),"lacquer_cream",.5)
 for s in (-1,1):
  cube(o,"black_vertical_mask_"+str(s),(w*.033,d*.36,h*.9),(s*w*.475,0,h*.53),t,.5)
  cube(o,"top_bottom_mask_"+str(s),(w,d*.36,h*.036),(0,0,h*.53+s*h*.44),t,.5)
  cube(o,"rear_wall_bracket_"+str(s),(w*.09,d*.45,h*.08),(s*w*.35,d*.25,h*.89),t,.5)
 for j in range(8):
  x=(-3.5+j)*w*.115
  cube(o,"tension_tab_%d"%j,(w*.025,d*.16,h*.018),(x,0,h*.09),t,.3)
 return o
def install(register):install_form(register,"projector_screen","fixed",fixed,(180,7,110),"Fixed wall projection fabric, genuine black mask frame and tension tabs",mount="wall",role="decor")
