"""ChatGPT-authored original topology for fire_blanket/case; non-certified visual model.

2026-11-17 repair r10: rebuilt like a real rigid fire-blanket container. A moulded case with a
proud hinged front lid (piano hinge along its top edge), an instruction label with flame pictogram
and text lines on the lower front, the folded woven blanket bulging out of the open bottom, and
two dark woven pull tapes that come out of that fold and end in stiffened pull tabs."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft
from interior_engine.catalog.items._night14_contract import install_form

def case(p):
 o=root("fire_blanket_case")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 cw,cd=w*.92,d*.80;z0,z1=h*.10,h*.96;yf=-cd/2
 cube(o,"wall_mount_case",(cw,cd,z1-z0),(0,0,(z0+z1)/2),b,6)
 # Hinged lid on the upper front, standing .55 cm proud: its edge is the visible seam.
 lz0,lz1=h*.66,z1-.4
 cube(o,"front_lid",(cw-1.2,.7,lz1-lz0),(0,yf-.2,(lz0+lz1)/2),b,2.5)
 cylinder(o,"lid_piano_hinge",.4,cw-3.0,(0,yf-.35,lz1+.15),t,24,.2).rotation_euler[1]=math.pi/2
 # Lid finger pull at the lid's lower edge.
 cube(o,"lid_finger_pull",(cw*.30,1.0,.9),(0,yf-.85,lz0+.6),t,.3)
 # Instruction label on the lower front: flame pictogram and four text lines.
 lw,lh=cw*.70,(lz0-z0)*.62;lzc=z0+(lz0-z0)*.52
 cube(o,"instruction_label",(lw,.2,lh),(0,yf-.05,lzc),"book_paper",.3)
 cube(o,"flame_pictogram",(lh*.5,.1,lh*.5),(-lw/2+lh*.35,yf-.18,lzc),"berry_red",.3)
 for i in range(4):
  cube(o,"label_text_line_%d"%i,(lw*.42,.06,.32),(lw*.2,yf-.16,lzc+lh*(.27-.18*i)),"wick_black",0)
 # Folded blanket bulging from the open bottom of the case.
 soft(o,"folded_blanket",(cw-2.4,cd-1.6,2.0),(0,0,z0+.15),"linen_oat",.8)
 # Pull tapes from the fold, ending in stiffened tabs.
 for s,nm in ((-1,"left"),(1,"right")):
  x=s*w*.24
  cube(o,"pull_tape_"+nm,(2.2,.3,z0-.4),(x,-cd*.22,z0/2+.2+.3),"woven_binding_ink",.3)
  cube(o,"pull_tab_"+nm,(2.8,.7,1.6),(x,-cd*.22,1.2),"rubber_black",.8)
 return o

def install(register):
 install_form(register,"fire_blanket","case",case,[25, 8, 32],'Wall-mounted fire blanket protective case with pull tabs; prop only',role='equipment')
