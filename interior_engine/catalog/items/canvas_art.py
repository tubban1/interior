"""Rectangular stretched painter's canvas centred in a floating shadow-gap (L-section) frame.
Back (+Y) hangs on the wall; the painting faces -Y."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def rect(p):
 o=root("canvas_art_rect");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 fw=1.8;gap=.9;LW=gap+3.2                 # frame face width, shadow gap, rear ledge width
 cw=w-2*fw-2*gap;ch=h-2*fw-2*gap;cz=h/2   # canvas: equal shadow gap on all four sides
 # floater frame = outer bars + a rear ledge the stretcher is screwed onto
 for s in (-1,1):
  cube(o,"shadow_frame_side_"+str(s),(fw,d,h),(s*(w/2-fw/2),0,cz),t,.8)
  cube(o,"shadow_frame_horizontal_"+str(s),(w-2*fw+.4,d-.2,fw-.1),(0,0,cz+s*(h/2-fw/2-.05)),t,.8)
  cube(o,"frame_ledge_side_"+str(s),(LW+.2,.8,h-2*fw+.4),(s*(w/2-fw-LW/2+.1),d/2-.5,cz),t,.5)
  cube(o,"frame_ledge_horizontal_"+str(s),(w-2*fw-2*LW+.4,.7,LW+.2),(0,d/2-.5,cz+s*(h/2-fw-LW/2+.1)),t,.5)
 yf=-d/2+.4;yb=d/2-1.5                     # canvas face sits 4 mm behind the frame face
 cube(o,"stretched_canvas_front",(cw,yb-yf,ch),(0,(yf+yb)/2,cz),"linen_oat",1.2)
 # oak stretcher: let into the canvas back, standing 6 mm proud and bearing on the frame ledge
 ys=d/2-1.6;bw=4.2
 for s in (-1,1):
  cube(o,"wooden_stretcher_vertical_"+str(s),(bw,1.6,ch-.3),(s*(cw/2-bw/2-.15),ys,cz),"oak",.8)
  cube(o,"wooden_stretcher_horizontal_"+str(s),(cw-.3-2*bw+.4,1.5,bw),(0,ys,cz+s*(ch/2-bw/2-.15)),"oak",.8)
 cube(o,"wooden_stretcher_brace",(cw-.3-2*bw+.4,1.2,3.2),(0,ys,cz),"oak",.8)
 xw=cw/2-bw/2;zw=cz+ch*.24
 line(o,"hanging_wire",[(-xw,d/2-1.2,zw),(0,d/2-1.2,zw+1.6),(xw,d/2-1.2,zw)],.8,"stainless")
 # Original geometric abstract: overlapping raised paint fields (linen-weave colours) on the canvas.
 def field(k,x0,x1,z0,z1,mat,tier):
  th=.04+.06*tier
  cube(o,"abstract_paint_stroke_%d"%k,((x1-x0)*cw,th+.05,(z1-z0)*ch),((x0+x1)/2*cw,yf-th/2+.025,cz+(z0+z1)/2*ch),mat,.4)
 field(0,-.42,.06,-.42,.02,"fabric_ink",1)
 field(1,-.10,.42,-.16,.42,"fabric_clay",2)
 field(2,.14,.30,-.44,-.06,b,3)
 field(3,.20,.34,.14,.30,"fabric_blush",3)
 for k,z in enumerate((-.31,-.27,-.23)):
  field(4+k,-.36,-.02,z-.006,z+.006,"linen_oat",2)
 th=.04+.06*3
 sun=cylinder(o,"abstract_paint_stroke_7",.19*cw,th+.05,(-.20*cw,yf-th/2+.025,cz+.20*ch),"fabric_ochre",64,.4)
 sun.rotation_euler[0]=math.pi/2
 return o
def install(register):install_form(register,"canvas_art","rect",rect,(76,5,96),"Original geometric abstract canvas with floating frame, wooden stretcher and raised paint strokes",mount="wall",role="decor")
