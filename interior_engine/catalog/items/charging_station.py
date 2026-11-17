"""Desktop multi-device charging dock with individual phone and watch stations."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def desk(p):
 o=root("charging_station_desk");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 bt=2.4
 cube(o,"weighted_desk_base",(w,d,bt),(0,0,bt/2),b,5)
 # Each cradle is a slim back plate leaning 17 deg, footed inside the base (zb < bt) and propped
 # by a rear strut. P() maps cradle-local (across-plate, along-plate from its foot) to item cm.
 th=-.30;ct,st=math.cos(th),math.sin(th);yb=d*.12;zb=1.6;pw=w*.177
 L=(h-zb-.6*abs(st))/ct
 def P(x,ly,lz):return (x,yb+ly*ct-lz*st,zb+ly*st+lz*ct)
 zs=h*.53;ys=yb+(zs-zb)*math.tan(-th)+.6/ct
 xs=[w*f for f in (-.337,-.105,.128)]
 for i,x in enumerate(xs):
  cube(o,"angled_phone_back_%d"%i,(pw,1.2,L),P(x,0,L/2),b,3).rotation_euler[0]=th
  cube(o,"phone_bottom_stop_%d"%i,(pw,2.6,1.0),P(x,-1.8,1.3),b,2).rotation_euler[0]=th
  cube(o,"phone_stop_lip_%d"%i,(pw,.5,.9),P(x,-2.85,2.05),b,1.5).rotation_euler[0]=th
  cylinder(o,"wireless_coil_disc_%d"%i,pw*.34,.5,P(x,-.65,L*.56),"rubber_black",48,1).rotation_euler[0]=th+math.pi/2
  cylinder(o,"coil_centre_mark_%d"%i,.45,.5,P(x,-.72,L*.56),"stainless",24,.6).rotation_euler[0]=th+math.pi/2
  cube(o,"rear_support_strut_%d"%i,(2.4,1.2,zs-1.5),(x,ys,(zs+1.5)/2),t,1.5)
 # Watch station: its own raised pedestal clear of the third cradle.
 xw,yw=w*.372,-d*.05
 cylinder(o,"watch_pedestal",w*.06,1.8,(xw,yw,bt+.7),b,48,2)
 cylinder(o,"watch_charger_ring",2.2,.7,(xw,yw,bt+1.75),"stainless",48,1)
 cylinder(o,"watch_charger",1.95,1.0,(xw,yw,bt+2.0),"ceramic_white",48,1.5)
 # Flush status pinholes in the base top, one per station.
 for i,x in enumerate(xs+[xw]):cylinder(o,"front_status_led_%d"%i,.22,.3,(x,-d*.5+1.3,bt-.1),"glass_opal",16,.3)
 # Rear power: plug seated in the back face, cable drops to the desk and trails along it.
 cube(o,"rear_power_plug",(1.5,1.6,.9),(0,d/2+.5,1.3),t,1)
 line(o,"rear_power_cable",[(0,d/2+.9,1.3),(0,d/2+2.0,1.25),(.4,d/2+2.9,.75),(1.6,d/2+3.5,.36),(4,d/2+3.8,.32),(8,d/2+3.6,.32)],3,"cable_dark")
 return o
def install(register):install_form(register,"charging_station","desk",desk,(43,20,17),"Desktop three-phone wireless charging dock with watch puck, raised phone supports and rear cable",role="equipment")
