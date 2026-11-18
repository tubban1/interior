"""Desktop multi-device charging dock: three tapered phone back rests with metal cradles (each
holding a docked smartphone) and an angled watch puck on one weighted base, powered through a
recessed USB-C inlet in the back of the base (round-12 repair; see desk())."""
import math
import bpy,bmesh
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items.tableware import material_variant,use_material
from interior_engine.catalog.items._night14_contract import install_form

def _profile_block(parent,part,prof,x0,x1,material,bevel_mm=1.5):
 """Closed solid: a (y,z) side profile (cm, simple polygon) extruded across x0..x1."""
 n=len(prof)
 verts=[(x0/100,y/100,z/100) for y,z in prof]+[(x1/100,y/100,z/100) for y,z in prof]
 faces=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))]
 me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces)
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free();me.update()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,parent,part)
 bv=ob.modifiers.new("real_edge_radius","BEVEL");bv.width=bevel_mm/1000;bv.segments=2
 me.materials.append(create(material))
 return ob

def desk(p):
 """Round-12 repair (review: the three sage slabs read as featureless placeholder phones, the
 grey charging discs had a fabric-like noise, the loose adapter / cable looked dropped beside the
 base and the rear kick struts were crude black wedges). Now a conventional three-phone dock:
 - each stand is one solid tapered back rest (2.4 cm at the foot, 1.0 cm at the top, leaning 17
   deg) rising from the weighted base, narrower and shorter than the phone, with a slim metal
   cradle and lip in front: no separate struts;
 - three docked smartphones (graphite, silver, graphite): metal frame with rounded edges, a black
   glass screen with a thin bezel and a front camera dot, and on the back a camera island with two
   lenses that shows above the back rest;
 - the watch charger is a glossy black puck in a stainless ring on a small wedge;
 - power enters through a recessed USB-C inlet in the back of the base (no loose adapter)."""
 o=root("charging_station_desk");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 bt=2.4;zs=bt-.4
 led=material_variant("glass_opal","charging_status_led_r10",color="#7ED79A",rough=.2)
 glass=material_variant("display_gloss_black","charging_phone_screen_r12",rough=.08)
 pad=material_variant("glass_ceramic_black","charging_puck_glass_r12",rough=.12)
 cube(o,"weighted_desk_base",(w,d,bt),(0,0,bt/2),b,5)
 # P(a,c): a = along the leaning back rest from its foot, c = forward of its face (cm) -> (y,z).
 al=.30;ca,sa=math.cos(al),math.sin(al);yb=-d*.05
 def P(a,c):return (yb+a*sa-c*ca,bt+a*ca+c*sa)
 def a_at(c,z):return (z-bt-c*sa)/ca      # a on line c at height z
 rw=5.6;Lr=(h-bt)/ca*.62                   # back-rest width and length (shorter than the phone)
 rest=[P(a_at(0,bt-.3),0),P(Lr,0),P(Lr,-1.0),P(a_at(-2.4,bt-.3),-2.4)]
 # cradle (L-section in a,c): seat at a=1.0, lip up to a=2.2, bottom 0.2 cm into the base,
 # back face 0.3 cm into the back rest
 cradle=[P(1.0,-.3),P(1.0,1.1),P(2.2,1.1),P(2.2,1.6),P(a_at(1.6,bt-.2),1.6),P(a_at(-.3,bt-.2),-.3)]
 a0=1.02;a1=a_at(.85,h)-.02               # phone foot / top (top corner just below h)
 pw,pt=7.0,.8;cz=.05                       # phone width, thickness, gap to the back rest
 phone=[P(a0,cz),P(a1,cz),P(a1,cz+pt),P(a0,cz+pt)]
 screen=[P(a0+.1,cz+pt-.05),P(a1-.1,cz+pt-.05),P(a1-.1,cz+pt+.05),P(a0+.1,cz+pt+.05)]
 cam=[P(a1-2.6,cz-.22),P(a1-.5,cz-.22),P(a1-.5,cz+.1),P(a1-2.6,cz+.1)]
 frames=("metal_dark","metal_light","metal_dark")
 for i,x in enumerate(w*f for f in (-.337,-.105,.128)):
  _profile_block(o,"phone_back_rest_%d"%i,rest,x-rw/2,x+rw/2,b,2.5)
  _profile_block(o,"phone_cradle_%d"%i,cradle,x-pw/2-.2,x+pw/2+.2,t,1.2)
  _profile_block(o,"phone_body_%d"%i,phone,x-pw/2,x+pw/2,frames[i],3)
  use_material(_profile_block(o,"phone_screen_%d"%i,screen,x-pw/2+.15,x+pw/2-.15,"display_gloss_black",.4),glass)
  # front camera dot just below the top bezel
  fy,fz=P(a1-.45,cz+pt+.06)
  use_material(cylinder(o,"phone_front_camera_%d"%i,.12,.06,(x,fy,fz),"glass_ceramic_black",16,0),pad).rotation_euler[0]=math.pi/2-al
  # rear camera island with two lenses (upper left seen from behind = +x side)
  xc=x+pw/2-1.6
  _profile_block(o,"phone_camera_island_%d"%i,cam,xc-1.1,xc+1.1,frames[i],1.0)
  for k,aa in enumerate((a1-1.15,a1-2.0)):
   ly,lz=P(aa,cz-.29)
   use_material(cylinder(o,"phone_lens_%d_%d"%(i,k),.36,.2,(xc,ly,lz),"glass_ceramic_black",24,.4),pad).rotation_euler[0]=math.pi/2-al
  ly,lz=P(1.6,1.62)
  bar=cube(o,"status_led_%d"%i,(1.4,.25,.4),(x,ly,lz),"glass_opal",.4);bar.rotation_euler[0]=-al
  use_material(bar,led)
 # Watch stand: a small wedge with a glossy black charging puck in a stainless ring.
 xw,yw=w*.372,-d*.05;be=math.radians(28);zt=bt+4.8;fy=yw+.6
 _profile_block(o,"watch_stand",[(fy,zt),(yw+2.2,zt),(yw+2.2,zs),(fy-math.tan(be)*(zt-zs),zs)],xw-2.7,xw+2.7,t,2)
 zm=bt+2.5;ym=fy-math.tan(be)*(zt-zm);ny,nz=-math.cos(be),math.sin(be)
 cylinder(o,"watch_charger_ring",2.3,.4,(xw,ym,zm),"stainless",48,1).rotation_euler[0]=math.pi/2-be
 use_material(cylinder(o,"watch_charger",2.0,.5,(xw,ym+ny*.15,zm+nz*.15),"glass_ceramic_black",48,1.5),pad).rotation_euler[0]=math.pi/2-be
 use_material(cube(o,"status_led_3",(1.4,.3,.35),(xw,-d/2,bt*.6),"glass_opal",.4),led)
 # Rear power inlet: a dark USB-C socket set into the back face of the base.
 cube(o,"rear_usb_c_inlet",(1.1,.3,.45),(0,d/2-.1,bt*.5),"rubber_black",.6)
 return o

def _measured(register):
 """install_form reports the nominal 43x20x17 box; the r12 rear USB-C inlet (0.05 cm proud) and
 the docked phone tops give this default-parameter bbox instead."""
 def reg(family,form,fn,params,md,*a,**k):
  md=dict(md,bbox_cm={"min":[-21.5,-10,0],"max":[21.5,10.05,16.98],"size":[43,20.05,16.98]})
  return register(family,form,fn,params,md,*a,**k)
 return reg

def install(register):install_form(_measured(register),"charging_station","desk",desk,(43,20,17),"Desktop three-phone wireless charging dock with watch puck, raised phone supports and rear cable",role="equipment")
