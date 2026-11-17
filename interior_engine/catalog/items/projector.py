"""Ceiling-mounted video projector with bracket, vent fins, lens and controls."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def ceiling(p):
 o=root("projector_ceiling");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 cylinder(o,"ceiling_mount_plate",w*.23,2.5,(0,0,h-1.25),t,32,.6)
 cylinder(o,"vertical_drop_shaft",w*.075,h*.39,(0,0,h*.79),t,24,.5)
 cube(o,"projector_body",(w,d*.90,h*.33),(0,0,h*.30),b,2.4)
 cube(o,"optical_front_panel",(w*.91,1.2,h*.24),(0,-d*.46,h*.30),t,1)
 c=cylinder(o,"projection_lens_barrel",w*.12,d*.17,(-w*.25,-d*.53,h*.30),t,48,.7);c.rotation_euler[0]=1.5707963
 c=cylinder(o,"projection_lens_glass",w*.085,1,(-w*.25,-d*.62,h*.30),"metal_dark",48,.2);c.rotation_euler[0]=1.5707963
 for s in (-1,1):
  for j in range(7):
   cube(o,"side_cooling_vent_%d_%d"%(s,j),(1.1,d*.035,h*.11),(s*w*.49,(-3+j)*d*.09,h*.30),"metal_dark",.1)
 for j in range(4):
  cylinder(o,"top_control_key_%d"%j,1.2,.7,(w*.15+j*3,0,h*.47),t,16,.1)
 line(o,"ceiling_power_wire",[(w*.17,0,h*.48),(w*.17,0,h*.85),(w*.2,0,h*.99)],2.5,t)
 return o
def install(register):install_form(register,"projector","ceiling",ceiling,(36,30,34),"Ceiling mounted optical projector with distinct front lens, bracket, cooling slots and top controls",mount="ceiling",role="equipment")
