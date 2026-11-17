"""Desktop multi-device charging dock with individual phone and watch stations."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def desk(p):
 o=root("charging_station_desk");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cube(o,"weighted_desk_base",(w,d,2.8),(0,0,1.4),b,2)
 for i in range(3):
  x=(i-1)*w*.28
  cube(o,"angled_phone_back_%d"%i,(w*.21,2.5,h*.67),(x,d*.14,h*.48),t,1).rotation_euler[0]=-.23
  cube(o,"phone_bottom_stop_%d"%i,(w*.22,5,2),(x,-d*.15,h*.19),b,.7)
  cylinder(o,"wireless_coil_disc_%d"%i,w*.075,1.3,(x,d*.06,h*.46),"metal_dark",32,.4).rotation_euler[0]=1.34
 cylinder(o,"watch_charger",d*.14,2,(w*.37,-d*.26,h*.29),t,40,.4)
 line(o,"rear_power_cable",[(0,d*.49,1.5),(0,d*.64,2),(w*.13,d*.82,2)],2.5,"metal_dark")
 for i in range(3):cube(o,"front_status_led_%d"%i,(1.4,1,1),((i-1)*w*.28,-d*.50,2.2),"lacquer_cream",.1)
 return o
def install(register):install_form(register,"charging_station","desk",desk,(43,20,17),"Desktop three-phone wireless charging dock with watch puck, raised phone supports and rear cable",role="equipment")
