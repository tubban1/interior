"""Tall cleaning cupboard with shelves, tall broom bay and partially open doors."""
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.items._night14_contract import install_form
def broom(p):
 o=root("cleaning_closet_broom");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 for s in (-1,1):cube(o,"carcass_side_"+str(s),(2,d,h-6),(s*(w-2)/2,0,(h+6)/2),b,1)
 for z,n in ((5,"base"),(h-1.5,"cap"),(h*.2,"lower"),(h*.8,"upper")):
  cube(o,n+"_shelf",(w-4,d-2,3),(0,0,z),b,1)
 cube(o,"back_panel",(w-4,1.3,h-7),(0,d/2-.7,(h+7)/2),b,.5)
 cube(o,"right_door",(w*.45,2,h-10),(w*.25,-d/2-1,(h+6)/2),b,1)
 left=cube(o,"left_door_ajar",(w*.44,2,h-10),(-w*.38,-d/2-4,(h+6)/2),b,1);left.rotation_euler[2]=-.23
 cube(o,"door_handle",(2,3,16),(w*.06,-d/2-4,h*.55),t,1)
 for i,x in enumerate((-w*.30,-w*.08)):
  line(o,"broom_shaft_%d"%i,[(x,0,h*.21),(x,0,h*.74)],5,"oak")
  cube(o,"broom_head_%d"%i,(w*.18,d*.17,8),(x,0,h*.2),t,1)
 return o
def install(register):install_form(register,"cleaning_closet","broom",broom,(72,50,188),"Tall cleaning cupboard with visible broom bay, internal shelves and two hinged door leaves")
