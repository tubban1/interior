"""Distinct ChatGPT-authored parametric keyboard_stand/X_frame Form.

Round-19 rebuild: a real single-braced X keyboard stand. Two nested steel frames (outer pair of
tubes at +-yo, inner pair at +-yi) cross at the centre and are tied by one through-bolt with
pivot bushings, washers, a lacquered lock knob at the front and a hex nut at the rear. Each frame
ends in a lacquered foot bar on rubber end feet and a lacquered support arm wrapped in rubber
grip sleeves with end stops; cast T-brackets join every tube to its bar. A slotted height-lock
plate with a pull pin sits on the front outer tube. Default geometry fills exactly w x d x h.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form

def _ycyl(o,part,r,length,c,mat,verts=32,bev=1.5):
 cy=cylinder(o,part,r,length,c,mat,verts,bev);cy.rotation_euler[0]=math.pi/2
 return cy

def X_frame(p):
 o=root("keyboard_stand_X_frame")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 rt=1.4                       # frame tube radius (28 mm)
 rb=1.5                       # foot bar / arm core radius
 rf=1.8                       # rubber foot cap radius (rests on the floor)
 rs=1.85                      # rubber grip sleeve radius
 re=2.1                       # rubber end-stop radius (sets the top height)
 yo=d*.22                     # outer frame tube plane
 yi=yo-2*rt-.5                # inner frame tube plane (0.5 cm bushing gap)
 xb=w/2-rf                    # foot bar axis
 xt=w/2-re-w*.03              # support arm axis (slightly inboard of the feet)
 zb=rf                        # foot bar axis height: rubber feet rest on z=0
 zt=h-re                      # support arm axis height: end stops reach z=h
 zc=zb+xb/(xb+xt)*(zt-zb)     # crossing / pivot height (frames are mirror images -> x=0)
 ang=math.atan2(zt-zb,xb+xt)
 ye=d/2-.9                    # end-stop centre (1.8 cm caps reach +-d/2)
 yf=d*.40                     # rubber foot centre
 # outer frame: foot at -x, arm at +x; inner frame mirrored.
 for s,yt,tag in ((1,yo,"outer"),(-1,yi,"inner")):
  xfoot,xarm=-s*xb,s*xt
  for sy in (-1,1):
   line(o,"%s_tube_%s"%(tag,"front" if sy<0 else "rear"),[(xfoot,sy*yt,zb),(xarm,sy*yt,zt)],rt*10,t)
   # cast T-brackets clamping the tube ends onto the bars
   cube(o,"%s_foot_bracket_%d"%(tag,sy),(3.5,3.2,3.6),(xfoot,sy*yt,zb+.2),b,bevel_mm=4)
   cube(o,"%s_arm_bracket_%d"%(tag,sy),(3.5,3.2,3.8),(xarm,sy*yt,zt-.2),b,bevel_mm=4)
  # foot bar on two rubber end feet
  line(o,tag+"_foot_bar",[(xfoot,-yf,zb),(xfoot,yf,zb)],rb*10,b)
  for sy in (-1,1):
   _ycyl(o,"%s_rubber_foot_%d"%(tag,sy),rf,4.0,(xfoot,sy*yf,zb),"rubber_black",32,3)
  # support arm: lacquered core, rubber grip sleeves between brackets, rubber end stops
  line(o,tag+"_support_arm",[(xarm,-ye,zt),(xarm,ye,zt)],rb*10,b)
  _ycyl(o,tag+"_grip_sleeve_mid",rs,2*(yt-1.9),(xarm,0,zt),"rubber_black",32,2)
  y0,y1=yt+1.9,ye-.8
  for sy in (-1,1):
   _ycyl(o,"%s_grip_sleeve_%d"%(tag,sy),rs,y1-y0,(xarm,sy*(y0+y1)/2,zt),"rubber_black",32,2)
   _ycyl(o,"%s_end_stop_%d"%(tag,sy),re,1.8,(xarm,sy*ye,zt),"rubber_black",32,4)
 # pivot: through-bolt, bushings between the nested tubes, washers, lock knob and rear nut
 yw=yo+rt+.2
 _ycyl(o,"pivot_bolt",.6,2*(yw+1.1),(0,0,zc),"stainless",24,.5)
 # pivot cross tube tying the front and rear crossings together (between the inner tubes)
 _ycyl(o,"pivot_cross_tube",1.1,2*yi-.6,(0,0,zc),t,32,1)
 for sy in (-1,1):
  _ycyl(o,"pivot_bushing_%d"%sy,1.9,yo-yi,(0,sy*(yo+yi)/2,zc),t,32,1)
  _ycyl(o,"pivot_washer_%d"%sy,2.2,.5,(0,sy*yw,zc),"stainless",32,1)
 _ycyl(o,"lock_knob_hub",1.5,1.4,(0,-(yw+.9),zc),b,32,1)
 _ycyl(o,"lock_knob",3.4,2.2,(0,-(yw+2.6),zc),b,12,6)
 _ycyl(o,"pivot_nut",1.3,1.1,(0,yw+.75,zc),"stainless",6,.5)
 # slotted height-lock plate with pull pin on the front outer tube, below the pivot
 ca,sa=math.cos(ang),math.sin(ang)
 px,pz=-13.0*ca,zc-13.0*sa
 yp=-(yo+rt+.2)
 cube(o,"height_lock_plate",(15,.5,3.4),(px,yp,pz),t,bevel_mm=1.5).rotation_euler[1]=-ang
 for k in (-2,-1,0,1,2):
  _ycyl(o,"lock_slot_%d"%(k+2),.42,.2,(px+k*2.6*ca,yp-.3,pz+k*2.6*sa),"rubber_black",16,0)
 qx,qz=px+2.6*ca,pz+2.6*sa+1.1
 _ycyl(o,"pull_pin",.45,3.6,(qx,yp-1.2,qz),"stainless",16,.3)
 _ycyl(o,"pull_pin_knob",1.2,1.4,(qx,yp-3.4,qz),b,24,3)
 return o

def install(register):
 install_form(register,"keyboard_stand","X_frame",X_frame,[91, 47, 89],"Distinct original geometry for keyboard_stand X_frame",role="equipment")
