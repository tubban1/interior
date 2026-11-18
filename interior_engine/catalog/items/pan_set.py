"""Saucepan pan_set/saucepan with glass lid.

2026-11-18 repair r11 (review: kinked thin handle, stub side handle, thick oversized dark lid
overhanging the pot, sage sidewall read as painted plastic, handle intersecting the lid): a real
stainless saucepan. The pot is one turned shell with a 3 mm wall, a thick encapsulated base and a
flared rolled rim (pot is offset to -X so the long handle fits the declared 42 cm width). The lid
is faintly smoked glass with a stainless rim ring seated INSIDE the pot rim (no overhang) and a
knob in the body colour on a stainless boss. One long cast handle is swept as a tapered round
bar from a riveted wall bracket, rising ~14 deg below the rim (it never crosses the lid), with a
body-colour silicone grip sleeve and a rounded end. The tiny opposite helper handle was dropped:
with the pot filling the 28 cm depth there is no room inside the 42 cm width for both.
Same params/defaults/bbox (42 x 28 x 18).
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.lamp import lathe
from interior_engine.catalog.items._decor import mesh_object,add_sweep
from interior_engine.catalog.items.tableware import clear_glass,use_material


def saucepan(p):
 o=root("pan_set_saucepan")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 R=d/2                      # rim radius (pot fills the depth)
 cx=-w/2+R                  # pot centre on X
 H=h*.64                    # rim height (11.5 at default)
 wall=.3
 # Pot: closed turned section, outside up -> rolled rim -> inside down (outward normals).
 rb=R-1.0
 prof=[(0,.3),(rb-.6,.3),(rb-.3,0),(rb,.25),(rb+.2,.8),(R-.45,2.2),(R-.4,H-.9),(R-.15,H-.3),
       (R,H),(R-.1,H+.18),(R-.3,H+.2),(R-.45,H-.1),(R-.4-wall,H-.9),(R-.45-wall,2.4),
       (rb-.1,1.25),(rb-.9,.95),(0,.95)]
 pot=lathe(o,"stainless_pot_shell",prof,"stainless",64)
 pot.location=(cx/100,0,0)
 cylinder(o,"encapsulated_base_disc",rb-1.0,.3,(cx,0,.25),"metal_dark",64,.4)
 # Lid: smoked glass dome seated in the rim, stainless rim ring, body-colour knob.
 lz=H+.05
 rr=R-.5
 ring=[(rr+.3*math.cos(a),lz+.3*math.sin(a)) for a in [-math.pi/2+2*math.pi*k/12 for k in range(13)]]
 lid_ring=lathe(o,"lid_rim_ring",ring,"stainless",64);lid_ring.location=(cx/100,0,0)
 top=h-3.2                  # glass apex under the knob
 gprof=[(0,top-.4),(rr*.45,top-.75),(rr*.75,lz+1.3),(rr,lz-.05),(rr,lz+.35),(rr*.75,lz+1.7),(rr*.45,top-.35),(0,top)]
 glass=lathe(o,"lid_glass_dome",gprof,"glass",64);glass.location=(cx/100,0,0)
 use_material(glass,clear_glass("saucepan_lid_glass_r11",color="#9DAFAA",alpha=.38,rough=.05))
 cylinder(o,"lid_knob_boss",1.5,1.0,(cx,0,top+.3),"stainless",32,.3)
 kprof=[(0,top+.6),(1.2,top+.6),(1.4,top+1.1),(2.3,h-1.4),(2.4,h-.7),(2.0,h-.12),(0,h)]
 knob=lathe(o,"lid_knob",kprof,b,48);knob.location=(cx/100,0,0)
 # Long handle: riveted bracket on the wall, tapered round cast bar, silicone grip sleeve.
 xw=cx+R-.4                 # outer wall x at handle height
 zb=H*.72
 cube(o,"handle_wall_bracket",(1.0,3.2,4.2),(xw+.3,0,zb),"stainless",.8)
 for z in (zb-.9,zb+.9):
  r=cylinder(o,"handle_rivet_%d"%int(z*10),.42,.3,(xw-wall-.12,0,z),"stainless",20,.1)
  r.rotation_euler[1]=math.pi/2
 L=w/2-xw                   # handle reach from the wall to the bbox edge
 xe=w/2
 zt=min(H+.1,zb+L*.25)
 pts=[(xw-.2,0,zb),(xw+1.2,0,zb+.15),(xw+L*.28,0,zb+(zt-zb)*.4),(xw+L*.52,0,zb+(zt-zb)*.72),
      (xw+L*.76,0,zt-.15),(xe-1.4,0,zt),(xe-.55,0,zt),(xe,0,zt)]
 rad=[.75,.85,.95,1.05,1.12,1.0,.72,.3]
 V=[];F=[];FM=[]
 add_sweep(V,F,FM,0,pts,rad,sides=24)
 mesh_object(o,"long_cast_handle",V,F,["stainless"],FM)
 grip=pts[2:6];grad=[r+.18 for r in rad[2:6]]
 V=[];F=[];FM=[]
 add_sweep(V,F,FM,0,grip,grad,sides=24)
 mesh_object(o,"silicone_grip_sleeve",V,F,[b],FM)
 return o


def install(register):
 install_form(register,"pan_set","saucepan",saucepan,[42, 28, 18],'Cookware nested saucepan and detachable lid',role='equipment')
