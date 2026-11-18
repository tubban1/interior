"""Original independent topology: Tripod artist easel with angled uprights, adjustable canvas ledge and rear brace.

2026-11-17 repair r10: rebuilt as a real A-frame studio easel in square-section timber. Two splayed
front legs and a central mast share one leaning front plane; a lower rail joins legs and mast foot,
a top block joins the leg tops and mast, and the rear leg hangs from that block on a through-bolt.
A horizontal stay ties the mast to the rear leg. The canvas tray and top canvas clamp slide on the
mast through collars with wing knobs. Painted (lacquer) body choices colour the tray and clamp;
the frame itself is oak timber then (metal_dark / oak bodies keep the frame in that finish)."""
import math
from mathutils import Vector, Matrix
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._night14_contract import install_form


def _beam(o,part,p0,p1,wx,wy,mat,bevel=3):
 """Square-section timber from p0 to p1 (cm); local X stays as close to world X as possible."""
 a=Vector(p0);b=Vector(p1);v=b-a;L=v.length
 ob=cube(o,part,(wx,wy,L),tuple((a+b)/2),mat,bevel)
 z=v.normalized();x=Vector((1,0,0));x=(x-x.dot(z)*z).normalized();y=z.cross(x)
 ob.rotation_mode="QUATERNION";ob.rotation_quaternion=Matrix((x,y,z)).transposed().to_quaternion()
 return ob


def studio(p):
 o=root("easel_studio")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 frame=b if b in ("oak","metal_dark") else "oak"
 # Front plane: feet at y=-0.30d, leaning back to y=-0.08d at the leg tops (z=0.97h).
 ztop=h*.97;yf0,yf1=-d*.30,-d*.08
 def fy(z):return yf0+(yf1-yf0)*z/ztop
 xf0,xf1=w*.36,w*.057;lw,ld=3.4,2.4;mw=4.4
 def fx(z):return xf0+(xf1-xf0)*z/ztop
 for i,s in enumerate((-1,1)):
  _beam(o,"front_timber_leg_%d"%i,(s*xf0,fy(.4),.4),(s*xf1,fy(ztop),ztop),lw,ld,frame)
 # Central mast in the same plane, from the lower rail up to full height.
 zr=h*.20
 _beam(o,"central_adjustment_post",(0,fy(zr),zr),(0,fy(h),h),mw,ld,frame)
 # Lower rail: legs to legs through the mast foot.
 xr=fx(zr)+1.2
 cube(o,"lower_cross_brace",(2*xr,ld,4),(0,fy(zr),zr),frame,3)
 # Top block joins both leg tops and the mast (behind the front plane, overlapping 1.2 cm).
 zb=h*.93;yb=fy(zb)
 cube(o,"top_joint_block",(w*.20,3.2,7),(0,yb+1.6,zb),frame,3)
 # Rear leg hangs from the block on a through-bolt; foot well behind.
 yhinge=yb+3.2+.5;zh=zb+2.0;foot=(0,d*.45,.4)
 _beam(o,"rear_support_leg",(0,yhinge,zh),foot,lw,ld,frame)
 cylinder(o,"rear_hinge_bolt",.7,lw+2.2,(0,yhinge,zh-1.0),t,24,.3).rotation_euler[1]=math.pi/2
 # Horizontal stay from the mast back face to the rear leg.
 zs=zr+5.6;tt=(zh-zs)/(zh-foot[2]);yrs=yhinge+tt*(foot[1]-yhinge)
 cube(o,"rear_brace_stay",(2.0,(yrs+1.0)-(fy(zs)-.4),2.4),(0,((yrs+1.0)+(fy(zs)-.4))/2,zs),frame,2)
 # Canvas tray: board + front lip in front of the legs, collar around the mast, wing knob behind.
 zt=h*.36;yfront=fy(zt)-ld/2
 cube(o,"canvas_rest_ledge",(w*.80,7.6,2.2),(0,yfront-3.8+.6,zt),b,2)
 cube(o,"ledge_front_lip",(w*.80,1.4,5.0),(0,yfront+.6-7.6+.7-.2,zt+1.6),b,1.5)
 cube(o,"ledge_mast_collar",(mw+2.6,ld+2.2,9),(0,fy(zt),zt-2.0),b,2)
 cylinder(o,"adjustment_knob",2.0,2.4,(0,fy(zt)+ld/2+1.1+.9,zt-2.0),t,24,.4).rotation_euler[0]=math.pi/2
 # Top canvas clamp: collar on the mast with a forward bar and down-turned lip.
 zc=h*.80;yc=fy(zc)
 cube(o,"upper_clamp_collar",(mw+2.0,ld+2.6,6),(0,yc,zc),b,2)
 cube(o,"upper_canvas_clamp",(w*.24,3.6,2.4),(0,yc-ld/2-1.3-1.6+.4,zc),b,1.5)
 cube(o,"upper_clamp_lip",(w*.24,1.2,4.4),(0,yc-ld/2-1.3-3.2+.4+.2,zc-1.4),b,1)
 cylinder(o,"clamp_knob",1.8,2.4,(0,yc+ld/2+1.3+.95,zc),t,24,.4).rotation_euler[0]=math.pi/2
 return o

def install(register):
 install_form(register,"easel","studio",studio,[68, 66, 172],'Tripod artist easel with angled uprights, adjustable canvas ledge and rear brace',role="equipment")
