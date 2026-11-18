"""ChatGPT Windows night batch6: ten semantically distinct parametric interior Forms."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
import bpy,math
from interior_engine.catalog.modeling import attach
from interior_engine.materials.pbr import create

def towel_rail(p):
 w=p["width"];o=root("towel_rail_bar")
 for x in (-w/2+3,w/2-3):
  cylinder(o,"wall_rosette_%s"%x,4,1.5,(x,0,7),"stainless",32,.4)
  line(o,"wall_standoff_%s"%x,[(x,0,7),(x,-7,7)],1.4,"stainless")
 line(o,"towel_bar",[(-w/2+3,-7,7),(w/2-3,-7,7)],1.5,p["finish"])
 for x in (-w/2+3,w/2-3):cylinder(o,"bar_end_%s"%x,2,2,(x,-7,7),p["finish"],24,.2)
 return o

def vanity(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("vanity_single")
 for x in (-w/2+2,w/2-2):cube(o,"side_%s"%x,(4,d,h-10),(x,0,(h-10)/2+10),p["body"],.5)
 for z in (10,h-3):cube(o,"deck_%s"%z,(w-4,d-2,3),(0,0,z),p["body"],.5)
 cube(o,"rear",(w-4,2,h-12),(0,d/2-1,(h-12)/2+10),p["body"],.3)
 cube(o,"sink_counter",(w+2,d+2,4),(0,0,h-2),p["top"],1)
 cylinder(o,"recessed_basin",min(w,d)*.28,2,(0,-d*.08,h+.5),"ceramic_white",48,1)
 cylinder(o,"drain",2.2,.4,(0,-d*.08,h+1.8),"stainless",24,.1)
 for x in (-w*.23,w*.23):
  cube(o,"door_%s"%x,(w*.46,2,h-19),(x,-d/2-1,(h-19)/2+10),p["body"],.6)
  cube(o,"handle_%s"%x,(12,2,1.5),(x,-d/2-3,h*.55),"stainless",.4)
 return o

def washbasin(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("washbasin_pedestal")
 cylinder(o,"pedestal_base",w*.18,6,(0,0,3),"ceramic_white",40,1)
 cylinder(o,"tapered_pedestal",w*.12,h-15,(0,0,(h-15)/2+6),"ceramic_white",40,2)
 cylinder(o,"bowl_body",w*.47,11,(0,0,h-8),"ceramic_white",64,2)
 cylinder(o,"bowl_recess",w*.34,.8,(0,-d*.06,h-2.1),"glass_opal",64,.1)
 cylinder(o,"waste",2.5,.6,(0,-d*.06,h-1.4),"stainless",24,.2)
 cylinder(o,"mixer_base",3,3,(0,d*.3,h),"stainless",32,.2)
 line(o,"mixer_spout",[(0,d*.3,h+1),(0,d*.3,h+10),(0,d*.1,h+10)],1.7,"stainless")
 return o

def radiator(p):
 w,h,d=p["width"],p["height"],p["depth"];o=root("radiator_panel")
 cube(o,"rear_heat_panel",(w,d*.6,h),(0,0,h/2),p["finish"],1)
 for i in range(12):
  x=(i-5.5)*(w-10)/12
  cube(o,"vertical_convector_%02d"%i,(2,d*.85,h-10),(x,-d*.12,h/2),p["finish"],.7)
 for z in (5,h-5):cube(o,"manifold_%s"%z,(w-5,d*.9,2),(0,0,z),"stainless",.5)
 for x in (-w*.36,w*.36):cube(o,"wall_bracket_%s"%x,(5,6,7),(x,d*.45,h*.55),"metal_dark",.5)
 cylinder(o,"thermostatic_valve",3,9,(w/2+4,0,12),"stainless",24,.3)
 return o

def acoustic_panel(p):
 w,h=p["width"],p["height"];o=root("acoustic_panel_felt")
 cube(o,"recycled_felt_back",(w,3,h),(0,0,h/2),p["felt"],.4)
 for i in range(9):
  x=(i-4)*w/10
  cube(o,"vertical_acoustic_fin_%02d"%i,(w/20,5,h-8),(x,-2,h/2),p["felt"],.4)
 for x in (-w*.35,w*.35):
  for z in (12,h-12):cube(o,"concealed_mount_%s_%s"%(x,z),(5,2,6),(x,2,z),"metal_dark",.2)
 return o

def _r6_tilt(ob,axis,deg):
 # round-6 private helper: object-level tilt (used only by the repaired Forms below)
 ob.rotation_euler[axis]=math.radians(deg);return ob

def _r6_disc_grid(parent,part,centers,radius,z_low,z_high,material,seg=12):
 """One welded-per-disc mesh of short closed prisms (cm) -> dark perforation marks."""
 verts=[];faces=[]
 for cx,cy in centers:
  k=len(verts)
  for z in (z_low,z_high):
   for i in range(seg):
    a=2*math.pi*i/seg
    verts.append(((cx+radius*math.cos(a))/100,(cy+radius*math.sin(a))/100,z/100))
  for i in range(seg):
   j=(i+1)%seg
   faces.append((k+i,k+j,k+seg+j,k+seg+i))
  faces.append(tuple(k+i for i in reversed(range(seg))))
  faces.append(tuple(k+seg+i for i in range(seg)))
 me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.update()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
 attach(ob,parent,part);me.materials.append(create(material))
 return ob

def built_in_niche(p):
 # Round-8 repair: built like a real recessed niche insert. A wall-coloured plaster flange is the
 # only part that sits in the wall face; behind it a smaller galvanised back-box carries the
 # timber lining, two shelves, aluminium LED channels and two puck downlights in the head.
 w,d,h=p["width"],p["depth"],p["height"];o=root("built_in_niche_rect");f=p["finish"]
 ow,oh=w-10,h-10
 for s in (-1,1):cube(o,"plaster_jamb_%s"%s,(5,2,h),(s*(w/2-2.5),-d/2+1,h/2),"wall_paint",.8)
 cube(o,"plaster_sill",(ow+.4,1.9,5),(0,-d/2+1,2.55),"wall_paint",.8)
 cube(o,"plaster_head",(ow+.4,1.9,5),(0,-d/2+1,h-2.55),"wall_paint",.8)
 # Round-10: the back-box is the plastered wall build-out the niche is set into (wall-paint
 # finish, same as the flange), not a bare steel cabinet; the stray driver box is gone.
 for s in (-1,1):cube(o,"backbox_side_%s"%s,(1.5,d-1.8,oh+3.2),(s*(ow/2+.75),.9,h/2),"wall_paint",.5)
 cube(o,"backbox_bottom",(ow+2.8,d-2.35,1.5),(0,.675,4.25),"wall_paint",.5)
 cube(o,"backbox_top",(ow+2.8,d-2.35,1.5),(0,.675,h-4.25),"wall_paint",.5)
 cube(o,"backbox_rear",(ow+2.8,1.9,oh+2.9),(0,d/2-1,h/2),"wall_paint",.5)
 for s in (-1,1):cube(o,"liner_side_%s"%s,(1.2,d-2.6,oh),(s*(ow/2-.55),-.7,h/2),f,.6)
 cube(o,"liner_floor",(ow-2,d-2.65,1.2),(0,-.675,5.62),f,.6)
 cube(o,"liner_ceiling",(ow-2,d-2.65,1.2),(0,-.675,h-5.62),f,.6)
 cube(o,"liner_back",(ow-2,1.2,oh-2),(0,d/2-2.5,h/2),f,.3)
 # LED channels: aluminium extrusion fixed under the shelf / head near the front edge, with a
 # warm opal diffuser standing 2 mm proud of it.
 ledy=-d/2+4.8
 def led(tag,zu):
  cube(o,tag,(ow-6,1.6,.7),(0,ledy,zu-.3),"metal_light",.6)
  cube(o,tag+"_diffuser",(ow-7,1.0,.3),(0,ledy,zu-.7),"bulb_opal",.6)
 for i,zs in enumerate((h*.36,h*.66)):
  cube(o,"display_shelf_%d"%i,(ow-2,d-5.5,2.4),(0,-.25,zs),f,.8)
  led("shelf_led_bar_%d"%i,zs-1.15)
  # Round-10: visible solid-timber support cleats screwed to both liner sides under each shelf.
  for s in (-1,1):cube(o,"shelf_cleat_%d_%s"%(i,s),(1.6,d-8,1.8),(s*(ow/2-1.15-.75),.5,zs-2.05),f,.4)
 # Round-10: warm vertical LED strips in aluminium channels down both inner front jambs.
 for s in (-1,1):
  xs=s*(ow/2-1.15-.25)
  cube(o,"jamb_led_channel_%s"%s,(.6,1.4,oh-14),(xs,-d/2+1.6,h/2),"metal_light",.2)
  cube(o,"jamb_led_diffuser_%s"%s,(.3,.9,oh-15),(xs-s*.35,-d/2+1.6,h/2),"bulb_opal",.1)
 zh=h-6.17
 led("head_led_bar",zh)
 for s in (-1,1):
  x=s*ow*.27
  cylinder(o,"downlight_trim_%s"%s,3.2,2.0,(x,d*.05,zh-1.0),"stainless",48,1.5)
  cylinder(o,"downlight_%s"%s,2.5,.5,(x,d*.05,zh-1.9),"bulb_opal",48,.8)
 return o

def ceiling_panel(p):
 # Round-6 repair: hangs below the ceiling plane (z=0). Room-facing underside is a
 # framed fabric field with a dense visible perforation grid; four wire hangers run from
 # ceiling anchors to grippers on two carrier rails fixed to the panel back.
 w,d=p["width"],p["depth"];o=root("ceiling_panel_acoustic")
 cube(o,"perforated_panel",(w-1.6,d-1.6,4),(0,0,-13.9),p["finish"],.6)
 for s in (-1,1):
  cube(o,"edge_trim_x_%s"%s,(1,d,4.4),(s*(w/2-.5),0,-13.8),"metal_light",.5)
  cube(o,"edge_trim_y_%s"%s,(w-1.6,1,4.3),(0,s*(d/2-.55),-13.8),"metal_light",.5)
 nx=int((w-12)/3.5)+1;ny=int((d-12)/3.5)+1
 pts=[(-(w/2-6)+i*(w-12)/(nx-1),-(d/2-6)+j*(d-12)/(ny-1)) for i in range(nx) for j in range(ny)]
 _r6_disc_grid(o,"perforation_field",pts,.7,-15.96,-15.6,"rubber_black")
 for sy in (-1,1):
  y=sy*d*.34
  cube(o,"carrier_rail_%s"%sy,(w*.86,2.4,1.4),(0,y,-11.3),"metal_light",.4)
  for sx in (-1,1):
   x=sx*w*.36
   cylinder(o,"wire_gripper_%s_%s"%(sx,sy),.6,2.4,(x,y,-9.5),"stainless",20,.3)
   line(o,"hanger_wire_%s_%s"%(sx,sy),[(x,y,-8.6),(x,y,-.6)],.9,"stainless")
   cylinder(o,"ceiling_anchor_%s_%s"%(sx,sy),1.6,1,(x,y,-.5),"stainless",24,.3)
 return o

_R10_CARPET={"linen":("wool_rug","wool_rug_clay"),"metal_dark":("wool_rug_charcoal","wool_rug")}

def _r10_rrect_loop(hx,hy,r,z,steps=4):
 # round-10 private helper (floor_finish only): closed rounded-rectangle path at height z
 pts=[]
 for sx,sy,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
  for k in range(steps+1):
   a=math.radians(a0+90*k/steps)
   pts.append((sx*(hx-r)+r*math.cos(a),sy*(hy-r)+r*math.sin(a),z))
 return pts+[pts[0]]

def floor_finish(p):
 # Round-10 repair: a 1.45 cm bordered wool carpet. Tufted wool pile (procedural heathered tufts),
 # a contrasting carved border band raised 1 mm above the field, a rolled whipped binding cord all
 # round the edge, and a thin rubber-felt underlay held 2 cm inside the edge (no dark plate line).
 w,d=p["width"],p["depth"];o=root("floor_finish_carpet")
 field,accent=_R10_CARPET.get(p["finish"],_R10_CARPET["linen"])
 cube(o,"carpet_underlay",(w-4,d-4,.4),(0,0,.2),"rubber_black",.1)
 cube(o,"pile_field",(w-2.2,d-2.2,1.0),(0,0,.85),field,1.5)
 bw=min(6.0,w*.03);ins=min(10.0,w*.05)+bw/2
 yb=d/2-ins;xb=w/2-ins
 for s in (-1,1):
  cube(o,"border_band_x_%s"%s,(2*xb+bw,bw,.45),(0,s*yb,1.225),accent,.5)
  cube(o,"border_band_y_%s"%s,(bw,2*yb-bw,.45),(s*xb,0,1.225),accent,.5)
 line(o,"edge_binding",_r10_rrect_loop(w/2-.65,d/2-.65,2.0,.8),6.5,accent)
 return o

def air_conditioner(p):
 # Round-6 repair: hangs below the ceiling plane (z=0): galvanised casing on four threaded
 # hanger rods, service connections on the sides, and a decorative fascia whose underside
 # carries four tilted discharge louvres around a framed slatted return grille.
 w,d,h=p["width"],p["depth"],p["height"];o=root("air_conditioner_ceiling_cassette");f=p["finish"]
 zf=-h+1.6;H=h-3.9
 cube(o,"recessed_unit",(w,d,H),(0,0,-H/2),"metal_light",1)
 cube(o,"casing_flange",(w+.6,d+.6,.8),(0,0,-H+3),"stainless",.3)
 cube(o,"faceplate",(w+6,d+6,3),(0,0,zf+1.5),f,6)
 for s in (-1,1):
  cube(o,"outlet_throat_x_%s"%s,(6,d*.62,.5),(s*(w/2-2),0,zf-.05),"metal_dark",.3)
  _r6_tilt(cube(o,"louver_x_%s"%s,(3.6,d*.6,.5),(s*(w/2-2),0,zf-.6),f,.8),1,s*25)
  cube(o,"outlet_throat_y_%s"%s,(w*.62,6,.5),(0,s*(d/2-2),zf-.05),"metal_dark",.3)
  _r6_tilt(cube(o,"louver_y_%s"%s,(w*.6,3.6,.5),(0,s*(d/2-2),zf-.6),f,.8),0,-s*25)
 gw,gd=w*.56,d*.56
 cube(o,"return_grille_void",(gw,gd,.5),(0,0,zf-.05),"metal_dark",.3)
 for s in (-1,1):
  cube(o,"return_frame_x_%s"%s,(1.6,gd+3.2,.9),(s*(gw/2+.6),0,zf-.25),f,.8)
  cube(o,"return_frame_y_%s"%s,(gw,1.6,.9),(0,s*(gd/2+.6),zf-.2),f,.8)
 k=max(3,round((gd/2-1.6)/3));pitch=(gd/2-1.6)/k
 for i in range(-k,k+1):
  cube(o,"central_return_slit_%s"%(i+k),(gw,1.5,.45),(0,i*pitch,zf-.375),f,.6)
 cube(o,"ir_receiver_window",(4,1.6,.5),(w*.42,-d*.42,zf-.1),"display_gloss_black",.4)
 for sx in (-1,1):
  for sy in (-1,1):
   x=sx*(w/2+1.6);y=sy*d*.3
   cube(o,"ceiling_bracket_%s_%s"%(sx,sy),(3,5,.6),(sx*(w/2+1.3),y,-6),"stainless",.3)
   cylinder(o,"hanger_rod_%s_%s"%(sx,sy),.4,7.5,(x,y,-3.75),"stainless",16,0)
   cylinder(o,"hanger_nut_top_%s_%s"%(sx,sy),.85,.6,(x,y,-5.4),"stainless",6,.2)
   cylinder(o,"hanger_nut_low_%s_%s"%(sx,sy),.85,.6,(x,y,-6.6),"stainless",6,.2)
 line(o,"refrigerant_gas_pipe",[(-w*.25,d/2-1,-5),(-w*.25,d/2+2.6,-5)],9,"brass")
 line(o,"refrigerant_liquid_pipe",[(-w*.25+4,d/2-1,-5),(-w*.25+4,d/2+2.6,-5)],6,"brass")
 line(o,"condensate_drain_stub",[(w*.28,d/2-1,-4.5),(w*.28,d/2+2.6,-4.5)],12,"metal_dark")
 cube(o,"electrical_box",(12,2,7),(w*.2,-d/2-.8,-6.5),"metal_dark",.5)
 return o

def thermostat(p):
 w,h=p["width"],p["height"];o=root("thermostat_surface")
 cube(o,"wall_mount_back",(w,2,h),(0,0,h/2),"metal_dark",1)
 cube(o,"rounded_front",(w-1.5,2.2,h-1.5),(0,-1.4,h/2),p["finish"],1.5)
 cube(o,"display",(w*.68,.5,h*.35),(0,-2.8,h*.61),"glass_opal",.4)
 for i in range(3):cube(o,"lcd_segment_%s"%i,(w*.12,.3,h*.09),((i-1)*w*.16,-3.15,h*.62),"metal_dark",.1)
 for x in (-w*.27,w*.27):cylinder(o,"control_button_%s"%x,1.5,.6,(x,-3,h*.25),"stainless",20,.2)
 for i in range(5):cube(o,"sensor_vent_%s"%i,(w*.05,.4,.5),((i-2)*w*.11,-2.8,h*.13),"metal_dark",.1)
 return o

def install(register):
 specs=[
 ("towel_rail","bar",towel_rail,{"width":(60,30,110)},{"finish":("stainless","metal_dark")},"wall","Wall towel bar with standoffs and endcaps"),
 ("vanity","single",vanity,{"width":(80,55,140),"depth":(50,40,65),"height":(85,70,105)},{"body":("oak","walnut","lacquer_cream"),"top":("ceramic_white","oak")},"floor","Bathroom vanity with two doors and integrated washbasin"),
 ("washbasin","pedestal",washbasin,{"width":(58,42,85),"depth":(48,35,70),"height":(84,70,100)},{},"floor","Pedestal basin with bowl, waste and tap"),
 ("radiator","panel",radiator,{"width":(100,55,180),"height":(60,35,110),"depth":(10,7,20)},{"finish":("stainless","metal_dark")},"wall","Panel radiator with convector fins and thermostatic valve"),
 ("acoustic_panel","felt",acoustic_panel,{"width":(60,30,120),"height":(120,60,240)},{"felt":("linen","metal_dark")},"wall","Wall acoustic felt with vertical fins"),
 ("built_in_niche","rect",built_in_niche,{"width":(80,40,180),"depth":(30,15,65),"height":(120,60,240)},{"finish":("oak","walnut","lacquer_cream")},"wall","Recessed rectangular display niche with shelf and lighting"),
 ("ceiling_panel","acoustic",ceiling_panel,{"width":(60,40,140),"depth":(60,40,140)},{"finish":("linen","lacquer_cream")},"ceiling","Perforated suspended acoustic ceiling panel"),
 ("floor_finish","carpet",floor_finish,{"width":(200,100,500),"depth":(160,100,500)},{"finish":("linen","metal_dark")},"floor","Carpet floor covering with underlay and edge binding"),
 ("air_conditioner","ceiling_cassette",air_conditioner,{"width":(60,45,100),"depth":(60,45,100),"height":(25,15,40)},{"finish":("lacquer_cream","stainless")},"ceiling","Four-way ceiling cassette with return vents and faceplate"),
 ("thermostat","surface",thermostat,{"width":(12,8,20),"height":(12,8,20)},{"finish":("lacquer_cream","metal_dark")},"wall","Wall thermostat with display, controls and ventilation"),
 ]
 for family,form,fn,nums,choices,mount,desc in specs:
  params={k:number(k,*v,k.replace("_"," ").title()) for k,v in nums.items()}
  params.update({k:choice(v[0],v,k.replace("_"," ").title()) for k,v in choices.items()})
  defaults={k:v["default"] for k,v in params.items()}
  w=defaults.get("width",30);d=defaults.get("depth",12);h=defaults.get("height",defaults.get("width",20))
  md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":mount,"role":"interior","description":desc,"clearance_cm":{"front":40,"behind":5},"support_surfaces":[]}
  # Round-6 repair: these two Forms now hang below the ceiling plane (default-parameter bbox).
  if (family,form)==("ceiling_panel","acoustic"):md["bbox_cm"]={"min":[-30,-30,-16],"max":[30,30,0],"size":[60,60,16]}
  if (family,form)==("air_conditioner","ceiling_cassette"):md["bbox_cm"]={"min":[-33,-33,-24.99],"max":[33,33,0],"size":[66,66,24.99]}
  # Round-10 repair: the carpet is 1.45 cm thick (border band / binding top), not width-tall.
  if (family,form)==("floor_finish","carpet"):md["bbox_cm"]={"min":[-100,-80,0],"max":[100,80,1.45],"size":[200,160,1.45]}
  register(family,form,fn,params,md,[{"relation":mount,"description":"Illustrative parametric model; installation requires site-specific engineering verification."}],catalog_label_params=[k for k in ("width","height","finish") if k in params])

