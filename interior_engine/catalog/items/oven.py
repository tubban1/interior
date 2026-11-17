"""Freestanding gas range: enamel hob with cast-iron grates and brass burner heads, back guard,
control fascia with chrome knobs, framed oven door with glass window onto a real enamel cavity
with racks, storage drawer and recessed toe kick."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic,boxes
from interior_engine.catalog.items.lamp import rod,lathe
def freestanding(p):
 o=root("oven_freestanding");w=p["width"];d=p["depth"];h=p["height"];c=p["body"];hob=p["cooktop"]
 # 2026-11-17 repair r4 (flat grey window with no cavity or frame, flat burner discs with no
 # grates, tiny floating knob stubs, plain box, oversized black plinth, hybrid hob):
 # - an unambiguous gas range: two cast-iron grates (frame, centre bar, fingers stopping short
 #   of each burner, feet) over four brass burner heads with black caps, and a back guard;
 # - the door is a frame (stiles + rails) holding a thick glass pane, recessed 6 mm, in front
 #   of a real dark-enamel oven cavity with two wire racks on side runners and a lamp;
 # - control fascia with six chrome knobs on bezels (grip ridge) and a black glass clock;
 # - storage drawer under the door and a 3 cm toe kick recessed 4 cm (no oversized plinth);
 # - all fronts are inset between full-height side panels with 3 mm reveals.
 # 2026-11-17 repair r5 (washed-out pale hob, tiny burners with no rings/crowns, featureless
 # sides and back, loose white back-guard strip):
 # - the default hob is black vitreous enamel/glass (ceramic_charcoal rendered pale grey-blue);
 # - each burner is a stainless spill ring, a wide brass head with a ring of flame ports, a
 #   black cap and an igniter, sized to fill its grate bay;
 # - the back guard is a full-width stainless upstand with a vent grille, sitting on the hob;
 # - side panels stand on a recessed dark base with levelling feet and carry a stainless top
 #   trim and rear vent louvres; the back has a service cover, louvres and a rating plate.
 st=1.5;yf=-d/2;g=.3;DT=3.9;enamel="ceramic_charcoal"
 hobm="glass_ceramic_black" if hob=="ceramic_charcoal" else hob
 trim="stainless"
 for s,nm in ((-1,"left"),(1,"right")):
  cube(o,"side_panel_"+nm,(st,d,h-2.5-3.0),(s*(w/2-st/2),0,(3.0+h-2.5)/2),c,1.5)
  cube(o,"side_top_trim_"+nm,(.5,d-.6,1.2),(s*(w/2-.1),0,h-3.3),trim,.5)
  boxes(o,"side_vent_louvres_"+nm,[((.3,14.0,.7),(s*(w/2-.02),d/2-12.0,10.0+i*1.8)) for i in range(6)],"metal_dark",.6,2)
  cube(o,"base_rail_"+nm,(1.2,d-8,2.9),(s*(w/2-2.0),0,.25+1.45),"metal_dark",.5)
  for fy,fn in ((yf+7.5,"front"),(d/2-5.0,"rear")):
   cylinder(o,"levelling_foot_%s_%s"%(nm,fn),1.7,3.1,(s*(w/2-2.6),fy,1.55),"metal_dark",24,.5)
 cube(o,"top_hob_surface",(w+.4,d+.6,2.5),(0,-.3,h-1.25),hobm,2.0)
 cube(o,"back_guard",(w+.3,3.0,6.3),(0,d/2-1.52,h-.3+3.15),trim,2.0)
 ng=max(5,int((w-8)/5.2))
 boxes(o,"back_guard_vent_grille",[((3.4,.3,1.0),((i-(ng-1)/2)*5.2,d/2-3.02,h+3.7)) for i in range(ng)],"metal_dark",.6,2)
 # Back: service cover, cooling louvres and rating plate on the rear panel.
 cube(o,"rear_service_cover",(w*.55,.3,24.0),(0,d/2-.16,20.0),trim,.6)
 boxes(o,"rear_vent_louvres",[((w*.5,.3,.8),(0,d/2-.16,h-16.0-i*2.0)) for i in range(7)],"metal_dark",.6,2)
 cube(o,"rear_rating_plate",(9.0,.3,5.0),(w*.3,d/2-.16,42.0),trim,.4)
 xi=w/2-st;xo=xi-g
 Fz1=h-2.5;Fz0=h-14.0;Dz1=Fz0-g;Dz0=15.3
 cube(o,"control_fascia",(2*xi,3.8,Fz1-Fz0),(0,yf+1.9,(Fz0+Fz1)/2),c,1.2)
 # Oven door frame + glass.
 sw=6.5;wx=xo-sw;wb,wt=7.0,11.0
 for s in (-1,1):
  cube(o,"oven_door_stile_%d"%s,(sw,DT,Dz1-Dz0),(s*(xo-sw/2),yf+DT/2,(Dz0+Dz1)/2),c,1.5)
 cube(o,"oven_door_frame",(2*wx,DT,wb),(0,yf+DT/2,Dz0+wb/2),c,1.5)
 cube(o,"oven_door_top_rail",(2*wx,DT,wt),(0,yf+DT/2,Dz1-wt/2),c,1.5)
 gz0,gz1=Dz0+wb,Dz1-wt
 cube(o,"oven_glass_window",(2*wx+1.0,.8,gz1-gz0+1.0),(0,yf+1.0,(gz0+gz1)/2),p["glass"],.3)
 L=w*.72;yh=yf-3.5;hz=Dz1-5.5
 rod(o,"oven_handle",(-L/2,yh,hz),(L/2,yh,hz),1.0,1.0,"stainless",24,.6)
 for i,x in enumerate((-L/2+1.5,L/2-1.5)):
  rod(o,"oven_handle_post_%d"%i,(x,yf+.3,hz),(x,yh,hz),.7,.7,"stainless",16,.1)
 # Storage drawer and recessed toe kick.
 cube(o,"storage_drawer",(2*xo,DT,Dz0-g-3.3),(0,yf+DT/2,(3.3+Dz0-g)/2),c,1.5)
 Ld=w*.36;dz=(3.3+Dz0-g)/2
 rod(o,"drawer_handle",(-Ld/2,yf-2.5,dz),(Ld/2,yf-2.5,dz),.7,.7,"stainless",20,.4)
 for i,x in enumerate((-Ld/2+1.2,Ld/2-1.2)):
  rod(o,"drawer_handle_post_%d"%i,(x,yf+.3,dz),(x,yf-2.5,dz),.5,.5,"stainless",16,.1)
 cube(o,"dark_kick_plinth",(2*xi,1.5,2.7),(0,yf+4.75,.3+1.35),"metal_dark",.4)
 # Carcase blocks around a hollow enamel oven cavity.
 cx=xi-3.0;cz0,cz1=Dz0+3.0,Dz1-3.0;cy0,cy1=yf+3.8,d/2-4.0;yb=d/2-.5
 cube(o,"range_carcase",(2*xi,yb-cy0,cz0-3.0),(0,(cy0+yb)/2,(3.0+cz0)/2),enamel,.8)
 cube(o,"range_carcase_upper",(2*xi,yb-cy0,h-2.6-cz1),(0,(cy0+yb)/2,(cz1+h-2.6)/2),enamel,.8)
 for s in (-1,1):
  cube(o,"oven_cavity_side_%d"%s,(xi-cx,yb-cy0,cz1-cz0),(s*(cx+xi)/2,(cy0+yb)/2,(cz0+cz1)/2),enamel,.6)
 cube(o,"oven_cavity_back",(2*cx,yb-cy1,cz1-cz0),(0,(cy1+yb)/2,(cz0+cz1)/2),enamel,.6)
 cube(o,"back_panel",(2*xi,.4,h-2.6-.5),(0,d/2-.3,.5+(h-3.1)/2),c,.4)
 for k,f in enumerate((.32,.62)):
  rz=cz0+(cz1-cz0)*f
  for s in (-1,1):
   cube(o,"oven_rack_runner_%d_%d"%(k,s),(1.0,cy1-cy0-1.0,.6),(s*(cx-.4),(cy0+1.0+cy1)/2,rz-.6),enamel,.2)
  ry0,ry1=cy0+2.0,cy1-1.0;n=9
  boxes(o,"oven_rack_wires_%d"%k,[((.35,ry1-ry0,.35),(-cx+1.2+i*(2*cx-2.4)/(n-1),(ry0+ry1)/2,rz)) for i in range(n)],"stainless",.6,2)
  xr=cx-.9
  line(o,"oven_rack_frame_%d"%k,[(-xr,ry0,rz),(xr,ry0,rz),(xr,ry1,rz),(-xr,ry1,rz),(-xr,ry0,rz)],2.5,"stainless")
 rod(o,"oven_lamp",(cx-4,cy1+.2,cz1-4),(cx-4,cy1-.5,cz1-4),1.4,1.4,"glass_opal",20,.2)
 # Controls: six knobs on chrome bezels with grip ridges, black glass clock in the middle.
 zk=(Fz0+Fz1)/2
 cube(o,"clock_display",(w*.16,.3,3.6),(0,yf-.05,zk),"glass_ceramic_black",.4)
 for i,f in enumerate((-.39,-.27,-.13,.13,.27,.39)):
  x=w*f
  rod(o,"knob_bezel_%d"%i,(x,yf+.1,zk),(x,yf-.4,zk),2.4,2.4,"stainless",32,.1)
  rod(o,"knob_%d"%i,(x,yf-.3,zk),(x,yf-3.0,zk),1.9,1.7,"stainless",32,.5)
  cube(o,"knob_grip_%d"%i,(.8,2.4,3.0),(x,yf-2.2,zk),"stainless",.3)
 # Gas hob: two cast-iron grates over four brass burners with black caps.
 gy0,gy1=yf+2.5,d/2-3.9;gm=(gy0+gy1)/2;zb0=h+1.0
 sizes=(1.0,.85,.85,1.1);k=0
 for s in (-1,1):
  gx0,gx1=(-(w/2-2),-.6) if s<0 else (.6,w/2-2);bx=(gx0+gx1)/2
  bars=[((gx1-gx0,1.0,1.0),(bx,gy0+.5,zb0+.5)),((gx1-gx0,1.0,1.0),(bx,gy1-.5,zb0+.5)),
        ((1.0,gy1-gy0-2.0,1.0),(gx0+.5,gm,zb0+.5)),((1.0,gy1-gy0-2.0,1.0),(gx1-.5,gm,zb0+.5)),
        ((gx1-gx0-2.0,1.0,1.0),(bx,gm,zb0+.5))]
  for fx in (gx0+.75,gx1-.75):
   for fy in (gy0+.75,gy1-.75):
    bars.append(((1.2,1.2,1.1),(fx,fy,h+.55)))
  for front in (True,False):
   by=(gy0+gm)/2 if front else (gm+gy1)/2;sc=sizes[k];R=5.4*sc;e=R+.8
   for a,b in ((gx0+.7,bx-e),(bx+e,gx1-.7)):
    bars.append(((b-a,.8,.9),((a+b)/2,by,zb0+.5)))
   ya,yb_=(gy0+.7,gm-.3) if front else (gm+.3,gy1-.7)
   for a,b in ((ya,by-e),(by+e,yb_)):
    bars.append(((.8,b-a,.9),(bx,(a+b)/2,zb0+.5)))
   bowl=lathe(o,"burner_spill_ring_%d"%k,[(0,h-.1),(R+1.8,h-.1),(R+1.8,h+.12),(R+1.45,h+.26),(0,h+.26)],trim,56)
   bowl.location=(bx/100,by/100,0)
   head=lathe(o,"burner_head_%d"%k,[(0,h+.2),(R,h+.2),(R,h+.9),(R-.4,h+1.15),(0,h+1.15)],"brass",56)
   head.location=(bx/100,by/100,0)
   npt=20
   boxes(o,"burner_flame_ports_%d"%k,[((.5,.5,.42),(bx+(R-.08)*math.cos(2*math.pi*j/npt),by+(R-.08)*math.sin(2*math.pi*j/npt),h+.62)) for j in range(npt)],"metal_dark",.6,2)
   cap=lathe(o,"burner_cap_%d"%k,[(0,h+1.1),(R-.9,h+1.1),(R-.8,h+1.5),(R-1.5,h+1.85),(0,h+1.9)],"metal_dark",56)
   cap.location=(bx/100,by/100,0)
   rod(o,"burner_igniter_%d"%k,(bx+(R+.9)*.7071,by-(R+.9)*.7071,h+.1),(bx+(R+.9)*.7071,by-(R+.9)*.7071,h+1.25),.24,.2,"lacquer_cream",12,.08)
   k+=1
  boxes(o,"burner_grate_%d"%(0 if s<0 else 1),bars,"metal_dark",1.5,2)
 set_dynamic(o,component_rules={"fixed_parts":["range_carcase","top_hob_surface","oven_door_frame","oven_glass_window"],"repeat_modules":["burner_head_%d"%j for j in range(4)],"material_slots":{"body":"metal","hob":"ceramic","window":"glass"},"anchor_rules":{"gas_and_electrical_certification":False,"heat_clearance_unverified":True}})
 return o
def install(register):
 p={"width":number("width",60,54,90,"Freestanding oven range width"),"depth":number("depth",60,55,73,"Freestanding cooker depth"),"height":number("height",86,80,92,"Cooktop above floor"),"body":choice("lacquer_cream",("lacquer_cream","stainless","metal_dark"),"Oven exterior"),"cooktop":choice("ceramic_charcoal",("ceramic_charcoal","stainless"),"Range top approximation"),"glass":choice("glass",("glass","ceramic_charcoal"),"Oven door heat-resistant proxy")}
 md={"bbox_cm":{"min":[-30.2,-34.5,0],"max":[30.2,30,92],"size":[60.4,64.5,92]},"mount":"floor","role":"appliances","clearance_cm":{"front":90,"side":45,"behind":20},"support_surfaces":[],"description":"Free-standing cooker with real four raised burner disks, knob row and windowed oven door; not a functioning or certified heat device."}
 register("oven","freestanding",freestanding,p,md,[{"relation":"floor","description":"Maintain cooker-specific heat and electrical clearance; installation requires a professional."}],catalog_label_params=["width","height","body"])
