"""Desktop multi-device charging dock: three phone stands and an angled watch stand on one
weighted base, with a rear power lead to its plug-in adapter.

Round-10 repair: each phone stand is a 1.2 cm lacquered back plate leaning 17 deg, carried by a
metal cradle (seat 1.6 cm deep, 1.8 cm upturned lip) in front and a metal kick strut behind; the
charging pads are textured pads in a stainless ring, the status LEDs are lit bars on the lips,
the watch puck is a dark pad in a stainless ring on a metal stand, and the lead runs back to a
compact power adapter on the desk."""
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
 o=root("charging_station_desk");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 bt=2.4;zs=bt-.4
 led=material_variant("glass_opal","charging_status_led_r10",color="#7ED79A",rough=.2)
 cube(o,"weighted_desk_base",(w,d,bt),(0,0,bt/2),b,5)
 # P(a,c): a = along the leaning plate from its foot, c = forward of its face (cm) -> (y,z).
 al=.30;ca,sa=math.cos(al),math.sin(al);yb=-d*.05;pw=w*.19
 L=(h-bt)/ca;tp=1.2;g=1.6;lt=.5;st=.6;lh=2.4
 def P(a,c):return (yb+a*sa-c*ca,bt+a*ca+c*sa)
 plate=[P(0,0),P(L,0),P(L,-tp),P(0,-tp)]
 B=P(0,g+lt);G=P(st,-tp)
 cradle=[(G[0],zs),(B[0],zs),B,P(lh,g+lt),P(lh,g),P(st,g),P(st,0),G]
 strut=[P(.55*L,-tp+.2),P(.70*L,-tp+.2),(yb+8.0,zs),(yb+6.4,zs)]
 cy,cz=P(.58*L,.1);ry,rz=P(.58*L,0);ly,lz=P(1.5,g+lt+.05)
 for i,x in enumerate(w*f for f in (-.337,-.105,.128)):
  _profile_block(o,"phone_back_plate_%d"%i,plate,x-pw/2,x+pw/2,b,2)
  _profile_block(o,"phone_cradle_%d"%i,cradle,x-pw/2-.1,x+pw/2+.1,t,1.2)
  _profile_block(o,"phone_kick_strut_%d"%i,strut,x-1.2,x+1.2,t,1.2)
  cylinder(o,"charging_pad_ring_%d"%i,pw*.3+.3,.25,(x,ry,rz),"stainless",48,.6).rotation_euler[0]=math.pi/2-al
  cylinder(o,"charging_pad_%d"%i,pw*.3,.4,(x,cy,cz),"vinyl_charcoal",48,1).rotation_euler[0]=math.pi/2-al
  bar=cube(o,"status_led_%d"%i,(1.4,.25,.4),(x,ly,lz),"glass_opal",.4);bar.rotation_euler[0]=-al
  use_material(bar,led)
 # Watch stand: a metal wedge rising from the base with the charging puck set in its sloped face.
 xw,yw=w*.372,-d*.05;be=math.radians(28);zt=bt+4.8;fy=yw+.6
 _profile_block(o,"watch_stand",[(fy,zt),(yw+2.2,zt),(yw+2.2,zs),(fy-math.tan(be)*(zt-zs),zs)],xw-2.7,xw+2.7,t,2)
 zm=bt+2.5;ym=fy-math.tan(be)*(zt-zm);ny,nz=-math.cos(be),math.sin(be)
 cylinder(o,"watch_charger_ring",2.3,.4,(xw,ym,zm),"stainless",48,1).rotation_euler[0]=math.pi/2-be
 cylinder(o,"watch_charger",2.0,.5,(xw,ym+ny*.15,zm+nz*.15),"vinyl_charcoal",48,1.5).rotation_euler[0]=math.pi/2-be
 use_material(cube(o,"status_led_3",(1.4,.3,.35),(xw,-d/2,bt*.6),"glass_opal",.4),led)
 # Rear power: plug in the back face, lead drops to the desk and runs back into the adapter.
 cube(o,"rear_power_plug",(1.6,1.4,.9),(0,d/2+.3,1.2),t,1)
 line(o,"rear_power_cable",[(0,d/2+.8,1.2),(0,d/2+1.5,1.15),(0,d/2+2.1,.85),(0,d/2+2.6,.45),(0,d/2+3.1,.3),
      (0,d/2+4.0,.3),(0,d/2+4.5,.55),(0,d/2+4.9,1.1),(0,d/2+5.6,1.4)],3,"cable_dark")
 cube(o,"adapter_cable_boot",(1.2,1.0,.9),(0,d/2+4.9,1.3),t,.8)
 cube(o,"power_adapter",(3.4,3.2,2.8),(0,d/2+6.6,1.4),"vinyl_charcoal",4)
 for s in (-1,1):cube(o,"adapter_prong_%s"%s,(.25,.9,1.6),(s*.65,d/2+8.6,1.4),"stainless",.3)
 return o

def _measured(register):
 """install_form reports the nominal 43x20x17 box; the rear lead, adapter and the bevelled
 plate tops give this default-parameter bbox instead."""
 def reg(family,form,fn,params,md,*a,**k):
  md=dict(md,bbox_cm={"min":[-21.5,-10,0],"max":[21.5,19.05,16.96],"size":[43,29.05,16.96]})
  return register(family,form,fn,params,md,*a,**k)
 return reg

def install(register):install_form(_measured(register),"charging_station","desk",desk,(43,20,17),"Desktop three-phone wireless charging dock with watch puck, raised phone supports and rear cable",role="equipment")
