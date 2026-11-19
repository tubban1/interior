"""Freestanding basketball hoop with angled post, backboard, orange rim, hanging net and weighted rolling base."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form


def freestanding(p):
 # r18: straight two-stage telescopic post at a deliberate ~6 deg lean, parallelogram extension
 # arms bolted to a steel mounting plate behind a framed backboard, outlined shooter square,
 # bracketed rim with a full diamond-mesh net, and a moulded two-tier ballast base with real
 # rubber wheels, hubs, axle, fill cap, rear grab handle and bumper skirt.
 o=root("basketball_hoop_freestanding");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 # ---- weighted rolling base (y+ is the rear, the hoop faces y-) ----
 bw,bd,bh=w*.70,d*.48,h*.07;bcy=d*.235
 cube(o,"ballast_base",(bw,bd,bh),(0,bcy,bh/2),b,35,4)
 cube(o,"ballast_base_moulded_deck",(bw*.76,bd*.58,5),(0,bcy-1.5,bh+2.3),b,15,3)
 cube(o,"ballast_base_bumper_skirt",(bw+.6,bd+.6,3.2),(0,bcy,1.8),"rubber_black",8,3)
 cube(o,"ballast_base_fill_cap",(9,9,1.6),(-bw*.30,bcy+9,bh+5.3),"rubber_black",4,3)
 wy=bcy+bd/2-8.5;wr=8
 for sx in (-1,1):
  cylinder(o,"transport_wheel_tyre_%s"%sx,wr,4,(sx*(bw/2+2),wy,wr),"rubber_black",48,4).rotation_euler[1]=math.pi/2
  cylinder(o,"transport_wheel_hub_%s"%sx,4.2,4.8,(sx*(bw/2+2.1),wy,wr),"metal_light",32,1).rotation_euler[1]=math.pi/2
 line(o,"transport_wheel_axle",[(-(bw/2+4.3),wy,wr),(bw/2+4.3,wy,wr)],9,"metal_dark")
 hy=bcy+bd/2-7
 line(o,"rear_grab_handle",[(-15,hy,bh-1),(-15,hy+2.5,bh+7),(15,hy+2.5,bh+7),(15,hy,bh-1)],12,t)
 # ---- straight, deliberately leaning two-stage telescopic post ----
 py0,pz0,k=d*.25,bh*.55,.105
 def py(z):return py0-(z-pz0)*k
 ztop=h*.893;zj=h*.50
 line(o,"post_lower_section",[(0,py(pz0),pz0),(0,py(zj+3),zj+3)],45,t)
 line(o,"post_upper_telescopic_section",[(0,py(zj-6),zj-6),(0,py(ztop),ztop)],38,t)
 cylinder(o,"post_base_socket_boss",8,9,(0,py(bh+8),bh+8),"metal_dark",48,2)
 cylinder(o,"post_telescopic_collar",5.6,9,(0,py(zj),zj),"metal_dark",48,2)
 line(o,"post_height_adjust_knob_stem",[(4,py(zj),zj),(9.5,py(zj),zj)],12,"metal_dark")
 cylinder(o,"post_height_adjust_knob",2.4,2.6,(10,py(zj),zj),"rubber_black",32,1).rotation_euler[1]=math.pi/2
 cylinder(o,"post_top_cap",4.2,2.4,(0,py(ztop),ztop+.4),"rubber_black",48,1)
 # ---- backboard: framed panel, outlined shooter square ----
 BW,BH=w*.94,h*.24;bz=h*.96-BH/2;by=-14
 cube(o,"backboard",(BW-5,2.5,BH-5),(0,by,bz),"lacquer_cream",2)
 cube(o,"backboard_frame_top",(BW-6.8,4,3.5),(0,by,bz+BH/2-1.75),"metal_dark",3)
 cube(o,"backboard_frame_bottom",(BW-6.8,4,3.5),(0,by,bz-BH/2+1.75),"metal_dark",3)
 for sx in (-1,1):
  cube(o,"backboard_frame_side_%s"%sx,(3.5,4.2,BH),(sx*(BW/2-1.75),by,bz),"metal_dark",3)
 cz=h*.78;front=by-1.25
 sq_w,sq_h,sw=w*.46,h*.127,2.5;sq_z0=cz+3;sy=front-.25
 cube(o,"backboard_target_square_top",(sq_w,.6,sw),(0,sy,sq_z0+sq_h-sw/2),"rubber_black",1)
 cube(o,"backboard_target_square_bottom",(sq_w,.6,sw),(0,sy,sq_z0+sw/2),"rubber_black",1)
 for sx in (-1,1):
  cube(o,"backboard_target_square_side_%s"%sx,(sw,.62,sq_h-2*sw+.2),(sx*(sq_w/2-sw/2),sy,sq_z0+sq_h/2),"rubber_black",1)
 # ---- mounting plate + parallelogram extension arms joining post to board ----
 back=by+1.25
 mz=bz-h*.04
 cube(o,"backboard_mounting_plate",(34,3.5,30),(0,back+1.6,mz),"metal_dark",3)
 arm_x=7
 for name,zp,zb in (("upper",mz+16,mz+11),("lower",mz-8,mz-11)):
  line(o,"extension_arm_pivot_pin_%s"%name,[(-arm_x-1.5,py(zp),zp),(arm_x+1.5,py(zp),zp)],10,"metal_light")
  cylinder(o,"extension_arm_post_clamp_%s"%name,5.4,8,(0,py(zp),zp),"metal_dark",48,2)
  for sx in (-1,1):
   line(o,"extension_arm_%s_%s"%(name,sx),[(sx*arm_x,py(zp),zp),(sx*(arm_x+2),back+2,zb)],14,t)
 # ---- rim with mounting bracket, flange and gussets ----
 cube(o,"rim_mounting_bracket",(18,2.6,13),(0,front-1.2,cz-5.5),"metal_dark",2)
 # r19: regulation-size ring (real rims are a fixed 45-46 cm inside diameter regardless of board
 # width): 23.5 cm centreline radius with a 16 mm tube -> 45.4 cm ID / 48.6 cm OD.
 rim_r=23.5;rim_back=front-2.45;cy=rim_back-rim_r
 pts=[(rim_r*math.cos(2*math.pi*i/64),cy+rim_r*math.sin(2*math.pi*i/64),cz) for i in range(65)]
 line(o,"circular_basketball_rim",pts,8,"terracotta")
 cube(o,"rim_support_flange",(12,8,1.2),(0,rim_back-3.6,cz-1.5),"metal_dark",1)
 for sx in (-1,1):
  line(o,"rim_gusset_strut_%s"%sx,[(sx*5,front-1.5,cz-10),(sx*5,rim_back-7,cz-1.8)],8,"metal_dark")
 # ---- diamond-mesh net: two families of counter-twisting strands ----
 N,L,dz=14,7,h*.021
 def node(a,k):
  r=rim_r*(1-.40*k/(L-1));return (r*math.cos(a),cy+r*math.sin(a),cz-k*dz)
 step=2*math.pi/N
 for i in range(N):
  for sgn,tag in ((1,"r"),(-1,"l")):
   line(o,"woven_net_strand_%s%02d"%(tag,i),[node((i+sgn*k/2)*step,k) for k in range(L)],3,"cotton_white")
 return o


def install(register):
 install_form(register,"basketball_hoop","freestanding",freestanding,[120,135,300],"Freestanding basketball hoop with angled post, backboard, orange rim, hanging net and weighted rolling base",role="outdoor")
