"""Freestanding three-panel room divider with slatted wooden privacy fins."""
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._night14_contract import install_form
def slatted(p):
 o=root("decorative_screen_slatted");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 for panel in range(3):
  x=(panel-1)*w/3
  for s in (-1,1):
   cube(o,"frame_upright_%d_%d"%(panel,s),(2.8,3,h-4),(x+s*w*.158,0,h*.50),t,.7)
  for s in (-1,1):cube(o,"frame_rail_%d_%d"%(panel,s),(w*.31,3,3),(x,0,h*.5+s*(h*.5-2)),t,.7)
  for i in range(8):
   xx=x+(i-3.5)*w*.036
   cube(o,"privacy_vertical_slat_%d_%d"%(panel,i),(w*.017,2.5,h*.89),(xx,0,h*.50),b,.5)
  if panel<2:
   for z in (h*.24,h*.76):
    cylinder(o,"metal_hinge_%d_%d"%(panel,int(z)),1.8,7,(x+w*.166,0,z),t,16,.3)
 for s in (-1,1):cube(o,"stability_foot_"+str(s),(w*.16,d*.76,3),(s*w*.43,0,1.5),t,.5)
 return o
def install(register):install_form(register,"decorative_screen","slatted",slatted,(180,28,170),"Three framed room divider panels with individual vertical timber slats, hinges and stabilizing feet",role="decor")
