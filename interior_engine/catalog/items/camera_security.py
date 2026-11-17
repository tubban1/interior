"""Ceiling-mounted security camera with articulated gimbal and optical lens."""
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._night14_contract import install_form
def ceiling(p):
 o=root("camera_security_ceiling");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cylinder(o,"ceiling_anchor_plate",w*.37,2.8,(0,0,h-1.4),t,48,.6)
 cylinder(o,"drop_mount_neck",w*.11,h*.30,(0,0,h*.83),t,32,.8)
 cylinder(o,"gimbal_yaw_hub",w*.23,3,(0,0,h*.66),b,48,.6)
 for s in (-1,1):cube(o,"pivot_cheek_"+str(s),(2.5,d*.30,h*.23),(s*w*.23,0,h*.48),t,1)
 cube(o,"camera_body",(w*.58,d*.62,h*.31),(0,-d*.06,h*.46),b,3)
 c=cylinder(o,"front_optical_barrel",w*.17,d*.24,(0,-d*.38,h*.47),t,48,1);c.rotation_euler[0]=1.5707963
 c=cylinder(o,"dark_lens",w*.12,1,(0,-d*.51,h*.47),"metal_dark",48,.3);c.rotation_euler[0]=1.5707963
 for s in (-1,1):
  c=cylinder(o,"infrared_emitter_"+str(s),w*.025,1,(s*w*.19,-d*.43,h*.47),"lacquer_cream",20,.2);c.rotation_euler[0]=1.5707963
 return o
def install(register):install_form(register,"camera_security","ceiling",ceiling,(19,20,27),"Ceiling mounted articulated surveillance camera with optical barrel, IR emitters and swivel mount",mount="ceiling",role="equipment")
