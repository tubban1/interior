"""ChatGPT-authored original topology for fence_gate_latch/manual; non-certified visual model.

Round-19 repair: a real barrel-bolt latch (backplate with a rolled barrel split by the
handle slot, sliding bolt, round-tube keeper) shown across the meeting edges of a slatted
double gate. Each leaf is three horizontal oak slats screwed to a vertical steel/timber
stile behind them (stile finish = `body`), so the context reads as real gate timber with
grain rather than painted blocks, and stays thin. Front face is -Y.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._night14_contract import install_form

def _screw(o,name,x,y_face,z,mat,rad=.3):
    s=cylinder(o,name,rad,.24,(x,y_face-.08,z),mat,20,.4)
    s.rotation_euler[0]=math.pi/2
    return s

def _xcyl(o,name,r,x0,x1,y,z,mat,verts=32,bev=1.0):
    c=cylinder(o,name,r,x1-x0,((x0+x1)/2,y,z),mat,verts,bev)
    c.rotation_euler[1]=math.pi/2
    return c

def manual(p):
 o=root("fence_gate_latch_manual")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 sx,sy,sz=w/18.,d/9.,h/12.
 wood="walnut" if b=="oak" else "oak"     # slat timber; an oak stile gets darker slats

 # --- Gate context: two leaves meeting at x=0 -------------------------------------------
 gap=1.2*sx                                # meeting gap between the two leaves
 face_y=-d/2+3.5*sy                        # front face of the slats
 sd=1.8*sy                                 # slat thickness
 sg=.45*sz                                 # shadow gap between slats
 sh=(h-2*sg)/3                             # slat height
 for side,sgn in (("left",-1),("right",1)):
  xa,xb=sgn*gap/2,sgn*w/2
  x0,x1=min(xa,xb),max(xa,xb)
  for i in range(3):
   z0=i*(sh+sg)
   cube(o,"%s_slat_%d"%(side,i),(x1-x0,sd,sh),((x0+x1)/2,face_y+sd/2,z0+sh/2),wood,1.0)
  # vertical stile behind the slats at the closing edge; spans all three slats, stands on ground
  st_w=2.0*sx
  sa=sgn*(gap/2+.3*sx)
  sb=sa+sgn*st_w
  sy0=face_y+sd-.05                         # 0.5 mm into the slat backs (screwed joint)
  cube(o,"%s_stile"%side,(st_w,d/2-sy0,h),((sa+sb)/2,(sy0+d/2)/2,h/2),b,1.5)
  # slat-to-stile screws visible from the back are hidden; front screws show the fixing
  for i in range(3):
   z0=i*(sh+sg)
   if i==1: continue                        # middle slat carries the latch plate
   _screw(o,"%s_slat_screw_%d"%(side,i),(sa+sb)/2,face_y,z0+sh/2,t,.22)

 # --- Barrel bolt --------------------------------------------------------------------------
 zb=h/2                                    # centre of the middle slat
 r=.5*min(sx,sz)                           # bolt radius
 R=r+.25                                   # barrel / keeper tube outer radius
 pl_t=.3
 pl_y=face_y-pl_t/2+.05                    # plate sinks 0.5 mm into the slat
 pl_front=pl_y-pl_t/2
 by=pl_front-R+.12                         # barrel axis: tube sits slightly into the plate

 bp_x0,bp_x1=-w/2+1.0*sx,-gap/2-.5*sx
 bp_h=2.8*sz
 cube(o,"bolt_backplate",(bp_x1-bp_x0,pl_t,bp_h),((bp_x0+bp_x1)/2,pl_y,zb),t,.8)
 hx=bp_x0+.62*(bp_x1-bp_x0)                # handle position (shut: near the keeper end)
 slot=.6*sx
 _xcyl(o,"bolt_barrel_rear",R,bp_x0+.3*sx,hx-slot,by,zb,t,32,1.2)
 _xcyl(o,"bolt_barrel_front",R,hx+slot,bp_x1-.15*sx,by,zb,t,32,1.2)

 # Keeper: small plate with a short round tube on the other leaf, coaxial with the bolt.
 kp_x0,kp_x1=gap/2+.5*sx,gap/2+3.6*sx
 kp_h=2.4*sz
 cube(o,"keeper_plate",(kp_x1-kp_x0,pl_t,kp_h),((kp_x0+kp_x1)/2,pl_y,zb),t,.8)
 kt_x0,kt_x1=kp_x0+.2*sx,kp_x0+1.9*sx
 _xcyl(o,"keeper_tube",R,kt_x0,kt_x1,by,zb,t,32,1.2)

 # Sliding bolt: starts inside the rear barrel, crosses the gap, ends inside the keeper tube.
 _xcyl(o,"sliding_horizontal_bolt",r,bp_x0+.6*sx,kt_x1-.4*sx,by,zb,t,32,1.0)

 # Handle: stem out of the slot, round knob at the front.
 knob_t=.55
 stem_y0,stem_y1=by,-d/2+knob_t-.05
 stem=cylinder(o,"handle_stem",.3*min(sx,sz),stem_y0-stem_y1,(hx,(stem_y0+stem_y1)/2,zb),t,20,.6)
 stem.rotation_euler[0]=math.pi/2
 knob=cylinder(o,"handle_knob",.75*min(sx,sz),knob_t,(hx,-d/2+knob_t/2,zb),t,32,1.5)
 knob.rotation_euler[0]=math.pi/2

 # Screws through the plates (above and below the barrel), into the slat.
 sz_off=bp_h/2-.42*sz
 for i,x in enumerate((bp_x0+.45*sx,hx,bp_x1-.4*sx)):
  for j,s in enumerate((1,-1)):
   _screw(o,"backplate_screw_%d_%d"%(i,j),x,pl_front,zb+s*sz_off,t,.24)
 for j,s in enumerate((1,-1)):
  _screw(o,"keeper_screw_%d"%j,kp_x1-.55*sx,pl_front,zb+s*(kp_h/2-.5*sz),t,.24)

 return o

def install(register):
 install_form(register,"fence_gate_latch","manual",manual,[18, 9, 12],'Manual gate latch with keeper, striker and bolt',role='equipment')
