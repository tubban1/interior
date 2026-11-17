"""ChatGPT Windows night batch6: ten semantically distinct parametric interior Forms."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice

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

def built_in_niche(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("built_in_niche_rect")
 for x in (-w/2+2,w/2-2):cube(o,"reveal_jamb_%s"%x,(4,d,h),(x,0,h/2),p["finish"],.4)
 for z in (2,h-2):cube(o,"reveal_sill_%s"%z,(w,d,4),(0,0,z),p["finish"],.4)
 cube(o,"recess_back",(w-8,2,h-8),(0,d/2-1,h/2),p["finish"],.4)
 cube(o,"display_shelf",(w-8,d-5,2),(0,0,h*.38),p["finish"],.3)
 for x in (-w*.27,w*.27):cylinder(o,"downlight_%s"%x,2.4,.8,(x,0,h-4.5),"glass_opal",24,.2)
 return o

def ceiling_panel(p):
 w,d=p["width"],p["depth"];o=root("ceiling_panel_acoustic")
 cube(o,"perforated_panel",(w,d,4),(0,0,2),p["finish"],.6)
 for x in range(-4,5):
  for y in range(-3,4):cylinder(o,"perforation_%s_%s"%(x,y),.75,.6,(x*w/11,y*d/9,-.2),"metal_dark",12,.1)
 for x in (-w*.36,w*.36):
  for y in (-d*.34,d*.34):cube(o,"suspension_clip_%s_%s"%(x,y),(5,5,3),(x,y,5),"stainless",.3)
 return o

def floor_finish(p):
 w,d=p["width"],p["depth"];o=root("floor_finish_carpet")
 cube(o,"carpet_underlay",(w,d,1.1),(0,0,.55),"metal_dark",.2)
 cube(o,"pile_field",(w,d,1.2),(0,0,1.7),p["finish"],.2)
 for x in (-w/2+1,w/2-1):cube(o,"edge_binding_x_%s"%x,(2,d,1.4),(x,0,1.8),p["finish"],.2)
 for y in (-d/2+1,d/2-1):cube(o,"edge_binding_y_%s"%y,(w,2,1.4),(0,y,1.8),p["finish"],.2)
 for i in range(9):line(o,"tuft_seam_%s"%i,[(-w*.45,-d*.42+i*d*.105,2.4),(w*.45,-d*.42+i*d*.105,2.4)],.15,p["finish"])
 return o

def air_conditioner(p):
 w,d,h=p["width"],p["depth"],p["height"];o=root("air_conditioner_ceiling_cassette")
 cube(o,"recessed_unit",(w,d,h),(0,0,h/2),p["finish"],1)
 cube(o,"faceplate",(w+6,d+6,3),(0,0,-1),"ceramic_white",1)
 for x in (-w*.36,w*.36):
  cube(o,"louver_x_%s"%x,(8,d*.65,1),(x,0,-3),"metal_dark",.3)
 for y in (-d*.36,d*.36):
  cube(o,"louver_y_%s"%y,(w*.65,8,1),(0,y,-3),"metal_dark",.3)
 for i in range(7):
  x=(i-3)*w*.065
  cube(o,"central_return_slit_%s"%i,(2,d*.38,.8),(x,0,-3),"metal_dark",.2)
 for x in (-w*.35,w*.35):
  for y in (-d*.35,d*.35):cube(o,"ceiling_bracket_%s_%s"%(x,y),(5,5,4),(x,y,h+1),"stainless",.3)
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
  register(family,form,fn,params,md,[{"relation":mount,"description":"Illustrative parametric model; installation requires site-specific engineering verification."}],catalog_label_params=[k for k in ("width","height","finish") if k in params])

