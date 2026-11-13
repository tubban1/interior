"""Windows S1 slots 121-130: independently modeled functional topology."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._casework import set_dynamic
FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")
SPECS={
"exercise_mat":("fitness",180,65,2),
"home_climbing_wall":("panel",120,35,240),
"keyboard_tray":("foldaway",75,35,12),
"monitor":("curved",82,24,52),
"monitor_arm":("single",65,35,55),
"mouse_pad":("standard",30,24,1),
"blind":("roller",110,12,180),
"canopy_fabric":("shade_sail",280,260,20),
"mosquito_net":("door",100,12,210),
"screen_fabric":("roller",140,15,180)}
def B(o,n,s,p,m="oak"):return cube(o,n,s,p,m,bevel_mm=.7)
def C(o,n,r,h,p,m="metal_dark"):return cylinder(o,n,r,h,p,m,vertices=32,bevel_mm=.5)
def L(o,n,a,b,m="metal_dark",r=3):return line(o,n,[a,b],r,m)
def D(p):return p["width"],p["depth"],p["height"],p["finish"]
def F(o,top):
 set_dynamic(o,component_rules={"topology":top,"material_slots":{"main":"existing_pbr"}},support_surfaces=[])
 return o
def exercise_mat(p):
 w,d,h,m=D(p);o=root("exercise_mat_fitness")
 B(o,"foam_core",(w,d,h*.7),(0,0,h*.45),"lacquer_sage")
 for x in (-w*.48,w*.48):B(o,"bound_edge_"+str(x),(2,d,h*.9),(x,0,h*.5),"leather_black")
 for i in range(7):L(o,"grip_line_"+str(i),(-w*.4,-d*.35+i*d*.115,h*.92),(w*.4,-d*.35+i*d*.115,h*.92),"lacquer_cream",1)
 C(o,"rolled_carry_strap",3,3,(w*.35,0,h*.9),m)
 return F(o,"foam exercise mat with edge binding, seven grip ribs and carrying strap")
def home_climbing_wall(p):
 w,d,h,m=D(p);o=root("home_climbing_wall_panel")
 B(o,"plywood_back",(w,5,h),(0,d*.35,h/2),m)
 for x in (-w*.42,w*.42):B(o,"structural_rail_"+str(x),(6,d*.45,h),(x,d*.18,h/2),"metal_dark")
 for j in range(5):
  for i in range(3):
   x=(i-1)*w*.29+(j%2)*w*.06;z=h*(.14+j*.17)
   C(o,"bolt_hold_%d_%d"%(j,i),6+j%3,6,(x,d*.23,z),"lacquer_sage")
 for z in (h*.06,h*.94):B(o,"anchor_crossbar_"+str(z),(w*.85,4,5),(0,d*.35,z),"metal_dark")
 return F(o,"climbing panel with alternating bolt-on holds, vertical rails and anchors")
def keyboard_tray(p):
 w,d,h,m=D(p);o=root("keyboard_tray_foldaway")
 B(o,"tray",(w,d,2),(0,0,h*.28),m)
 B(o,"front_lip",(w,2,3),(0,-d*.48,h*.36),m)
 for x in (-w*.43,w*.43):
  B(o,"telescopic_rail_"+str(x),(3,d*.9,3),(x,0,h*.58),"metal_dark")
  L(o,"hinged_support_"+str(x),(x,-d*.4,h*.3),(x,d*.35,h*.85),"stainless",3)
 B(o,"rear_mount",(w*.82,4,4),(0,d*.43,h*.83),"metal_dark")
 return F(o,"folding keyboard shelf with paired telescopic rails and hinged brackets")
def monitor(p):
 w,d,h,m=D(p);o=root("monitor_curved")
 for i in range(13):
  x=-w*.47+i*w*.078
  y=d*.22*(1-(x/(w*.5))**2)
  B(o,"curved_display_segment_%02d"%i,(w*.081,2,h*.66),(x,y,h*.61),"metal_dark")
  B(o,"emissive_panel_%02d"%i,(w*.076,.6,h*.61),(x,y-1.3,h*.61),"glass_clear")
 C(o,"neck",2,h*.2,(0,d*.12,h*.18),"metal_dark")
 B(o,"pedestal",(w*.28,d*.65,2),(0,0,1),"metal_dark")
 return F(o,"thirteen-facet curved screen, front glass, central neck and pedestal")
def monitor_arm(p):
 w,d,h,m=D(p);o=root("monitor_arm_single")
 B(o,"desk_clamp",(12,d*.38,7),(0,0,4),"metal_dark")
 C(o,"vertical_pole",3,h*.72,(0,0,h*.42),"stainless")
 L(o,"lower_articulated_link",(0,0,h*.67),(w*.34,0,h*.83),"metal_dark",8)
 C(o,"elbow_joint",5,7,(w*.34,0,h*.83),"stainless")
 L(o,"upper_articulated_link",(w*.34,0,h*.83),(w*.75,0,h*.72),"metal_dark",7)
 B(o,"vesa_plate",(16,3,16),(w*.75,0,h*.72),"metal_dark")
 for x in (-5,5):
  for z in (-5,5):C(o,"vesa_bolt_%s_%s"%(x,z),1,2,(w*.75+x,-2,h*.72+z),"stainless")
 return F(o,"desk clamp, articulated dual links, elbow pivot and four-hole VESA plate")
def mouse_pad(p):
 w,d,h,m=D(p);o=root("mouse_pad_standard")
 B(o,"rubber_backing",(w,d,h*.45),(0,0,h*.25),"metal_dark")
 B(o,"woven_surface",(w*.97,d*.96,h*.4),(0,0,h*.7),"lacquer_sage")
 for x in (-w*.49,w*.49):L(o,"stitched_side_"+str(x),(x,-d*.45,h*.8),(x,d*.45,h*.8),"lacquer_cream",.7)
 for y in (-d*.49,d*.49):L(o,"stitched_end_"+str(y),(-w*.45,y,h*.8),(w*.45,y,h*.8),"lacquer_cream",.7)
 return F(o,"thin stitched woven mouse mat with rubber substrate and edge binding")
def blind(p):
 w,d,h,m=D(p);o=root("blind_roller")
 C(o,"roller_tube",4,w,(0,0,h*.97),"metal_dark")
 B(o,"woven_shade",(w*.94,1,h*.88),(0,0,h*.48),"lacquer_cream")
 B(o,"weighted_hem",(w*.95,3,3),(0,0,h*.045),"metal_dark")
 for x in (-w*.48,w*.48):B(o,"ceiling_bracket_"+str(x),(5,d*.7,8),(x,0,h*.95),"metal_dark")
 for i in range(9):L(o,"weave_line_%d"%i,(-w*.44,0,h*(.1+i*.095)),(w*.44,0,h*(.1+i*.095)),"lacquer_sage",.6)
 return F(o,"roller blind with overhead tube, woven panel, weighted hem and brackets")
def canopy_fabric(p):
 w,d,h,m=D(p);o=root("canopy_fabric_shade_sail")
 corners=[(-w*.48,-d*.48,h*.45),(w*.48,-d*.48,h*.72),(w*.48,d*.48,h*.55),(-w*.48,d*.48,h*.9)]
 for i in range(4):
  a=corners[i];b=corners[(i+1)%4]
  L(o,"tensioned_perimeter_%d"%i,a,b,"lacquer_cream",5)
  C(o,"corner_eyelet_%d"%i,4,2,a,"stainless")
 for i in range(1,12):
  t=i/12
  a=tuple(corners[0][k]*(1-t)+corners[3][k]*t for k in range(3))
  b=tuple(corners[1][k]*(1-t)+corners[2][k]*t for k in range(3))
  L(o,"fabric_weft_%02d"%i,a,b,"lacquer_cream",4)
 for i in range(1,12):
  t=i/12
  a=tuple(corners[0][k]*(1-t)+corners[1][k]*t for k in range(3))
  b=tuple(corners[3][k]*(1-t)+corners[2][k]*t for k in range(3))
  L(o,"fabric_warp_%02d"%i,a,b,"lacquer_cream",4)
 return F(o,"four-corner tensioned shade sail with woven cross-grid and reinforced eyelets")
def mosquito_net(p):
 w,d,h,m=D(p);o=root("mosquito_net_door")
 B(o,"header",(w,4,5),(0,0,h-3),"metal_dark")
 for x in (-w*.49,w*.49):B(o,"vertical_track_"+str(x),(3,4,h),(x,0,h*.5),"metal_dark")
 for i in range(18):
  x=-w*.46+i*w*.054
  L(o,"mesh_vertical_%02d"%i,(x,0,5),(x,0,h-6),"lacquer_cream",.7)
 for i in range(27):
  z=6+i*(h-12)/26
  L(o,"mesh_horizontal_%02d"%i,(-w*.46,0,z),(w*.46,0,z),"lacquer_cream",.7)
 B(o,"magnetic_center_strip",(2,3,h*.91),(0,-2,h*.5),"metal_dark")
 return F(o,"full-height insect screen with woven mesh, magnetic central seam and tracks")
def screen_fabric(p):
 w,d,h,m=D(p);o=root("screen_fabric_roller")
 C(o,"roller_core",4,w,(0,0,h*.96),"metal_dark")
 B(o,"projection_fabric",(w*.95,1,h*.88),(0,0,h*.49),"lacquer_cream")
 B(o,"black_border_top",(w*.95,1,5),(0,-1,h*.91),"metal_dark")
 for x in (-w*.46,w*.46):B(o,"mask_side_"+str(x),(3,2,h*.85),(x,-1,h*.48),"metal_dark")
 B(o,"bottom_tension_bar",(w*.97,3,3),(0,0,h*.045),"metal_dark")
 C(o,"pull_ring",3,2,(0,0,h*.025),"stainless")
 return F(o,"retractable projection screen with roller housing, masking and tension bar")
