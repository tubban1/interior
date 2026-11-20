"""Freestanding EV charger pedestal with control face, physical cable loop and plug cradle."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line,soft,tapered_leg
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items.carafe import _catmull
def _mat(name,base,color,emit=None,strength=0.0,**inputs):
 """Form-local material variant (named copy of a stock material): screen glass, lit LCD,
 UI glyphs and the LED light bar. Non-white base colours; glass keeps transmission 0.5."""
 import bpy
 from interior_engine.materials.pbr import create,rgba
 key="Interior/"+name;m=bpy.data.materials.get(key)
 if m is not None:return m
 m=create(base).copy();m.name=key
 p=[n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"][0]
 p.inputs["Base Color"].default_value=rgba(color)
 if emit:
  p.inputs["Emission Color"].default_value=rgba(emit);p.inputs["Emission Strength"].default_value=strength
 for k,v in inputs.items():p.inputs[k].default_value=v
 c=rgba(color);m.diffuse_color=(c[0],c[1],c[2],m.diffuse_color[3])
 return m
def _use(ob,m):
 ob.data.materials[0]=m;return ob
def _cyl_x(o,part,r,length,center,mat,verts=48,bevel=1.0):
 c=cylinder(o,part,r,length,center,mat,verts,bevel);c.rotation_euler[1]=math.pi/2;return c
def _cyl_y(o,part,r,length,center,mat,verts=48,bevel=1.0):
 c=cylinder(o,part,r,length,center,mat,verts,bevel);c.rotation_euler[0]=math.pi/2;return c
def pedestal(p):
 o=root("charging_wallbox_pedestal");h=p["height"];post=p["post_width"];body=p["housing"];hw=p["hardware"]
 # 2026-11-20 repair r23 (reviewer: plug a plain block, housing a sharp-edged bare box, screen a
 # flat black slab, LEDs floating 5 mm proud, cable without strain relief/gland). Rebuilt as a
 # rounded housing with rain hood, split fascia with flush LED light bar, bezel + glass-covered
 # lit display, RFID pad, side vents, rear service cover, a round Type 2 style connector with
 # pistol grip in a cup holster, booted cable gland and an anchored base plate with plinth shroud.
 P=post+21  # base plate
 cube(o,"ground_plate",(P,P,2),(0,0,1),"metal_dark",5)
 cube(o,"plinth_shroud",(post+8,post+8,6),(0,0,1.7+3),p["post"],8)
 for i,(sx,sy) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1))):
  x,y=sx*(P/2-3.2),sy*(P/2-3.2)
  cylinder(o,"anchor_washer_%d"%i,1.7,.3,(x,y,2.05),"stainless",32,.5)
  cylinder(o,"anchor_bolt_%d"%i,1.3,1.0,(x,y,2.6),"stainless",6,.6)
  cylinder(o,"anchor_stud_%d"%i,.6,.9,(x,y,3.45),"stainless",20,.3)
 cube(o,"pedestal_shaft",(post,post,h-13.5),(0,0,1.5+(h-13.5)/2),p["post"],1.5)
 # Housing: rounded 34x24x50 cm body; the shaft runs up inside it (rear face 1 cm inside).
 yb=post/2+1;yf=yb-24;yc=(yf+yb)/2  # housing back / front / centre
 soft(o,"wallbox_carcass",(34,24,50),(0,yc,h-27),body,3)
 cube(o,"rain_hood",(36,27,2.4),(0,yc-1,h-1.2),p["post"],10)
 cube(o,"shaft_collar",(post+3,post+2,3),(0,-.5,h-52-1.2),p["post"],1.2)
 # Front fascia in two pieces with the LED light bar set into the groove between them,
 # its face 1 mm behind the fascia face (flush inset, nothing proud of the panel).
 ff=yf-1.1;fy=yf-.5  # fascia front face / centre (1.2 thick, 1 mm into the housing)
 cube(o,"front_fascia_frame",(28,1.2,23.2),(0,fy,h-6-11.6),"metal_dark",3)
 cube(o,"front_fascia_lower",(28,1.2,16.8),(0,fy,h-48+8.4),"metal_dark",3)
 led=_mat("ev_led_bar_green","glass_opal","#2E9E6A","#3BE08E",3.0)
 _use(cube(o,"status_led_bar",(27.4,(yf+.3)-(ff+.1),1.5),(0,((yf+.3)+(ff+.1))/2,h-30.5),"metal_dark",.4),led)
 # Display: bezel frame, lit LCD with UI glyphs, tinted cover glass inside the bezel.
 zd=h-19
 for nm,sz,dx,dz in (("top",(21,1.0,1.3),0,6.85),("bottom",(21,1.0,1.3),0,-6.85),
                     ("left",(1.3,1.0,12.6),-9.85,0),("right",(1.3,1.0,12.6),9.85,0)):
  cube(o,"display_bezel_"+nm,sz,(dx,ff-.4,zd+dz),"vinyl_charcoal",2)
 lcd=_mat("ev_lcd_panel","display_gloss_black","#0E1A22","#14425A",1.2)
 _use(cube(o,"touch_display_black",(18.8,.4,12.8),(0,ff,zd),"metal_dark",.5),lcd)
 ui=_mat("ev_display_glyph","glass_opal","#5FA9BE","#A8E6F5",5.0)
 for k,(w,dx,dz,th) in enumerate(((14,0,4.6,.5),(9,-2.5,1.6,1.4),(6,-4,-1,.7),(14,0,-4,1.4))):
  _use(cube(o,"status_display" if k==0 else "display_glyph_%d"%k,(w,.2,th),(dx,ff-.25,zd+dz),"metal_dark",.3),ui)
 # Smoked cover glass: dark tint so the lit LCD/glyphs read through it (a pale tint rendered
 # as a frosted grey slab in v1); blended, no raytraced refraction, high specular glints.
 glass=_mat("ev_screen_glass","glass_clear","#27323A",None,0,**{"Transmission Weight":.5,"Specular IOR Level":.9,"Roughness":.03,"Coat Weight":1.0,"Coat Roughness":.02})
 glass.use_raytrace_refraction=False;glass.surface_render_method="BLENDED"
 _use(cube(o,"display_cover_glass",(18.8,.35,12.8),(0,ff-.675,zd),"metal_dark",.5),glass)
 cube(o,"brand_badge",(8,.3,1.0),(0,ff-.1,h-9),hw,.6)
 # RFID card pad on the lower fascia with a raised ring icon.
 _cyl_y(o,"rfid_pad",3.4,.4,(0,ff-.15,h-39),"vinyl_charcoal",48,.8)
 ring=[(2.2*math.cos(t*math.pi/24),ff-.4,h-39+2.2*math.sin(t*math.pi/24)) for t in range(48)]
 line(o,"rfid_icon_ring",ring+[ring[0]],1.2,hw)
 # Side ventilation louvres (both flanks, below the holster) and rear service cover.
 for side,sx in (("left",-1),("right",1)):
  for k in range(4):
   cube(o,"vent_louvre_%s_%d"%(side,k),(.8,14,.7),(sx*17.2,yc,h-46+2*k),"metal_dark",1.5)
 cube(o,"rear_service_cover",(26,.6,36),(0,yb+.2,h-27),body,2)
 for k,(sx,dz) in enumerate(((-1,-16),(1,-16),(-1,16),(1,16))):
  _cyl_y(o,"rear_cover_screw_%d"%k,.45,.3,(sx*11.5,yb+.6,h-27+dz),"stainless",20,.4)
 # Holster on the right flank: mount plate + round cup; the connector head docks into it.
 zc=h-25
 cube(o,"holster_mount_plate",(1.6,12,18),(17.6,yc,zc),"metal_dark",3)
 _cyl_x(o,"plug_holster",3.7,4.5,(20.45,yc,zc),"rubber_black",48,2)
 rim=[(22.7,yc+3.7*math.cos(t*math.pi/24),zc+3.7*math.sin(t*math.pi/24)) for t in range(48)]
 line(o,"holster_rim",rim+[rim[0]],4,"rubber_black")
 # Type 2 style connector: round head, hardware collar, angled pistol grip with finger loop.
 _cyl_x(o,"electric_vehicle_plug",3.0,5.3,(23.35,yc,zc),"rubber_black",48,3)
 _cyl_x(o,"plug_collar_ring",3.2,1.2,(24.8,yc,zc),hw,48,2)
 line(o,"plug_grip",_catmull([(25.6,yc,zc+.3),(28.5,yc,zc-1.0),(31.0,yc,zc-3.0)],6),14,"rubber_black")
 line(o,"plug_finger_loop",_catmull([(24.6,yc,zc+2.4),(27,yc,zc+4.0),(30.3,yc,zc+2.4),(31.2,yc,zc-2.0)],6),7,"rubber_black")
 tapered_leg(o,"plug_strain_relief",3.0,2.2,4.4,(31.4,yc,zc-5.4),"rubber_black",24)
 # Cable entry: hex gland nut under the housing plus a rubber strain-relief boot.
 gx,gy=11,yf+5
 cylinder(o,"cable_gland_nut",1.9,1.4,(gx,gy,h-52.6),"stainless",6,.5)
 tapered_leg(o,"cable_gland_boot",3.0,2.2,5.6,(gx,gy,h-56),"rubber_black",24)
 path=[(gx,gy,h-58.5),(gx+.3,gy-.5,h-70),(13,gy-1,h-82),(18,gy-1,h-88),(25,gy+.5,h-86),
       (30,yc-3.5,h-74),(31.6,yc-.7,h-45),(31.4,yc,zc-7.0)]
 line(o,"hanging_charge_cable",_catmull(path,8),9,"cable_dark")  # smooth drooping loop
 set_dynamic(o,component_rules={"fixed_parts":["ground_plate","pedestal_shaft","shaft_collar","wallbox_carcass"],"regenerated_parts":["hanging_charge_cable"],"material_slots":{"housing":"painted_metal","pedestal":"metal","cable":"black_polymer_proxy"},"anchor_rules":{"electric_vehicle_equipment_unverified":True,"plug_not_operable":True}})
 return o
def install(register):
 p={"height":number("height",145,125,173,"Total charging pedestal equipment height"),"post_width":number("post_width",13,10,18,"Structural post width"),"housing":choice("lacquer_cream",("lacquer_cream","metal_dark","lacquer_sage"),"Wallbox outer body"),"post":choice("metal_dark",("metal_dark","stainless"),"Pedestal pole"),"hardware":choice("stainless",("stainless","metal_dark"),"Fixing/plug housing")}
 md={"bbox_cm":{"min":[-18,-19,0],"max":[32.88,17,145],"size":[50.88,36,145]},"mount":"floor","role":"infrastructure","clearance_cm":{"front":90,"side":65},"support_surfaces":[],"description":"Standalone non-functional EV wallbox display with cable loop, plug cradle and anchored metal pole. No electrical or charging claims."}
 register("charging_wallbox","pedestal",pedestal,p,md,[{"relation":"floor","description":"Vehicle charging spaces require certified electrical equipment and accessible mounting clearances."}],catalog_label_params=["height","housing","post_width"])
