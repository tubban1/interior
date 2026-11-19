"""Ceiling-hung garage storage rack. The Form hangs below its origin (ceiling plane z=0,
max z = 0) so the QA rig sees the loaded underside from below.

Six ceiling brackets carry telescoping square posts (outer sleeve + inner tube + locking pin)
down to a steel tray: front/rear/side channel members that rise 6 cm above the deck as lips,
`crossbars` structural cross-members under the deck, and a deck of wide planks. The long sides
are braced by diagonal flat bars between the corner and middle posts.

2026-11-18 repair r11 (review: flimsy lattice of thin slats with no solid base or lips; posts
only at the end frames, no bracing on the long sides - "two goalposts"; flat dark metal and
grain-less beige slats): solid plank deck inside a lipped steel tray, six posts with long-side
diagonal bracing, a sheen steel finish (Form-local variant) and wide boards whose oak grain runs
along their length.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items.tableware import material_variant


def ceiling(p):
 # 2026-11-19 repair r13 (review: one long edge of the deck showed a strip of bare rail; deck
 # read as short pale tiles with joints; heavy black garage fascia): the deck is now ONE solid
 # board panel whose edges run 1 mm into all four tray members (no strip, no joints, grain along
 # the span); the tray fascia is 3 cm lower (lip 3 cm above the deck instead of 6) in a softer
 # satin graphite; the six hangers no longer pass through the deck: slimmer telescoping posts sit
 # on the front / rear members, flush inside their outer faces, with the ceiling brackets, pins
 # and side braces kept inside the declared footprint. Bbox unchanged.
 o=root("storage_loft_ceiling");w=p["width"];d=p["depth"];drop=p["drop"];m=p["metal"];n=p["crossbars"]
 if m=="metal_dark":m=material_variant("metal_dark","storage_loft_steel_r13",color="#63666A",rough=.32).name[len("Interior/"):]
 deck=p["shelves"]
 if deck=="metal_dark":deck=material_variant("metal_dark","storage_loft_deck_steel_r11",color="#4E5154",rough=.38).name[len("Interior/"):]
 hx,hy=w/2,d/2
 zt=-drop;zb=zt-5.0;zl=zt+3.0           # deck top, frame bottom, lip top
 lt=1.5                                  # member / lip thickness
 # ---- tray: front/rear members full width, side members tucked between them
 for y,side in ((-hy+lt/2,"front"),(hy-lt/2,"rear")):
  cube(o,"lower_perimeter_"+side,(w,lt,zl-zb),(0,y,(zb+zl)/2),m,3)
 for x,side in ((-hx+lt/2,"left"),(hx-lt/2,"right")):
  cube(o,"lower_perimeter_"+side,(lt,d-2*lt+.2,zl-zb-.2),(x,0,(zb+zl)/2),m,3)
 # ---- structural cross-members under the deck (ends run into the front/rear members)
 for j in range(n):
  x=-hx+6+(w-12)*j/(n-1)
  cube(o,"open_floor_crossbar_%02d"%j,(3.0,d-2*lt+.4,3.0),(x,0,zt-1.8-1.4),m,2)
 # ---- one solid deck panel, edges tucked 1 mm into the four members
 cube(o,"deck_panel",(w-2*lt+.2,d-2*lt+.2,1.8),(0,0,zt-.9),deck,2)
 # ---- six telescoping hangers standing on the front / rear members
 pw=2.6;sw=3.3;yp=hy-1.75              # post width, sleeve width, post centre line
 posts=[(x,s) for x in (-hx+5,0.0,hx-5) for s in (-1,1)]
 for i,(x,s) in enumerate(posts):
  y=s*yp
  cube(o,"ceiling_bracket_%d"%i,(10,4.4,.8),(x,s*(hy-2.3),-.4),m,2)
  cube(o,"hanger_sleeve_%d"%i,(sw,sw,26),(x,y,-.5-13),m,2.5)
  cube(o,"hanger_post_%d"%i,(pw,pw,-20-(zt+.5)),(x,y,(-20+zt+.5)/2),m,2)
  c=cylinder(o,"locking_pin_%d"%i,.45,4.0,(x,s*(yp-.6),-24.0),"stainless",16,1);c.rotation_euler[0]=math.pi/2
 # ---- diagonal braces on both long sides (inside face of the posts)
 zlo,zhi=zl+2.0,-22.0                  # lower ends on the posts above the lip, upper ends on the sleeves
 for s,side in ((-1,"front"),(1,"rear")):
  yb=s*(yp-pw/2-.2)
  for x1,z1,x2,z2,bay in ((-hx+5,zlo,0.0,zhi,"left"),(0.0,zhi,hx-5,zlo,"right")):
   L=math.hypot(x2-x1,z2-z1)
   br=cube(o,"side_brace_%s_%s"%(side,bay),(L,.5,3.0),((x1+x2)/2,yb,(z1+z2)/2),m,1.5)
   br.rotation_euler[1]=-math.atan2(z2-z1,x2-x1)
 set_dynamic(o,support_surfaces=[{"name":"overhead_storage","kind":"shelf","surface_height_cm":zt,"size_cm":[w-2*lt,d-2*lt],"center_cm":[0,0,zt],"max_load_kg":0}],component_rules={"fixed_parts":["lower_perimeter_front","lower_perimeter_rear"],"repeat_modules":["open_floor_crossbar_%02d"%j for j in range(n)],"material_slots":{"hangers":"metal","shelf_slats":"metal_or_wood"},"anchor_rules":{"ceiling_support_engineering_required":True,"load_rating_unverified":True}})
 return o
def install(register):
 p={"width":number("width",190,150,240,"Overhead garage platform span"),"depth":number("depth",75,65,100,"Overhead rack platform depth"),"drop":number("drop",60,40,85,"Drop below ceiling mounting rails"),"crossbars":{"type":"integer","default":9,"minimum":7,"maximum":14,"description":"Actual slatted structural crossbars","unit":"count"},"metal":choice("metal_dark",("metal_dark","stainless"),"Hanging side rails"),"shelves":choice("oak",("oak","metal_dark"),"Open storage slats")}
 # Hangs below the ceiling plane (z=0); tray bottom at -(drop+5). Defaults: 190 x 75 x 65.
 md={"bbox_cm":{"min":[-95,-37.5,-65],"max":[95,37.5,0],"size":[190,75,65]},"mount":"ceiling","role":"storage","clearance_cm":{"below":60},"support_surfaces":[],"description":"Garage overhead rack with four ceiling hangers, perimeter frame and actual open mesh-like slats. No verified overhead loading."}
 register("storage_loft","ceiling",ceiling,p,md,[{"relation":"ceiling","description":"Structural engineer approval and positive ceiling joist anchoring mandatory for any real installation."}],catalog_label_params=["width","drop","crossbars"])
