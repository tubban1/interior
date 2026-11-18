"""Original independent topology: Acoustic drum kit: bass, snare, toms, floor tom, cymbals and metal stands.

Round-10 repair: a complete, connected five-piece kit as set up for a right-handed drummer seated
at +y facing -y. Every drum has coated batter and resonant heads, chrome (bass: painted) hoops
and chrome tube lugs. The 22" bass drum rests on its hoops and two spurs, carries the double tom
holder for the 10" and 12" rack toms, and has its pedal; the 14" snare sits in the basket of a
tripod snare stand; the 16" floor tom stands on three legs; the hi-hat (pedal, rod, clutch), the
16" crash and the 20" ride stand on braced chrome tripods with rubber feet; and a drum throne.
The cymbals are lathed brass with a bell, a bow and a thin edge."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items.lamp import lathe
from interior_engine.catalog.items._night14_contract import install_form

def _tf(c,th,p):
 """Local drum coordinates (axis = local z) -> world, for a drum tilted by th about x."""
 x,y,z=p;cs,sn=math.cos(th),math.sin(th)
 return (c[0]+x,c[1]+y*cs-z*sn,c[2]+y*sn+z*cs)

def _ring(c,th,r,zl,n=48):
 pts=[_tf(c,th,(r*math.cos(2*math.pi*k/n),r*math.sin(2*math.pi*k/n),zl)) for k in range(n)]
 return pts+[pts[0]]

def _drum(o,tag,c,R,dep,th,shell,hoop_mat,hoop_mm=6,hoop_off=.25,hoop_z=.25,lugs=6):
 cylinder(o,tag+"_shell",R,dep,c,shell,64,2).rotation_euler[0]=th
 for s,nm in ((1,"batter"),(-1,"resonant")):
  cylinder(o,"%s_%s_head"%(tag,nm),R*.985,.4,_tf(c,th,(0,0,s*(dep/2+.1))),"cotton_white",64,.5).rotation_euler[0]=th
  line(o,"%s_%s_hoop"%(tag,nm),_ring(c,th,R+hoop_off,s*(dep/2+hoop_z)),hoop_mm,hoop_mat)
 for k in range(lugs):
  a=2*math.pi*(k+.5)/lugs;rl=R+.3
  line(o,"%s_tube_lug_%d"%(tag,k),[_tf(c,th,(rl*math.cos(a),rl*math.sin(a),-dep/2)),
       _tf(c,th,(rl*math.cos(a),rl*math.sin(a),dep/2))],3.5,"stainless")

def _tripod(o,tag,x,y,zc,ztop,spread,angles,t):
 """Braced chrome tripod: column, upper leg collar, three legs with rubber feet, lower brace collar."""
 zl=max(4.0,zc*.3)
 line(o,tag+"_column",[(x,y,zl-1),(x,y,ztop)],9,"stainless")
 cylinder(o,tag+"_leg_collar",1.7,4,(x,y,zc),t,24,.5)
 cylinder(o,tag+"_brace_collar",1.5,2.5,(x,y,zl),t,24,.5)
 for k,a in enumerate(angles):
  r=math.radians(a);fx,fy=x+spread*math.cos(r),y+spread*math.sin(r)
  line(o,"%s_leg_%d"%(tag,k),[(x,y,zc-1.5),(fx,fy,1.0)],7,"stainless")
  mx,my,mz=(x+fx)/2,(y+fy)/2,(zc-1.5+1.0)/2
  line(o,"%s_brace_%d"%(tag,k),[(mx,my,mz),(x,y,zl)],4,"stainless")
  cylinder(o,"%s_foot_%d"%(tag,k),1.3,2,(fx,fy,1.0),"rubber_black",16,.4)

def _cym_profile(R):
 def top(r):
  if r<=5.5:return 2.9-1.5*(r/5.5)**2
  return 1.4*(1-(r-5.5)/(R-5.5))**1.3
 def bot(r):return top(r)-(.32-.17*r/R)
 rs=sorted(set([i*5.5/8 for i in range(1,9)]+[5.5+i*(R-5.5)/20 for i in range(1,20)]))
 return [(0,bot(0))]+[(r,bot(r)) for r in rs]+[(R,-.075)]+[(r,top(r)) for r in reversed(rs)]+[(0,top(0))]

def _cymbal(o,tag,x,y,zbell,R,inverted=False):
 """Brass cymbal whose bell underside (or, inverted, bell bottom) sits at zbell."""
 prof=_cym_profile(R)
 if inverted:
  prof=[(r,-z) for r,z in reversed(prof)];zloc=zbell+2.9
 else:zloc=zbell-prof[0][1]
 ob=lathe(o,tag,prof,"brass",64);ob.location=(x/100,y/100,zloc/100)
 return zloc

def acoustic(p):
 o=root("drum_kit_acoustic")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 # 22" bass drum on its hoops, two spurs, front port; tom holder block on top.
 R=28.0;dep=40.0;cz=29.9;bc=(0,-20,cz)
 _drum(o,"bass_drum",bc,R,dep,math.pi/2,b,b,12,.7,.4,10)
 cylinder(o,"bass_front_port",5.5,.2,(9,bc[1]-(dep/2+.35),cz-9),"rubber_black",48,.3).rotation_euler[0]=math.pi/2
 for s in (-1,1):
  cube(o,"bass_spur_bracket_%s"%s,(3,4,3),(s*27.2,-32,cz-9.9),t,.6)
  line(o,"bass_spur_%s"%s,[(s*25.4,-32,cz-9.7),(s*36,-44,1.0)],7,"stainless")
  cylinder(o,"bass_spur_foot_%s"%s,1.2,2,(s*36,-44,1.0),"rubber_black",16,.4)
 # Bass pedal on the drummer side, clamped to the rear hoop.
 cube(o,"bass_pedal_baseplate",(12,24,.8),(0,13.7,.4),t,.3)
 cube(o,"bass_pedal_hoop_clamp",(5,2.4,2),(0,1.2,1.0),t,.4)
 cube(o,"bass_pedal_footboard",(7.5,20,.8),(0,14.5,3.0),t,.3).rotation_euler[0]=math.radians(-12)
 for s in (-1,1):line(o,"bass_pedal_post_%s"%s,[(s*4.5,3.5,.8),(s*4.5,3.5,17)],6,"stainless")
 line(o,"bass_pedal_axle",[(-4.5,3.5,16),(4.5,3.5,16)],5,"stainless")
 line(o,"bass_pedal_link",[(0,5.0,5.0),(0,3.6,15.5)],3,"stainless")
 line(o,"bass_beater_shaft",[(0,3.5,16),(0,2.6,26)],3.5,"stainless")
 cylinder(o,"bass_beater_felt",2.2,3,(0,2.0,27.2),"felt_sage",32,.8).rotation_euler[0]=math.pi/2
 # Double tom holder: block on the bass shell, post, two arms into brackets on the toms.
 cube(o,"tom_holder_block",(6,8,3),(0,-14,cz+R+.1),t,.6)
 line(o,"tom_holder_post",[(0,-14,cz+R+.5),(0,-14,66)],11,"stainless")
 for tag,c,Rt,dt in (("rack_tom_10",(15,-14,72),12.7,20),("rack_tom_12",(-17,-14,74),14.5,22)):
  th=-.17;_drum(o,tag,c,Rt,dt,th,b,"stainless",6,.25,.25,6)
  s=-1 if c[0]>0 else 1
  bx=c[0]+s*(Rt+.2)
  cube(o,tag+"_mount_bracket",(2.4,3,4),(bx,c[1],c[2]),t,.5)
  line(o,tag+"_holder_arm",[(0,-14,65.5),(bx-s*.4,c[1],c[2]-.5)],8,"stainless")
 # 14" snare in the basket of a tripod snare stand.
 sc=(36,20,58);Rs=17.8;ds=14;ths=-.07
 _drum(o,"snare_drum",sc,Rs,ds,ths,b,"stainless",6,.25,.25,8)
 cube(o,"snare_throw_off",(1.6,2.4,3.2),_tf(sc,ths,(Rs+.6,0,0)),t,.5)
 zt=sc[2]-ds/2-4
 _tripod(o,"snare_stand",sc[0],sc[1],22,zt,24,(90,210,330),t)
 cylinder(o,"snare_basket_hub",1.6,2,(sc[0],sc[1],zt),t,24,.4)
 for k in range(3):
  a=2*math.pi*k/3+math.pi/6
  line(o,"snare_basket_arm_%d"%k,[(sc[0],sc[1],zt),_tf(sc,ths,(.8*Rs*math.cos(a),.8*Rs*math.sin(a),-ds/2-.25))],6,"stainless")
 # 16" floor tom on three legs.
 fc=(-44,18,44);Rf=20;dfl=36
 _drum(o,"floor_tom",fc,Rf,dfl,0,b,"stainless",6,.25,.25,8)
 for k,a in enumerate((90,210,330)):
  r=math.radians(a);ca,sa=math.cos(r),math.sin(r)
  cube(o,"floor_tom_leg_bracket_%d"%k,(3.2,3.2,5),(fc[0]+(Rf+1.2)*ca,fc[1]+(Rf+1.2)*sa,fc[2]+6),t,.5)
  line(o,"floor_tom_leg_%d"%k,[(fc[0]+(Rf+1.4)*ca,fc[1]+(Rf+1.4)*sa,fc[2]+7.5),(fc[0]+(Rf+9)*ca,fc[1]+(Rf+9)*sa,1.0)],7,"stainless")
  cylinder(o,"floor_tom_foot_%d"%k,1.3,2,(fc[0]+(Rf+9)*ca,fc[1]+(Rf+9)*sa,1.0),"rubber_black",16,.4)
 # Hi-hat: tripod, pedal and link, two cymbals on the pull rod with a clutch.
 hx,hy,hz=62,14,80
 _tripod(o,"hihat_stand",hx,hy,24,hz+.15,24,(270,30,150),t)
 cube(o,"hihat_pedal_baseplate",(8,26,.8),(hx,hy+14,.4),t,.3)
 cube(o,"hihat_pedal_footboard",(7,22,.8),(hx,hy+15,3.0),t,.3).rotation_euler[0]=math.radians(-11)
 line(o,"hihat_pedal_link",[(hx,hy+4.5,5.0),(hx,hy+.4,9)],4,"stainless")
 _cymbal(o,"hihat_bottom_cymbal",hx,hy,hz,18,True)
 _cymbal(o,"hihat_top_cymbal",hx,hy,hz+3.9+2.58,18)
 line(o,"hihat_pull_rod",[(hx,hy,hz-2),(hx,hy,hz+8.6)],3.5,"stainless")
 cylinder(o,"hihat_clutch",1.0,1.6,(hx,hy,hz+7.5),t,24,.4)
 # Crash and ride cymbals on straight tripod stands with wing nuts.
 for tag,x,y,zs,Rc,ang in (("crash",46,-30,106,20.3,(30,150,270)),("ride",-62,-10,98,25.4,(30,150,270))):
  _tripod(o,tag+"_stand",x,y,26,zs+.15,26,ang,t)
  zl=_cymbal(o,tag+"_cymbal",x,y,zs,Rc)
  cylinder(o,tag+"_wing_nut",.9,.8,(x,y,zl+3.2),t,6,.3)
 # Drum throne.
 _tripod(o,"throne",0,46,16,44.2,22,(90,210,330),t)
 cylinder(o,"throne_seat_base",9,1.6,(0,46,44.5),t,32,.5)
 cylinder(o,"throne_seat",17,8,(0,46,49.2),"leather_black",64,25)
 return o

def install(register):
 install_form(register,"drum_kit","acoustic",acoustic,[160, 140, 118],'Acoustic drum kit: bass, snare, toms, floor tom, cymbals and metal stands',role="equipment")
