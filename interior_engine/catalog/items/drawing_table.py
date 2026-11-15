"""Fixed-angle drafting desk with angled board, pivot supports and pencil gutter."""
import math
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def fixed(p):
 o=root("drawing_table_fixed");w=p["width"];d=p["depth"];h=p["height"];angle=math.radians(p["tilt_deg"]);m=p["frame"]
 x=w/2-8
 y=d/2*math.cos(angle)-7
 def underside(yy):
  return h+2+yy*math.tan(angle)-1.4/math.cos(angle)
 def support_axis(yy):
  return underside(yy)-2.2/math.cos(angle)
 def leg_top(yy):
  return support_axis(yy)-1.9
 for a,sx in enumerate((-1,1)):
  for b,sy in enumerate((-1,1)):
   yy=sy*y;top=leg_top(yy)
   cube(o,"drafting_leg_%d_%d"%(a,b),(5,5,top),(sx*x,yy,top/2),m,1.2)
 for side,yy in (("front",-y),("rear",y)):
  cube(o,"base_apron_"+side,(w-10,4,7),(0,yy,leg_top(yy)-3.5),m,1)
 for side,xx in (("left",-x),("right",x)):
  line(o,"tilt_support_"+side,[(xx,-y-2,support_axis(-y-2)),(xx,y+2,support_axis(y+2))],23,m)
 board=cube(o,"angled_drawing_board",(w,d,2.8),(0,0,h+2),p["board"],2.0)
 board.rotation_euler[0]=angle
 # Attach the lip at the actual low edge of the tilted board.
 front=-d*math.cos(angle)/2
 edge_top=h+2-d*math.sin(angle)/2+1.4*math.cos(angle)
 cube(o,"front_pencil_trough",(w*.88,4.5,3),(0,front-1,edge_top-.4),p["hardware"],.8)
 for sx,n in ((-1,"left"),(1,"right")):
  cube(o,"tilt_lock_plate_"+n,(5,2,7),(sx*x,-y,underside(-y)-3.5),p["hardware"],.5)
 set_dynamic(o,support_surfaces=[{"name":"drafting_surface","kind":"worktop","surface_height_cm":h+2,"size_cm":[w-8,d-8],"center_cm":[0,0,h+2],"max_load_kg":20}],component_rules={"fixed_parts":["angled_drawing_board","front_pencil_trough"],"reposition_supports":["drafting_leg_0_0","drafting_leg_0_1","drafting_leg_1_0","drafting_leg_1_1"],"material_slots":{"board":"wood_or_lacquer","legs":"wood","hardware":"metal"},"anchor_rules":{"tilt_degree_design_static":True}})
 return o
def install(register):
 p={"width":number("width",128,100,165,"Drafting board outside width"),"depth":number("depth",78,65,95,"Drawing board working depth"),"height":number("height",83,75,98,"Base drafting hinge height"),"tilt_deg":number("tilt_deg",18,10,30,"Static angled drafting face"),"board":choice("oak",("oak","lacquer_cream","walnut"),"Surface wood"),"frame":choice("walnut",("walnut","oak","metal_dark"),"Structural leg frame"),"hardware":choice("brass",("brass","metal_dark","stainless"),"Pencil lip and angle plates")}
 p["tilt_deg"]["unit"]="degrees"
 md={"bbox_cm":{"min":[-64,-42,0],"max":[64,42,105],"size":[128,84,105]},"mount":"floor","role":"workstations","clearance_cm":{"front":75,"side":35},"support_surfaces":[],"description":"Angled drafting desk with real tilted wood board, sloped support rails, four legs and fixed pencil-catching trough."}
 register("drawing_table","fixed",fixed,p,md,[{"relation":"floor","description":"Clear seated drawing access and back-board tilt clearance."}],catalog_label_params=["width","tilt_deg","board"])
