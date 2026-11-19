"""Distinct ChatGPT-authored parametric outdoor_climbing_frame/metal Form."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

# 2026-11-19 Claude r18 repair (reviewer: floating ladder stubs, braces ending in mid-air, no
# platform/play surface, hairline splayed posts with offset duplicate segments, flat placeholder
# colours, bbox 223x115x192 vs declared 250x140x205). Rebuilt as a real two-bay play frame:
# six plumb 4.8 cm powder-coated steel posts on square base plates, a perimeter top rail, an
# oak-decked platform bay with HDPE guard panels and handrails, a stile ladder up to the deck,
# a monkey-bar run across the second bay and knee braces whose ends sit on post/rail centrelines.
# Base plates and post caps place the evaluated bbox exactly on the declared w x d x h.

def metal(p):
 o=root("outdoor_climbing_frame_metal")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 xp=w/2-5;yp=d/2-5                    # post centrelines (5 cm in from the plate edge)
 xm=-xp+2*xp*.40                      # middle post pair: platform bay | monkey-bar bay
 zt=h-4                               # top rail centreline
 zp=round(h*.46,1)                    # platform deck top
 R=24;RR=21;RG=16                     # tube radii in mm: posts, rails, rungs
 # Posts, base plates, caps.
 for i,x in enumerate((-xp,xm,xp)):
  for j,y in enumerate((-yp,yp)):
   n="%d_%d"%(i,j)
   line(o,"post_"+n,[(x,y,1.0),(x,y,h-1.5)],R,t)
   cube(o,"base_plate_"+n,(10,10,1.2),(x,y,.6),t,1.5)
   cylinder(o,"post_cap_"+n,2.8,2.0,(x,y,h-1.0),"rubber_black",24,.6)
 # Perimeter top rails and end/middle top cross rails.
 for j,y in enumerate((-yp,yp)):
  line(o,"top_rail_long_%d"%j,[(-xp,y,zt),(xp,y,zt)],RR,t)
 for i,x in enumerate((-xp,xm,xp)):
  line(o,"top_rail_cross_%d"%i,[(x,-yp,zt),(x,yp,zt)],RR,t)
 # Monkey bars across the second bay, ends buried in the long top rails.
 L=xp-xm;n=max(3,int(round(L/30))-1)
 for k in range(n):
  x=xm+L*(k+1)/(n+1)
  line(o,"monkey_bar_%d"%k,[(x,-yp,zt),(x,yp,zt)],RG,"metal_light")
 # Knee braces at every post/top-rail junction along the long sides (ends on centrelines).
 kb=min(30,L*.3)
 for j,y in enumerate((-yp,yp)):
  line(o,"knee_brace_l_%d"%j,[(-xp,y,zt-kb),(-xp+kb,y,zt)],RG,t)
  line(o,"knee_brace_r_%d"%j,[(xp,y,zt-kb),(xp-kb,y,zt)],RG,t)
  line(o,"knee_brace_ml_%d"%j,[(xm,y,zt-kb),(xm-kb,y,zt)],RG,t)
  line(o,"knee_brace_mr_%d"%j,[(xm,y,zt-kb),(xm+kb,y,zt)],RG,t)
 # Low end stretcher and X brace on the monkey-bar end frame.
 zl=28
 line(o,"end_stretcher_low",[(xp,-yp,zl),(xp,yp,zl)],RR,t)
 line(o,"end_brace_a",[(xp,-yp,zl),(xp,yp,zt-kb)],RG,t)
 line(o,"end_brace_b",[(xp,yp,zl),(xp,-yp,zt-kb)],RG,t)
 # Platform frame: deck bearers on post centrelines just under the boards.
 zb=zp-4.6
 for j,y in enumerate((-yp,yp)):
  line(o,"deck_bearer_long_%d"%j,[(-xp,y,zb),(xm,y,zb)],RR,t)
 for i,x in enumerate((-xp,xm)):
  line(o,"deck_bearer_cross_%d"%i,[(x,-yp,zb),(x,yp,zb)],RR,t)
 line(o,"deck_joist_mid",[((-xp+xm)/2,-yp,zb),((-xp+xm)/2,yp,zb)],RG,t)
 # Oak deck boards, running along x, sitting on the bearers (1 cm gaps).
 nb=9;gap=1.0;bw=(2*yp-(nb-1)*gap)/nb
 for k in range(nb):
  y=-yp+bw/2+k*(bw+gap)
  cube(o,"deck_board_%d"%k,(xm+xp,bw,2.8),((xm-xp)/2,y,zp-1.4),"oak",2)
 # HDPE guard panels (body colour) and steel handrails on both long sides of the platform.
 zh=zp+58
 for j,y in enumerate((-yp,yp)):
  cube(o,"guard_panel_%d"%j,(xm+xp-5.6,1.8,46),((xm-xp)/2,y,zp+17),b,4)
  line(o,"handrail_%d"%j,[(-xp,y,zh),(xm,y,zh)],RR,t)
 # Ladder on the platform end: two stiles from the ground to handrail height, rungs below the
 # deck, end guard rails from the corner posts to the stiles leaving a 44 cm entry.
 sy=22
 for j,y in enumerate((-sy,sy)):
  line(o,"ladder_stile_%d"%j,[(-xp,y,1.0),(-xp,y,zh)],RR,t)
  cube(o,"ladder_foot_%d"%j,(8,8,1.2),(-xp,y,.6),t,1.5)
  line(o,"end_guard_rail_%d"%j,[(-xp,(-yp if j==0 else yp),zh),(-xp,y,zh)],RR,t)
 rz=[zb-k*(zb-14)/3 for k in range(1,4)]
 for k,z in enumerate(rz):
  line(o,"ladder_rung_%d"%k,[(-xp,-sy,z),(-xp,sy,z)],RG,"metal_light")
 return o

def install(register):
 install_form(register,"outdoor_climbing_frame","metal",metal,[250, 140, 205],"Distinct original geometry for outdoor_climbing_frame metal",role="equipment")
