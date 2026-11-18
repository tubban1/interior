"""Doorbell video intercom: camera, microphone holes, bell key and speaker grille."""
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._night14_contract import install_form
def doorbell(p):
 o=root("intercom_doorbell");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cube(o,"sealed_vertical_backplate",(w,d,h),(0,0,h/2),b,2)
 cube(o,"front_face",(w*.89,1.1,h*.92),(0,-d*.51,h*.51),t,1.2)
 c=cylinder(o,"video_lens_ring",w*.22,1.2,(0,-d*.60,h*.77),b,40,.4);c.rotation_euler[0]=1.5707963
 c=cylinder(o,"video_lens_glass",w*.15,1.3,(0,-d*.64,h*.77),"metal_dark",40,.3);c.rotation_euler[0]=1.5707963
 c=cylinder(o,"bell_button_ring",w*.24,1.4,(0,-d*.60,h*.35),b,40,.4);c.rotation_euler[0]=1.5707963
 for j in range(5):
  for i in range(3):
   c=cylinder(o,"speaker_grille_%d_%d"%(j,i),w*.018,.5,((i-1)*w*.10,-d*.60,h*(.12+j*.023)),"metal_dark",12,.1);c.rotation_euler[0]=1.5707963
 return o
def install(register):install_form(register,"intercom","doorbell",doorbell,(10,3.7,23),"Wall mounted video doorbell with sealed camera optics, call button and drilled speaker grille",mount="wall",role="equipment")
