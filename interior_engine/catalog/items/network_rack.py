"""Mini wall-network rack with U-space rails, switch and vented patch panel."""
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.items._night14_contract import install_form
def mini(p):
 o=root("network_rack_mini");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 for s in (-1,1):
  cube(o,"rack_side_"+str(s),(2.3,d,h),(s*(w-2.3)/2,0,h/2),b,1)
  cube(o,"mounting_rail_"+str(s),(2.2,3,h*.87),(s*w*.40,-d*.38,h*.51),t,.5)
 for s in (-1,1):cube(o,"top_bottom_"+str(s),(w-4.6,d,2.3),(0,0,h/2+s*(h/2-1.15)),b,.6)
 cube(o,"rear_wire_panel",(w*.91,2,h*.9),(0,d*.49,h*.5),b,.6)
 for j in range(3):
  z=h*(.30+j*.21)
  cube(o,"network_appliance_%d"%j,(w*.81,d*.66,h*.14),(0,0,z),t,.8)
  for k in range(8):
   cube(o,"RJ45_port_%d_%d"%(j,k),(w*.056,1.4,h*.034),((k-3.5)*w*.085,-d*.34,z),"metal_dark",.2)
  line(o,"rack_patch_cable_%d"%j,[(-w*.30,-d*.35,z),(-w*.30,-d*.50,z-3),(w*.23,-d*.5,z-6)],2,"metal_dark")
 for j in range(5):
  cube(o,"ventilation_slot_%d"%j,(w*.06,d*.42,.7),((j-2)*w*.13,0,h-.6),"metal_dark",.1)
 return o
def install(register):install_form(register,"network_rack","mini",mini,(55,42,70),"Open-front mini network rack with U-space mounting rails, three RJ45 switch/patch panels and cable runs",mount="wall",role="equipment")
