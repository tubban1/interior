"""Flush mounted wall switch, inset dual rocker, perimeter trim and screw bosses."""
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._night14_contract import install_form
def flush(p):
 o=root("smart_switch_flush");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cube(o,"flush_mount_backplate",(w,d*.58,h),(0,0,h/2),b,1)
 cube(o,"raised_outer_trim",(w*.96,d*.24,h*.95),(0,-d*.37,h/2),t,1.4)
 cube(o,"inner_recessed_switch_field",(w*.82,d*.16,h*.78),(0,-d*.51,h/2),b,.8)
 for s in (-1,1):
  cube(o,"independent_rocker_"+str(s),(w*.36,d*.15,h*.64),(s*w*.205,-d*.63,h*.52),b,1)
  cylinder(o,"status_indicator_"+str(s),.6,.6,(s*w*.205,-d*.73,h*.76),"brass",12,.1).rotation_euler[0]=1.5707963
 for s in (-1,1):
  cylinder(o,"mount_screw_"+str(s),.7,.4,(0,-d*.67,h*.5+s*h*.42),t,12,.1).rotation_euler[0]=1.5707963
 return o
def install(register):install_form(register,"smart_switch","flush",flush,(9,4,9),"Flush dual rocker wall switch with recessed backplate, two separate controls and status LEDs",mount="wall",role="equipment")
