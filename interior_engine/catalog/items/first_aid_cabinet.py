"""Portable first-aid cabinet with hinged door, red cross emblem, internal shelves and carry handle."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def portable(p):
 o=root("first_aid_cabinet_portable");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cube(o,"cabinet_back",(w,d*.12,h*.85),(0,d*.43,h*.48),b,1)
 for sx in (-1,1):cube(o,"sidewall_%s"%sx,(2,d,h*.85),(sx*(w/2-1),0,h*.48),b,.7)
 for z in (h*.08,h*.42,h*.89):cube(o,"horizontal_shelf_%02d"%round(z),(w-4,d*.84,2),(0,0,z),b,.6)
 door=cube(o,"hinged_front_door",(w*.96,1.7,h*.78),(-w*.03,-d*.51,h*.49),b,1);door.rotation_euler[2]=-.14
 cube(o,"red_cross_vertical",(w*.10,1.3,h*.25),(0,-d*.62,h*.59),"fabric_clay",.3)
 cube(o,"red_cross_horizontal",(w*.25,1.3,h*.09),(0,-d*.63,h*.59),"fabric_clay",.3)
 line(o,"carry_handle",[(-w*.19,0,h*.90),(-w*.19,0,h*.98),(w*.19,0,h*.98),(w*.19,0,h*.90)],6,t)
 cube(o,"door_pull",(2,3,7),(w*.40,-d*.64,h*.48),t,.6)
 return o
def install(register):
 install_form(register,"first_aid_cabinet","portable",portable,[34,15,40],"Portable first-aid cabinet with hinged door, red cross emblem, internal shelves and carry handle",role="storage")
