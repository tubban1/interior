"""ChatGPT-authored original topology for fence_gate_latch/manual; non-certified visual model.

Round-18 repair: a slim metal barrel-bolt gate latch shown mounted across the gap between a
painted gate stile and a painted fence post (both in the `body` finish), so the hardware reads
as real outdoor hardware and the item stands on the ground. Front face is -Y.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._night14_contract import install_form

def _strap(o,name,x,zc,y_back,y_front,r,wide,mat):
    """U-shaped guide/keeper strap wrapped around a bolt of radius r centred at (y,zc)."""
    t=.3
    span=y_back-(y_front-t)
    yc=(y_back+y_front-t)/2
    for s,tag in ((1,"top"),(-1,"bottom")):
        cube(o,"%s_%s"%(name,tag),(wide,span,t),(x,yc,zc+s*(r+t/2)),mat,.6)
    cube(o,"%s_front"%name,(wide,t,2*r+2*t),(x,y_front-t/2,zc),mat,.6)

def _screw(o,name,x,y_face,z,mat):
    s=cylinder(o,name,.34,.26,(x,y_face-.08,z),mat,20,.4)
    s.rotation_euler[0]=math.pi/2
    return s

def manual(p):
 o=root("fence_gate_latch_manual")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 sx,sy,sz=w/18.,d/9.,h/12.

 # Painted timber: gate stile (left) and fence post (right), standing on the ground.
 gap=1.2*sx
 tw=w/2-gap
 face_y=-d/2+3.5*sy                       # front face of the timber
 zb=h*.55                                  # bolt height
 # Fence post: one solid timber with softened arrises.
 cube(o,"fence_post",(tw,d/2-face_y,h),((gap+tw/2),(face_y+d/2)/2,h/2),b,4)
 # Gate leaf: three vertical boards with small shadow gaps, fixed to a rail behind them.
 bgap=.2*sx
 bw=(tw-2*bgap)/3
 bd=2.4*sy
 for i in range(3):
  x0=-w/2+i*(bw+bgap)
  cube(o,"gate_board_%d"%i,(bw,bd,h),(x0+bw/2,face_y+bd/2,h/2),b,2)
 rail_y0=face_y+bd-.05
 rail_y1=d/2-.3*sy
 cube(o,"gate_rail",(tw-.4*sx,rail_y1-rail_y0,4.0*sz),(-(gap+tw/2),(rail_y0+rail_y1)/2,zb),b,3)
 r=.55*min(sx,sz)                          # bolt radius
 pl_t=.35                                  # metal plate thickness
 pl_y=face_y-pl_t/2+.1                     # plate sinks 1 mm into the timber
 pl_front=pl_y-pl_t/2
 by=pl_front-r-.12                         # bolt axis, just proud of the plate

 # Bolt body backplate on the gate stile.
 bp_x0,bp_x1=-w/2+1.0*sx,-gap-.4*sx
 bp_h=4.2*sz
 cube(o,"bolt_backplate",(bp_x1-bp_x0,pl_t,bp_h),((bp_x0+bp_x1)/2,pl_y,zb),t,.8)
 g1,g2=bp_x0+1.0*sx,bp_x1-1.0*sx
 for i,gx in enumerate((g1,g2)):
  _strap(o,"bolt_guide_%d"%i,gx,zb,pl_front+.08,by-r,r,1.0*sx,t)

 # Keeper (catch) plate with its strap on the fence post.
 kp_x0,kp_x1=gap+.6*sx,gap+5.0*sx
 kp_h=3.6*sz
 cube(o,"keeper_plate",(kp_x1-kp_x0,pl_t,kp_h),((kp_x0+kp_x1)/2,pl_y,zb),t,.8)
 kx=(kp_x0+kp_x1)/2
 _strap(o,"keeper_catch",kx,zb,pl_front+.08,by-r,r,1.5*sx,t)

 # Sliding bolt: runs from the first guide across the gap into the keeper (shut position).
 bx0,bx1=g1-.9*sx,kx+1.3*sx
 bolt=cylinder(o,"sliding_horizontal_bolt",r,bx1-bx0,((bx0+bx1)/2,by,zb),t,32,1.2)
 bolt.rotation_euler[1]=math.pi/2

 # Handle: stem welded to the bolt between the guides, ending in a round knob at the front.
 hx=(g1+g2)/2
 knob_t=.55
 stem_y0,stem_y1=by,-d/2+knob_t-.05
 stem=cylinder(o,"handle_stem",.32*min(sx,sz),stem_y0-stem_y1,(hx,(stem_y0+stem_y1)/2,zb),t,20,.6)
 stem.rotation_euler[0]=math.pi/2
 knob=cylinder(o,"handle_knob",.75*min(sx,sz),knob_t,(hx,-d/2+knob_t/2,zb),t,32,1.5)
 knob.rotation_euler[0]=math.pi/2

 # Screws through the plates into the timber.
 for i,x in enumerate((bp_x0+.6*sx,hx,bp_x1-.6*sx)):
  for j,s in enumerate((1,-1)):
   _screw(o,"backplate_screw_%d_%d"%(i,j),x,pl_front,zb+s*(bp_h/2-.6*sz),t)
 for i,x in enumerate((kp_x0+.55*sx,kp_x1-.55*sx)):
  for j,s in enumerate((1,-1)):
   _screw(o,"keeper_screw_%d_%d"%(i,j),x,pl_front,zb+s*(kp_h/2-.55*sz),t)

 return o

def install(register):
 install_form(register,"fence_gate_latch","manual",manual,[18, 9, 12],'Manual gate latch with keeper, striker and bolt',role='equipment')
