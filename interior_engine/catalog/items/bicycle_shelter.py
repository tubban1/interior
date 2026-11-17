"""Small outdoor bicycle shelter with four posts, pitched roof and U-shaped cycle hoops."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def small(p):
 o=root("bicycle_shelter_small");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 for sx in (-1,1):
  for sy in (-1,1):
   cube(o,"vertical_corner_post_%d_%d"%(sx,sy),(7,7,h*.86),(sx*w*.46,sy*d*.43,h*.43),t,1.5)
 for sx in (-1,1):
  line(o,"roof_pitched_ridge_support_"+str(sx),[(sx*w*.46,-d*.43,h*.84),(sx*w*.46,0,h*.98),(sx*w*.46,d*.43,h*.84)],11,t)
 for sy in (-1,1):
  cube(o,"roof_slope_"+str(sy),(w*.99,d*.49,5),(0,sy*d*.25,h*.92),b,1.5).rotation_euler[0]=sy*.15
 cube(o,"rear_weather_screen",(w*.89,3,h*.68),(0,d*.43,h*.50),b,1)
 for j in range(3):
  x=(j-1)*w*.27
  line(o,"bicycle_parking_u_rack_%d"%j,[(x-17,0,3),(x-17,0,h*.39),(x+17,0,h*.39),(x+17,0,3)],12,t)
 for sx in (-1,1):
  cube(o,"anchor_foot_"+str(sx),(w*.07,d*.11,3),(sx*w*.46,-d*.43,1.5),t,.6)
 return o
def install(register):install_form(register,"bicycle_shelter","small",small,(250,190,235),"Open-sided outdoor bicycle shelter with four structural posts, pitched canopy, rear wind panel and three separate U bicycle racks",role="outdoor")
