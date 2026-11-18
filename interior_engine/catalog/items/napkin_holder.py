"""Napkin caddy napkin_holder/box.

2026-11-18 repair r11 (review: handle bar floated across the open top touching only the inner
faces of the end panels; flat sage colour; low lip plate with a step at the base; napkins a plain
tan block): a joined wooden caddy. Two full-height end panels and two low front/back walls all
stand on the table (no step), an inset base board sits between them, and a round carry dowel
passes INTO both end panels (0.6 cm deep sockets each side). The lacquer bodies are painted wood
(a Form-local oak-grain variant tinted to the lacquer colour) so the finish reads as material.
The napkins are a stack of 13 separate soft-edged white paper napkins, alternately offset, so the
layered edges read. Same params/defaults/bbox (22 x 13 x 12).
"""
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.tableware import material_variant

PAINT={"lacquer_sage":("#93A188","#B9C4AD"),"lacquer_cream":("#E6DDCB","#F7F1E6")}


def _paint(b):
 """Painted-wood variant for lacquer bodies (grain shows through the paint); others unchanged."""
 if b not in PAINT:return b
 key="napkin_holder_painted_%s_r11"%b
 material_variant("oak",key,ramp=PAINT[b],rough=.5)
 return key


def box(p):
 o=root("napkin_holder_box")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=_paint(p["body"]),p["trim"]
 pt=1.2                     # end panel thickness
 xi=w/2-pt                  # inner face of the end panels
 for s in (-1,1):
  cube(o,"end_panel_"+str(s),(pt,d,h),(s*(w/2-pt/2),0,h/2),b,2.5)
  cube(o,"low_side_wall_"+str(s),(2*xi+.4,.9,min(4.5,h*.38)),(0,s*(d/2-.45),min(4.5,h*.38)/2),b,1.5)
 cube(o,"inset_base_board",(2*xi+.2,d-1.6,1.0),(0,0,.65),b,.8)
 # Carry dowel: ends sunk 0.6 cm into both end panels.
 dz=h-1.6
 bar=cylinder(o,"carry_dowel",.7,2*xi+1.2,(0,0,dz),t,32,.6)
 bar.rotation_euler[1]=1.5707963
 # Napkin stack: separate soft paper sheets, alternately offset, slight overlap (no gaps).
 nw,nd=2*xi-2.0,d-2.8
 z=1.13
 for j in range(13):
  ox=.18 if j%2 else -.18
  oy=.12 if j%3==0 else -.08
  cube(o,"paper_napkin_%02d"%j,(nw-(j%2)*.25,nd-(j%3)*.15,.44),(ox,oy,z+.22),"cotton_white",1.6)
  z+=.42
 return o


def install(register):
 install_form(register,"napkin_holder","box",box,[22, 13, 12],"ChatGPT-authored distinct topology for napkin_holder/box; geometry is a visual reference, not a safety-certified product",role="equipment")
