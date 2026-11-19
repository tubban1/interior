"""Full-height single locker: hollow metal carcass, hinged door, ventilation and upper/lower compartments."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items.tableware import material_variant,use_material
def _painted(o,base,key):
 """Form-local satin powder-coat variant for the lacquer colours (readable sheen, fine orange peel)."""
 if not base.startswith("lacquer"):return
 mat=material_variant(base,key+"_"+base,rough=.44,bump_strength=.5)
 for ob in o.children:
  if ob.type=="MESH" and any(m and m.name=="Interior/"+base for m in ob.data.materials):use_material(ob,mat)
def _louvres(o,tag,n,x,y_face,z_top,length,axis,mat,body):
 # pressed louvre: dark slot plus a body-coloured hood just above it, both proud of the face
 for i in range(n):
  z=z_top-i*2.2
  if axis=="x":
   cube(o,"vent_slot_%s_%02d"%(tag,i),(length,.3,.7),(x,y_face-.05,z),mat,.1)
   cube(o,"vent_hood_%s_%02d"%(tag,i),(length+.4,.6,.45),(x,y_face-.3,z+.55),body,.15)
  else:
   s=1 if y_face>0 else -1
   cube(o,"vent_slot_%s_%02d"%(tag,i),(.3,length,.7),(y_face+s*.05,x,z),mat,.1)
   cube(o,"vent_hood_%s_%02d"%(tag,i),(.5,length+.4,.45),(y_face+s*.25,x,z+.55),body,.15)
def single(p):
 # 2026-11-18 repair r11: a recognisable steel locker. Recessed dark plinth, carcass with a front
 # face frame (the flange that frames the door), inset door with a 3 mm seam, three hinge
 # knuckles, top and bottom pressed louvres, recessed lift-latch with key lock, number plate,
 # side louvres, a flanged back with stiffener channels and an anti-tip wall bracket. Sides sit
 # 5 mm inside the face frame so the louvre hoods stay inside the width. Lacquer colours use a
 # satin powder-coat variant. Old lid lip, off-centre feet and blank faces are gone.
 o=root("locker_single");w=p["width"];d=p["depth"];h=p["height"];m=p["metal"];inner=p["interior"]
 t=1.2;zp=10.0;yf=-d/2+2.0;ff=1.2          # sheet, plinth height, carcass front plane, frame depth
 si=.5                                       # side inset behind the face frame
 # plinth (recessed 5 cm at the front, kick plate)
 cube(o,"plinth",(w-3,d-7,zp),(0,1.5,zp/2),"metal_dark",1)
 # carcass
 for s,n in ((-1,"left"),(1,"right")):
  cube(o,"carcass_side_"+n,(t,d/2-yf-ff,h-zp-t),(s*(w/2-si-t/2),(yf+ff+d/2)/2,(zp+h-t)/2),m,1)
 cube(o,"carcass_top",(w,d/2-yf,t),(0,(yf+d/2)/2,h-t/2),m,1.5)
 cube(o,"carcass_bottom",(w-2*si-2*t,d/2-yf-ff,t),(0,(yf+ff+d/2)/2,zp+t/2),m,.6)
 cube(o,"back_panel",(w-2*si-2*t,.8,h-zp-2*t),(0,d/2-.5-.4,(zp+h)/2),m,.6)
 # face frame: stiles full height, top and bottom rails between them
 fs=3.0;rt,rb=4.0,3.0
 for s,n in ((-1,"left"),(1,"right")):
  cube(o,"face_stile_"+n,(fs,ff,h-zp-t),(s*(w/2-fs/2),yf+ff/2,(zp+h-t)/2),m,.8)
 cube(o,"face_rail_top",(w-2*fs,ff,rt),(0,yf+ff/2,h-t-rt/2),m,.8)
 cube(o,"face_rail_bottom",(w-2*fs,ff,rb),(0,yf+ff/2,zp+rb/2),m,.8)
 # inset door with 3 mm reveal, 4 mm proud of the frame
 g=.3;dx0,dx1=-w/2+fs+g,w/2-fs-g;dz0,dz1=zp+rb+g,h-t-rt-g
 dw,dh=dx1-dx0,dz1-dz0;dyf=yf-.4
 cube(o,"locker_front_door",(dw,1.6,dh),(0,dyf+.8,(dz0+dz1)/2),m,1.5)
 body_l=dw*.62
 _louvres(o,"door_top",6,0,dyf,dz1-6,body_l,"x","rubber_black",m)
 _louvres(o,"door_bottom",6,0,dyf,dz0+15,body_l,"x","rubber_black",m)
 # side louvres near the top of both sides
 for s,n in ((-1,"left"),(1,"right")):
  _louvres(o,"side_"+n,5,1.0,s*(w/2-si),h-12,d*.42,"y","rubber_black",m)
 # recessed lift latch, key lock and number plate
 # 2026-11-19 r13 (door "very plain", only a small plate and thin hinge pins): a dark recessed
 # latch cup with a stainless lift lever, a cylinder key lock above it and a padlock hasp staple
 # below it, a raised pressed stiffening panel between the louvre groups, and three full barrel
 # hinges proud of the seam on the hinge side. Everything stays inside the front bbox plane.
 hx=dx1-5.0;hz=h*.52
 cube(o,"latch_housing",(4.6,.4,15),(hx,dyf-.1,hz),"metal_dark",.8)
 cube(o,"door_pull_plate",(2.2,1.4,9),(hx,dyf-.9,hz-1.0),"stainless",.8)
 lk=cylinder(o,"key_lock",1.25,.8,(hx,dyf-.6,hz+5.6),"stainless",24,.2);lk.rotation_euler[0]=1.5708
 kc=cube(o,"key_lock_slot",(.25,.2,1.1),(hx,dyf-1.05,hz+5.6),"metal_dark",0)
 line(o,"padlock_hasp_staple",[(hx-.9,dyf-.1,hz-8.0),(hx-.9,dyf-1.3,hz-8.0),(hx+.9,dyf-1.3,hz-8.0),(hx+.9,dyf-.1,hz-8.0)],2.6,"stainless")
 cube(o,"hasp_plate",(3.4,.3,2.4),(hx,dyf-.1,hz-8.0),"stainless",.4)
 cube(o,"number_plate",(7.5,.3,3.2),(0,dyf-.1,dz1-20),"brass",.4)
 ez0,ez1=dz0+22,dz1-24
 cube(o,"door_pressed_panel",(dw-15,.5,ez1-ez0),((dx0+4+dx1-11)/2,dyf-.15,(ez0+ez1)/2),m,4)
 # three barrel hinges on the hinge side, knuckles proud of the seam
 for z in (dz0+12,(dz0+dz1)/2,dz1-12):
  cylinder(o,"hinge_pin_%s"%int(z),.8,7.0,(dx0-g/2,dyf-.05,z),"stainless",20,.25)
  cylinder(o,"hinge_cap_%s"%int(z),.5,7.8,(dx0-g/2,dyf-.05,z),"stainless",16,.15)
 # back: stiffener channels and anti-tip wall bracket (between back panel face and wall line)
 yb=d/2-.25
 for i,z in enumerate((zp+(h-zp)*.33,zp+(h-zp)*.66)):
  cube(o,"back_stiffener_%d"%i,(w-8,.5,3.0),(0,yb,z),m,.2)
 # r13: the anti-tip bracket was a flat black plate that read as a hole; it is now a slim
 # bracket stamped in the body colour, flush with the stiffener plane.
 cube(o,"anti_tip_bracket",(10,.5,3.2),(0,yb,h-6),m,.2)
 # interior
 cube(o,"internal_upper_shelf",(w-2*si-2*t-.4,d/2-yf-ff-1.6,1.6),(0,(yf+ff+d/2-1.3)/2,h-30),inner,.6)
 rail=cylinder(o,"hanging_rail",1.0,w-2*si-2*t-.2,(0,1.0,h-39),"stainless",20,.3);rail.rotation_euler[1]=1.5708
 _painted(o,m,"locker_powder_r11")
 set_dynamic(o,support_surfaces=[{"name":"upper_shelf","kind":"shelf","surface_height_cm":h-30,"size_cm":[w-4,d-7],"center_cm":[0,1,h-30],"max_load_kg":10}],component_rules={"fixed_parts":["carcass_side_left","carcass_side_right","locker_front_door","back_panel"],"repeat_modules":["vent_slot_door_top_%02d"%i for i in range(6)],"material_slots":{"body":"metal","door":"metal","interior":"wood_or_metal"},"anchor_rules":{"wall_tipping_prevention_required":True}})
 return o
def install(register):
 p={"width":number("width",48,42,64,"Single locker outside width"),"depth":number("depth",51,45,58,"Locker depth"),"height":number("height",190,165,215,"Locker height"),"metal":choice("lacquer_sage",("lacquer_sage","metal_dark","lacquer_cream"),"Painted locker colour"),"interior":choice("oak",("oak","walnut","stainless"),"Inner shelf material")}
 md={"bbox_cm":{"min":[-24,-25.5,0],"max":[24,25.5,190],"size":[48,51,190]},"mount":"floor","role":"storage","clearance_cm":{"front":65,"behind":8},"support_surfaces":[],"description":"Steel single locker: face-framed carcass on a recessed plinth, inset louvred door with three hinges, lift latch, key lock and number plate, side louvres, upper shelf and hanging rail. Safe fixing to wall required."}
 register("locker","single",single,p,md,[{"relation":"floor","description":"Floor-supported storage requires anti-tip fixings and door swing clearance."}],catalog_label_params=["height","width","metal"])
