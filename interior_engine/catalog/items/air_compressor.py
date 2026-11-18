"""Portable horizontal air compressor with vessel, motor, wheels and pressure gauges."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items.lamp import lathe
from interior_engine.catalog.items._night14_contract import install_form
def small(p):
 o=root("air_compressor_small");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 hp=math.pi/2
 def ax(c):c.rotation_euler[1]=hp;return c   # cylinder axis along X
 def ay(c):c.rotation_euler[0]=hp;return c   # cylinder axis along Y
 # Tank: dished-end vessel along X. Its belly sits 0.3 cm above the wheel axle centre line, so
 # the axle, brackets, foot and saddles below all bite into the shell.
 r=d*.36;rw=d*.2;zt=rw+.3+r;T=zt+r;L=w*.88;e=r*.45
 arc=[math.radians(15*k) for k in range(1,7)]
 prof=[(0,-L/2)]+[(r*math.sin(a),-L/2+e*(1-math.cos(a))) for a in arc]
 prof+=[(r*math.sin(a),L/2-e*(1-math.cos(a))) for a in reversed(arc)]+[(0,L/2)]
 tank=lathe(o,"horizontal_pressure_vessel",prof,b,64);tank.location=(0,0,zt/100);tank.rotation_euler[1]=hp
 for s in (-1,1):ax(cylinder(o,"welded_end_cap_"+str(s),r+.12,.9,(s*(L/2-e-.6),0,zt),b,64,1))
 cube(o,"rating_plate",(7,.3,4),(w*.05,-r+.05,zt),"stainless",.5)
 # Wheel end (-X): through axle under the belly, two brackets up into the shell, wheels outboard.
 xw=-w*.30;yw=d/2-1.7
 ay(cylinder(o,"wheel_axle",.9,2*yw,(xw,0,rw),t,24,0))
 for s in (-1,1):
  cube(o,"axle_bracket_"+str(s),(5,1.6,6),(xw,s*r*.55,rw+2.2),t,1)
  ay(cylinder(o,"rubber_wheel_"+str(s),rw,3.2,(xw,s*yw,rw),"rubber_black",48,5))
  ay(cylinder(o,"wheel_hub_"+str(s),rw*.45,3.6,(xw,s*yw,rw),"stainless",32,1))
 # Foot end (+X): steel saddle foot welded into the belly, on two rubber pads.
 xf=w*.30;ft=zt-.76*r+.3
 cube(o,"steel_support_foot",(3.5,r*1.3,ft-1.2),(xf,0,(ft+1.2)/2),t,1.5)
 for s in (-1,1):cylinder(o,"rubber_foot_pad_"+str(s),1.9,1.7,(xf,s*r*.5,.85),"rubber_black",32,2)
 # Top deck: plate tangent to the shell, carried by two saddles that reach into it.
 px0,px1=-w*.265,w*.33;P=T+.9
 cube(o,"motor_deck_plate",(px1-px0,r*1.45,1.6),((px0+px1)/2,0,T+.1),t,2)
 for i,x in enumerate((px0+5,px1-5)):cube(o,"deck_saddle_%d"%i,(2.5,r*1.45,5.2),(x,0,T-1.9),t,1)
 kz=(h-P)/20.5
 # Electric motor (finned, axis along X) on a foot bolted to the deck.
 mr=6.0*kz;ml=w*.22;mcx=px0+1.8+ml/2;mz=P+mr-.3
 ax(cylinder(o,"motor_block",mr,ml,(mcx,0,mz),b,48,4))
 for i in range(6):ax(cylinder(o,"cooling_fin_%d"%i,mr+.35,.55,(mcx-ml/2+ml*(.2+.12*i),0,mz),b,48,1))
 ax(cylinder(o,"motor_fan_cowl",mr*.86,2.4,(mcx-ml/2-.9,0,mz),t,48,3))
 cube(o,"motor_foot",(ml*.7,mr*1.5,2.2),(mcx,0,P+.9),t,1)
 cube(o,"motor_terminal_box",(4,3.5,2),(mcx,0,mz+mr+.6),t,1.5)
 # Pump: crankcase, finned cylinder and head, shaft-coupled to the motor.
 pcx=mcx+ml/2+8.5
 ax(cylinder(o,"drive_coupling",1.7,5,(mcx+ml/2+2,0,mz),"stainless",32,1))
 cube(o,"pump_crankcase",(9,9,8.5*kz),(pcx,0,P+4.25*kz-.1),t,4)
 cylinder(o,"pump_cylinder",3.3,6.5*kz,(pcx,0,P+11.25*kz-.3),t,48,1)
 for i in range(5):cylinder(o,"pump_cylinder_fin_%d"%i,4.2,.5,(pcx,0,P+(9+1.1*i)*kz),t,48,1)
 cube(o,"pump_head",(8.4,8.4,1.8),(pcx,0,P+15.1*kz-.3),t,2)
 ay(cylinder(o,"intake_air_filter",2.1,3.6,(pcx,-5.6,P+12*kz),"rubber_black",32,3))
 line(o,"discharge_pipe",[(pcx+3.8,2.5,P+14.8*kz),(pcx+6.2,2.5,P+14.8*kz),(pcx+6.2,2.5,P-.5)],4,"brass")
 # Pressure switch box with regulator knob; brass manifold on its front carries both gauges
 # and the outlet coupler.
 cbx=px1-3.6;mnz=P+3.5*kz
 cube(o,"pressure_switch_box",(6,7,7*kz),(cbx,0,P+3.5*kz-.1),t,3)
 cylinder(o,"regulator_knob",1.5,2.2,(cbx,.8,P+7*kz+.9),"berry_red",32,3)
 cube(o,"gauge_manifold",(11,2.4,2.4),(cbx,-4.6,mnz),"brass",1.5)
 for i,(gx,tilt) in enumerate(((cbx-2.6,.7),(cbx+2.6,-.5))):
  gz=mnz+3.4
  ay(cylinder(o,"gauge_%d"%i,2.5,1.8,(gx,-4.9,gz),"stainless",48,2))
  ay(cylinder(o,"gauge_dial_%d"%i,2.1,.3,(gx,-5.85,gz),"book_paper",48,.5))
  cube(o,"gauge_needle_%d"%i,(.2,.12,2.4),(gx,-6.02,gz),"berry_red",.3).rotation_euler[1]=tilt
  ay(cylinder(o,"gauge_needle_hub_%d"%i,.35,.25,(gx,-6.05,gz),"metal_dark",16,.5))
 cx0,cx1=cbx+5.3,L/2+.8
 ax(cylinder(o,"outlet_quick_coupler",.8,cx1-cx0,((cx0+cx1)/2,-4.6,mnz),"brass",24,1))
 # Recoil hose: plugged into the coupler, hanging as a spiral beside the tank end.
 hr=2.3;hxc=cx1+.3+hr;n=114;zb=zt-r*.2;drop=(mnz-.4-zb)/n
 pts=[(cx1-.3,-4.6,mnz)]+[(hxc+hr*math.cos(math.pi+.5*i),-4.6+hr*math.sin(math.pi+.5*i),mnz-.4-i*drop) for i in range(1,n+1)]
 line(o,"coiled_hose",pts,4.5,"terracotta")
 ex,ey,ez=pts[-1]
 cylinder(o,"hose_end_fitting",.75,3,(ex,ey,ez-1.2),"brass",24,1)
 # Carry handle: tube hoop footed in the deck plate behind the motor and pump, rubber grip on top.
 hy=r*.6;hx0,hx1=px0+1.5,px1-1.6;hz=h-1.5
 line(o,"carry_handle",[(hx0,hy,P-.8),(hx0,hy,hz-2.3),(hx0+2.3,hy,hz),(hx1-2.3,hy,hz),(hx1,hy,hz-2.3),(hx1,hy,P-.8)],11,t)
 for i,x in enumerate((hx0,hx1)):cylinder(o,"handle_flange_%d"%i,1.4,.7,(x,hy,P+.25),t,32,1)
 ax(cylinder(o,"handle_grip",1.5,(hx1-hx0)*.4,((hx0+hx1)/2,hy,hz),"rubber_black",32,3))
 return o
def install(register):install_form(register,"air_compressor","small",small,(64,34,53),"Portable wheeled compressor with horizontal vessel, finned motor, two gauges, hose and carry handle",role="equipment")
