"""Fixed pet ramp pet_ramp/fixed.

2026-11-18 repair r11 (review: broken geometry, deck and platform disconnected and tilted at odd
angles, diagonal rails crossing through and sticking out, floating cleats, legs not meeting the
ramp): rebuilt as one joined wooden ramp. The deck is a single bent board (prism) running from
the floor at the front (-Y) up a ~24 deg slope into a level landing at full height at the back;
a sisal tread covers it and wooden cleats lie ON the tread at the slope angle. Two solid side
stringers (their top edge follows the deck underside, sunk 3 mm into it), a back panel and a mid
cross brace carry the deck to the floor. Lacquer bodies are painted wood (Form-local oak-grain
variant tinted to the lacquer colour). Same params/defaults/bbox (44 x 102 x 42).
"""
import math
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items.tableware import material_variant

PAINT={"lacquer_sage":("#93A188","#B9C4AD"),"lacquer_cream":("#E6DDCB","#F7F1E6")}


def _paint(b):
 if b not in PAINT:return b
 key="pet_ramp_painted_%s_r11"%b
 material_variant("oak",key,ramp=PAINT[b],rough=.5)
 return key


def _prism(o,part,pts,caps,x0,x1,mat,bevel_mm=1.5):
 """Extrude a counter-clockwise (y,z) outline from x0 to x1. caps: index tuples (ccw) that tile
 the outline (convex pieces). Outward normals."""
 n=len(pts)
 V=[(x0,y,z) for y,z in pts]+[(x1,y,z) for y,z in pts]
 F=[]
 for c in caps:
  F.append(tuple(n+i for i in c))            # +X cap
  F.append(tuple(reversed(c)))               # -X cap
 for i in range(n):
  j=(i+1)%n
  F.append((i,j,n+j,n+i))
 return mesh_object(o,part,V,F,[mat],smooth=False,bevel_mm=bevel_mm)


def fixed(p):
 o=root("pet_ramp_fixed")
 w,d,h=p["width"],p["depth"],p["height"]
 b=_paint(p["body"])
 tread="jute_rug"
 cleat="walnut" if p["body"]=="oak" else "oak"
 yf,yb=-d/2,d/2
 bt,tt=1.8,.6                 # board / tread thickness
 zl=h-tt-bt                   # landing underside
 ylan=yb-max(12.0,d*.147)     # start of the level landing
 m=zl/(ylan-yf)               # slope (rise / run) of the deck underside
 th=math.atan(m)
 # Deck: bent board, bottom line from (yf,0) to (ylan,zl), top offset vertically by bt.
 deck=[(yf,0),(ylan,zl),(yb,zl),(yb,zl+bt),(ylan,zl+bt),(yf,bt)]
 _prism(o,"deck_board",deck,[(0,1,4,5),(1,2,3,4)],-w/2,w/2,b,1.5)
 # Sisal tread on top of the deck.
 z2=zl+bt
 tr=[(yf,bt-.02),(ylan,z2-.02),(yb,z2-.02),(yb,h),(ylan,h),(yf,bt+tt)]
 _prism(o,"sisal_tread",tr,[(0,1,4,5),(1,2,3,4)],-w/2+1.0,w/2-1.0,tread,1.0)
 # Side stringers under the deck (top edge 3 mm into the deck), inset 0.3 cm from the deck edge.
 y0=yf+1.5;sx0,sx1=w/2-2.1,w/2-.3
 st=[(y0,0),(yb-.2,0),(yb-.2,zl+.3),(ylan,zl+.3),(y0,m*(y0-yf)+.3)]
 for s in (-1,1):
  a,c=(sx0,sx1) if s>0 else (-sx1,-sx0)
  _prism(o,"side_stringer_%d"%s,st,[(0,1,2,3,4)],a,c,b,1.5)
 # Back panel and mid cross brace between the stringers.
 cube(o,"back_panel",(2*sx0+.3,1.7,zl+.3),(0,yb-.4-.85,(zl+.3)/2),b,1.5)
 yc=(yf+ylan)/2
 zc=m*(yc-.9-yf)+.25
 cube(o,"mid_cross_brace",(2*sx0+.3,1.8,zc),(0,yc,zc/2),b,1.5)
 # Wooden cleats lying on the tread at the slope angle (sunk 1 mm).
 s_,c_=math.sin(th),math.cos(th)
 n=max(3,int((ylan-yf-14)/13)+1)
 for j in range(n):
  y=yf+10+j*((ylan-yf-18)/max(1,n-1))
  zt=m*(y-yf)+bt+tt
  ob=cube(o,"traction_cleat_%d"%j,(w-6,2.0,.9),(0,y-s_*.35,zt+c_*.35),cleat,1.5)
  ob.rotation_euler[0]=th
 return o


def install(register):
 install_form(register,"pet_ramp","fixed",fixed,[44, 102, 42],"ChatGPT-authored distinct topology for pet_ramp/fixed; geometry is a visual reference, not a safety-certified product",role="equipment")
