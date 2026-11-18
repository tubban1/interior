"""Mobile whiteboard on four castors with erasable field, tray and tubular frame."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def rolling(p):
 o=root("whiteboard_rolling");w,d,h=p["width"],p["depth"],p["height"];t=p["trim"]
 panel_bottom=h*.31;panel_height=h*.60
 cube(o,"erasable_white_panel",(w*.92,3,panel_height),(0,0,panel_bottom+panel_height/2),"lacquer_cream",.6)
 for s in (-1,1):
  cube(o,"aluminium_side_rail_"+str(s),(2.8,4,panel_height+3),(s*w*.47,0,panel_bottom+panel_height/2),t,.5)
  line(o,"vertical_support_tube_"+str(s),[(s*w*.40,0,h*.1),(s*w*.40,0,panel_bottom)],9,t)
  cube(o,"caster_foot_"+str(s),(w*.11,d*.85,4),(s*w*.40,0,h*.075),t,1)
  for sy in (-1,1):
   c=cylinder(o,"caster_%s_%s"%(s,sy),3.4,2.5,(s*w*.40,sy*d*.36,3.5),"metal_dark",24,.4)
   c.rotation_euler[1]=1.5707963
 for s in (-1,1):
  cube(o,"top_bottom_frame_"+str(s),(w,4,2.7),(0,0,panel_bottom+panel_height/2+s*panel_height/2),t,.5)
 cube(o,"marker_tray",(w*.48,12,2.5),(0,-d*.17,panel_bottom-3),t,.5)
 for j in range(3):
  c=cylinder(o,"marker_pen_%d"%j,1.0,13,((j-1)*w*.12,-d*.19,panel_bottom),("brass" if j==0 else "metal_dark"),16,.2);c.rotation_euler[1]=1.5707963
 return o
def install(register):install_form(register,"whiteboard","rolling",rolling,(120,55,180),"Double-sided mobile whiteboard with genuine caster wheels, rigid tube supports, marker tray and framed writing surface",role="equipment")
