"""Desktop multi-device charging dock: three moulded phone cradles and an angled watch stand
on one weighted base, with a rear power lead."""
import math
import bpy,bmesh
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.materials.pbr import create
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
 cube(o,"weighted_desk_base",(w,d,bt),(0,0,bt/2),b,5)
 # Each cradle is ONE moulded piece (side profile extruded across the phone width): back rest
 # leaning 17 deg, a ledge with an upturned front lip that holds the phone, and a solid rear
 # wedge down to the base. P() maps (along the rest from its foot, forward of its face) to (y,z).
 al=.30;ca,sa=math.cos(al),math.sin(al);yb=-d*.05;pw=w*.19
 L=(h-bt)/ca;tp=1.4;g=1.5;tl=.7;td=1.0;lh=1.2
 def P(a,c):return (yb+a*sa-c*ca,bt+a*ca+c*sa)
 w1=P(.55*L,-tp);ab=(zs-bt-(g+tl)*sa)/ca
 prof=[P(L,0),P(L,-tp),w1,(w1[0]+2.2,zs),P(ab,g+tl),P(td+lh,g+tl),P(td+lh,g),P(td,g),P(td,0)]
 cy,cz=P(.58*L,-.1)
 for i,x in enumerate(w*f for f in (-.337,-.105,.128)):
  _profile_block(o,"phone_cradle_%d"%i,prof,x-pw/2,x+pw/2,b)
  cylinder(o,"wireless_coil_disc_%d"%i,pw*.3,.5,(x,cy,cz),"rubber_black",48,1).rotation_euler[0]=math.pi/2-al
  cylinder(o,"front_status_led_%d"%i,.22,.3,(x,-d*.5+1.3,bt-.1),"glass_opal",16,.3)
 # Watch stand: a wedge block rising from the base with the charging puck set in its sloped face.
 xw,yw=w*.372,-d*.05;be=math.radians(28);zt=bt+4.8;fy=yw+.6
 _profile_block(o,"watch_stand",[(fy,zt),(yw+2.2,zt),(yw+2.2,zs),(fy-math.tan(be)*(zt-zs),zs)],xw-2.7,xw+2.7,b,2)
 zm=bt+2.5;ym=fy-math.tan(be)*(zt-zm);ny,nz=-math.cos(be),math.sin(be)
 cylinder(o,"watch_charger_ring",2.3,.4,(xw,ym,zm),"stainless",48,1).rotation_euler[0]=math.pi/2-be
 cylinder(o,"watch_charger",2.0,.5,(xw,ym+ny*.15,zm+nz*.15),"ceramic_white",48,1.5).rotation_euler[0]=math.pi/2-be
 cylinder(o,"front_status_led_3",.22,.3,(xw,-d*.5+1.3,bt-.1),"glass_opal",16,.3)
 # Rear power: plug seated in the middle of the back face, lead drops to the desk and runs straight back.
 cube(o,"rear_power_plug",(1.6,1.4,.9),(0,d/2+.3,1.2),t,1)
 line(o,"rear_power_cable",[(0,d/2+.8,1.2),(0,d/2+1.5,1.15),(0,d/2+2.1,.85),(0,d/2+2.6,.45),(0,d/2+3.1,.3),(0,d/2+4.2,.3)],3,"cable_dark")
 return o

def _measured(register):
 """install_form reports the nominal 43x20x17 box; the rear lead and the bevelled cradle tops
 give this default-parameter bbox instead."""
 def reg(family,form,fn,params,md,*a,**k):
  md=dict(md,bbox_cm={"min":[-21.5,-10,0],"max":[21.5,14.2,16.956],"size":[43,24.2,16.956]})
  return register(family,form,fn,params,md,*a,**k)
 return reg

def install(register):install_form(_measured(register),"charging_station","desk",desk,(43,20,17),"Desktop three-phone wireless charging dock with watch puck, raised phone supports and rear cable",role="equipment")
