"""Freestanding gas range: enamel hob with cast-iron grates and brass burner heads, flat top,
control fascia with chrome knobs, framed oven door with glass window onto a real enamel cavity
with racks, storage drawer and recessed toe kick."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic,boxes
from interior_engine.catalog.items.lamp import rod,lathe
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items.tableware import material_variant,clear_glass
_HEX=((0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5))
def _variant(base,key,ramp,rough,spec):
 # Form-local finish: recoloured copy of a palette material with a lower specular level, so a
 # black part stays black under the bright studio sky instead of hazing to pale grey.
 m=material_variant(base,key,ramp=ramp,rough=rough)
 for n in m.node_tree.nodes:
  if n.type=="BSDF_PRINCIPLED":n.inputs["Specular IOR Level"].default_value=spec
 return m
def _setmat(ob,mat):
 for i in range(len(ob.data.materials)):ob.data.materials[i]=mat
 return ob
def _box(V,F,x0,x1,y0,y1,z0,z1):
 b=len(V)
 for z in (z0,z1):
  for y in (y0,y1):
   for x in (x0,x1):V.append((x,y,z))
 F.extend(tuple(b+i for i in f) for f in _HEX)
def _finger(V,F,S,u,L,wf,zb0,zb1,zt):
 # Pan-support finger from S (x,y) along the unit axis u for L cm: flat top at zt, underside
 # rising from zb0 at the root to zb1 at the tip.
 b=len(V);v=(-u[1],u[0])
 for top in (0,1):
  for sy in (-1,1):
   for dx in (0,1):
    V.append((S[0]+u[0]*L*dx+v[0]*sy*wf/2,S[1]+u[1]*L*dx+v[1]*sy*wf/2,zt if top else (zb1 if dx else zb0)))
 F.extend(tuple(b+i for i in f) for f in _HEX)
def _ring(V,F,x0,x1,y0,y1,t,z0,z1):
 # Rectangular frame (bar width t) as one closed solid: outer / inner loops, bottom then top.
 b=len(V)
 for z in (z0,z1):
  V.extend([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),(x0+t,y0+t,z),(x1-t,y0+t,z),(x1-t,y1-t,z),(x0+t,y1-t,z)])
 for k in range(4):
  k1=(k+1)%4
  F.extend([(b+8+k,b+8+k1,b+12+k1,b+12+k),(b+k,b+4+k,b+4+k1,b+k1),(b+k,b+k1,b+8+k1,b+8+k),(b+4+k,b+12+k,b+12+k1,b+4+k1)])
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
 # 2026-11-17 repair r7 (placeholder cutout and label on the back, pasted-on side louvres, thin
 # rear upstand strip, hob/grate tone flipping with the view angle):
 # - plain side panels; the back is one flat panel with a single row of cooling louvres;
 # - no upstand: a flat-top range whose grates are the highest part (h + 2 cm);
 # - the default hob is matte black enamel and the grates matte cast iron, so neither mirrors
 #   the sky and both stay black from every angle.
 # 2026-11-17 repair r9 (grates and hob both hazed to the same pale grey, flat grid grates with
 # no pan supports, small off-centre burners of four sizes, 2.5 cm hob, murky floating racks):
 # - Form-local finishes: near-black satin enamel hob and matte black cast iron with a low
 #   specular level, so they stay black under the studio sky and differ in sheen;
 # - the hob is a 4 cm pressed top: 3 cm slab with a raised perimeter lip around a spill well;
 # - each cast-iron pan support is one casting: frame on six feet, centre bar, and four raised
 #   fingers per burner (flat top 1.3 cm above the frame, underside rising to the tip) that
 #   converge over the burner cap, which puts each burner visibly dead centre of its support;
 # - burners come in two sizes with a clear logic: large front pair, medium rear pair;
 # - the door glass is smoked alpha-blended glass (no refraction lens), and the racks are
 #   heavier chrome racks on stainless side ladders, so they read as supported racks.
 st=1.5;yf=-d/2;g=.3;DT=3.9;enamel="ceramic_charcoal"
 HT=4.0;T=h-HT;zw=h-1.0
 hobmat=_variant("ceramic_charcoal","oven_hob_enamel_r9",("#131416","#1B1C1F"),.42,.3) if hob=="ceramic_charcoal" else None
 iron=_variant("rubber_black","oven_cast_iron_r9",("#090A0B","#121314"),.82,.18)
 trim="stainless"
 for s,nm in ((-1,"left"),(1,"right")):
  cube(o,"side_panel_"+nm,(st,d,T-3.0),(s*(w/2-st/2),0,(3.0+T)/2),c,1.5)
  cube(o,"side_top_trim_"+nm,(.5,d-.6,1.2),(s*(w/2-.1),0,T-.8),trim,.5)
  cube(o,"base_rail_"+nm,(1.2,d-8,2.9),(s*(w/2-2.0),0,.25+1.45),"metal_dark",.5)
  for fy,fn in ((yf+7.5,"front"),(d/2-5.0,"rear")):
   cylinder(o,"levelling_foot_%s_%s"%(nm,fn),1.7,3.1,(s*(w/2-2.6),fy,1.55),"metal_dark",24,.5)
 top=cube(o,"top_hob_surface",(w+.4,d+.6,HT-1.0),(0,-.3,zw-(HT-1.0)/2),hob,2.0)
 V=[];F=[];_ring(V,F,-w/2,w/2,-d/2-.4,d/2-.2,2.4,zw-.2,h)
 lip=mesh_object(o,"hob_raised_lip",V,F,[hob],smooth=False,bevel_mm=2.0)
 if hobmat:_setmat(top,hobmat);_setmat(lip,hobmat)
 # Back: cooling louvres on the plain rear panel.
 boxes(o,"rear_vent_louvres",[((w*.5,.3,.8),(0,d/2-.16,h-16.0-i*2.0)) for i in range(7)],"metal_dark",.6,2)
 xi=w/2-st;xo=xi-g
 Fz1=T;Fz0=h-14.0;Dz1=Fz0-g;Dz0=15.3
 cube(o,"control_fascia",(2*xi,3.8,Fz1-Fz0),(0,yf+1.9,(Fz0+Fz1)/2),c,1.2)
 # Oven door frame + glass.
 sw=6.5;wx=xo-sw;wb,wt=7.0,11.0
 for s in (-1,1):
  cube(o,"oven_door_stile_%d"%s,(sw,DT,Dz1-Dz0),(s*(xo-sw/2),yf+DT/2,(Dz0+Dz1)/2),c,1.5)
 cube(o,"oven_door_frame",(2*wx,DT,wb),(0,yf+DT/2,Dz0+wb/2),c,1.5)
 cube(o,"oven_door_top_rail",(2*wx,DT,wt),(0,yf+DT/2,Dz1-wt/2),c,1.5)
 gz0,gz1=Dz0+wb,Dz1-wt
 pane=cube(o,"oven_glass_window",(2*wx+1.0,.8,gz1-gz0+1.0),(0,yf+1.0,(gz0+gz1)/2),p["glass"],.3)
 if p["glass"]=="glass":_setmat(pane,clear_glass("oven_door_glass_r9","#2E3438",.36,.05))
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
 cube(o,"range_carcase_upper",(2*xi,yb-cy0,T-.1-cz1),(0,(cy0+yb)/2,(cz1+T-.1)/2),enamel,.8)
 for s in (-1,1):
  cube(o,"oven_cavity_side_%d"%s,(xi-cx,yb-cy0,cz1-cz0),(s*(cx+xi)/2,(cy0+yb)/2,(cz0+cz1)/2),enamel,.6)
 cube(o,"oven_cavity_back",(2*cx,yb-cy1,cz1-cz0),(0,(cy1+yb)/2,(cz0+cz1)/2),enamel,.6)
 cube(o,"back_panel",(2*xi,.4,T-.6),(0,d/2-.3,.5+(T-.6)/2),c,.4)
 for s_ in (-1,1):
  boxes(o,"oven_rack_ladder_%d"%s_,[((.4,.4,cz1-cz0-4.0),(s_*(cx-.15),yy,(cz0+cz1)/2)) for yy in (cy0+5.0,cy1-5.0)],"stainless",.6,2)
 for k,f in enumerate((.32,.62)):
  rz=cz0+(cz1-cz0)*f
  for s in (-1,1):
   cube(o,"oven_rack_runner_%d_%d"%(k,s),(1.0,cy1-cy0-1.0,.6),(s*(cx-.4),(cy0+1.0+cy1)/2,rz-.6),"stainless",.2)
  ry0,ry1=cy0+2.0,cy1-1.0;n=11;xr=cx-.9
  wires=[((.42,ry1-ry0,.42),(-cx+1.6+i*(2*cx-3.2)/(n-1),(ry0+ry1)/2,rz)) for i in range(n)]
  wires+=[((2*xr,.42,.42),(0,ry0+(ry1-ry0)*q,rz-.3)) for q in (.3,.7)]
  boxes(o,"oven_rack_wires_%d"%k,wires,"stainless",.6,2)
  line(o,"oven_rack_frame_%d"%k,[(-xr,ry0,rz),(xr,ry0,rz),(xr,ry1,rz),(-xr,ry1,rz),(-xr,ry0,rz)],3.2,"stainless")
 rod(o,"oven_lamp",(cx-4,cy1+.2,cz1-4),(cx-4,cy1-.5,cz1-4),1.4,1.4,"glass_opal",20,.2)
 # Controls: six knobs on chrome bezels with grip ridges, black glass clock in the middle.
 zk=(Fz0+Fz1)/2
 cube(o,"clock_display",(w*.16,.3,3.6),(0,yf-.05,zk),"glass_ceramic_black",.4)
 for i,f in enumerate((-.39,-.27,-.13,.13,.27,.39)):
  x=w*f
  rod(o,"knob_bezel_%d"%i,(x,yf+.1,zk),(x,yf-.4,zk),2.4,2.4,"stainless",32,.1)
  rod(o,"knob_%d"%i,(x,yf-.3,zk),(x,yf-3.0,zk),1.9,1.7,"stainless",32,.5)
  cube(o,"knob_grip_%d"%i,(.8,2.4,3.0),(x,yf-2.2,zk),"stainless",.3)
 # Gas hob: two cast-iron pan supports standing in the spill well over four brass burners.
 gy0,gy1=-d/2+2.5,d/2-3.1;gm=(gy0+gy1)/2;fb=1.2;zt=zw+3.6;rt=1.6;k=0
 for s in (-1,1):
  gx0,gx1=(-(w/2-2.9),-.5) if s<0 else (.5,w/2-2.9);bx=(gx0+gx1)/2
  V=[];F=[]
  _ring(V,F,gx0,gx1,gy0,gy1,fb,zw+.9,zw+2.3)
  _box(V,F,gx0+fb-.15,gx1-fb+.15,gm-.55,gm+.55,zw+.95,zw+2.25)
  for fx in (gx0+.6,gx1-.6):
   for fy in (gy0+.6,gm,gy1-.6):
    _box(V,F,fx-.85,fx+.85,fy-.85,fy+.85,zw-.05,zw+1.1)
  byf,byr=(gy0+gm)/2,(gm+gy1)/2
  # one raised bridge over the centre bar reaches both burners; the other fingers root in the frame
  _box(V,F,bx-.45,bx+.45,byf+rt,byr-rt,zw+2.1,zt)
  for by,ye,uy in ((byf,gy0+fb/2,1),(byr,gy1-fb/2,-1)):
   _finger(V,F,(bx,ye),(0,uy),abs(by-ye)-rt,.9,zw+1.3,zw+2.3,zt)
   _finger(V,F,(gx0+fb/2,by),(1,0),bx-gx0-fb/2-rt,.9,zw+1.3,zw+2.3,zt)
   _finger(V,F,(gx1-fb/2,by),(-1,0),gx1-fb/2-bx-rt,.9,zw+1.3,zw+2.3,zt)
  _setmat(mesh_object(o,"burner_grate_%d"%(0 if s<0 else 1),V,F,["rubber_black"],smooth=False,bevel_mm=1.2),iron)
  for front in (True,False):
   by=byf if front else byr;R=5.0 if front else 4.2
   bowl=lathe(o,"burner_spill_ring_%d"%k,[(0,zw-.1),(R+2.2,zw-.1),(R+2.2,zw+.12),(R+1.8,zw+.26),(0,zw+.26)],trim,56)
   bowl.location=(bx/100,by/100,0)
   head=lathe(o,"burner_head_%d"%k,[(0,zw+.2),(R,zw+.2),(R,zw+.95),(R-.4,zw+1.2),(0,zw+1.2)],"brass",56)
   head.location=(bx/100,by/100,0)
   npt=20
   boxes(o,"burner_flame_ports_%d"%k,[((.5,.5,.42),(bx+(R-.08)*math.cos(2*math.pi*j/npt),by+(R-.08)*math.sin(2*math.pi*j/npt),zw+.62)) for j in range(npt)],"metal_dark",.6,2)
   cap=lathe(o,"burner_cap_%d"%k,[(0,zw+1.15),(R-.9,zw+1.15),(R-.8,zw+1.5),(R-1.5,zw+1.75),(0,zw+1.8)],"metal_dark",56)
   cap.location=(bx/100,by/100,0)
   rod(o,"burner_igniter_%d"%k,(bx+(R+.9)*.7071,by-(R+.9)*.7071,zw+.1),(bx+(R+.9)*.7071,by-(R+.9)*.7071,zw+1.25),.24,.2,"lacquer_cream",12,.08)
   k+=1
 set_dynamic(o,component_rules={"fixed_parts":["range_carcase","top_hob_surface","oven_door_frame","oven_glass_window"],"repeat_modules":["burner_head_%d"%j for j in range(4)],"material_slots":{"body":"metal","hob":"ceramic","window":"glass"},"anchor_rules":{"gas_and_electrical_certification":False,"heat_clearance_unverified":True}})
 return o
def install(register):
 p={"width":number("width",60,54,90,"Freestanding oven range width"),"depth":number("depth",60,55,73,"Freestanding cooker depth"),"height":number("height",86,80,92,"Cooktop above floor"),"body":choice("lacquer_cream",("lacquer_cream","stainless","metal_dark"),"Oven exterior"),"cooktop":choice("ceramic_charcoal",("ceramic_charcoal","stainless"),"Range top approximation"),"glass":choice("glass",("glass","ceramic_charcoal"),"Oven door heat-resistant proxy")}
 md={"bbox_cm":{"min":[-30.2,-34.5,0],"max":[30.2,30,88.6],"size":[60.4,64.5,88.6]},"mount":"floor","role":"appliances","clearance_cm":{"front":90,"side":45,"behind":20},"support_surfaces":[],"description":"Free-standing cooker with real four raised burner disks, knob row and windowed oven door; not a functioning or certified heat device."}
 register("oven","freestanding",freestanding,p,md,[{"relation":"floor","description":"Maintain cooker-specific heat and electrical clearance; installation requires a professional."}],catalog_label_params=["width","height","body"])
