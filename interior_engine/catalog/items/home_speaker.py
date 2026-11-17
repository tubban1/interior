"""Floorstanding loudspeaker with woofer, tweeter, bass port and protective grille."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def floor(p):
 o=root("home_speaker_floor");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cube(o,"acoustic_tower_cabinet",(w,d,h-5),(0,0,(h+5)/2),b,3)
 cube(o,"front_baffle",(w*.94,1.5,h*.90),(0,-d*.51,h*.51),t,1)
 for j,(z,rad) in enumerate(((.28,w*.27),(.55,w*.29),(.79,w*.10))):
  c=cylinder(o,"driver_surround_%d"%j,rad,1.5,(0,-d*.55,h*z),"metal_dark",48,.6);c.rotation_euler[0]=1.5707963
  c=cylinder(o,"driver_diaphragm_%d"%j,rad*.71,1.7,(0,-d*.58,h*z),b,48,.4);c.rotation_euler[0]=1.5707963
 c=cylinder(o,"reflex_port",w*.11,2,(0,-d*.56,h*.11),"metal_dark",32,.4);c.rotation_euler[0]=1.5707963
 for s in (-1,1):cube(o,"isolation_foot_"+str(s),(w*.25,d*.30,5),(s*w*.28,0,2.5),t,1)
 return o
def install(register):install_form(register,"home_speaker","floor",floor,(30,35,108),"Floorstanding three-driver acoustic loudspeaker with distinct drivers, reflex port and isolation feet",role="equipment")
