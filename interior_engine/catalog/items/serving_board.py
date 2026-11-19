"""Solid stone serving slab with a chamfered top edge on four rubber feet.

2026-11-18 repair r11 (review: flat sage colour with no veining; a hairline inlay groove read
as a defect; feet hardly visible): the slab is real veined stone, a Form-local variant of the
marble material chosen by the body option (sage -> green verde marble, cream -> white marble,
oak -> travertine, metal_dark -> dark grey marble), with more veins per board than the
worktop-scale default; the groove is gone; the feet are larger dark rubber pads set in from
the edge so they read under the slab.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.tableware import material_variant

# 2026-11-19 r13 (review: the marble veins baked soft, smudged and doubled, and broke at the
# bevel; a bare tile with invisible feet): the slab is now a fine-grained polished granite
# (crisp ~1 mm crystal speckle, no directional veins, so the baked tile has no ghosting and
# the edges continue the top), with two brushed brass bar handles on the short ends and
# taller rubber feet. Same 36 x 24 x 2.5 cm envelope.
GRANITE={"lacquer_sage":("#46503F","#AEB8A3","#7C8771"),"lacquer_cream":("#8C857A","#E9E4DA","#C3BCB0"),
         "metal_dark":("#1E1F21","#77787B","#45464A"),"oak":("#6E5A45","#D8C7AE","#A8927A")}


def _stone(body):
 import bpy
 dark,light,_=GRANITE.get(body,GRANITE["lacquer_sage"])
 key="serving_board_granite_%s_r13"%body
 fresh=bpy.data.materials.get("Interior/"+key) is None
 m=material_variant("stone_light",key,ramp=(dark,light),rough=.18,noise_scale=900,noise_detail=6,
                    bump_strength=.04,bump_distance=.00002)
 if fresh:
  for n in m.node_tree.nodes:
   if n.type=="VALTORGB":
    # crisp crystals: a narrow transition instead of a soft cloud
    n.color_ramp.elements[0].position=.47;n.color_ramp.elements[1].position=.55
 return key


def _handle(o,part,s,y,zc,mat):
 """Brass bar handle on a short end: two short posts out of the end face and a grip bar."""
 xe=s*16.0;xo=s*17.6;r=.58          # r: corner bend radius / 1.5
 pts=[(xe,-y,zc),(xo-s*r*1.5,-y,zc)]
 for k in range(1,6):
  a=math.pi/2*k/6
  pts.append((xo-s*r*1.5+s*r*1.5*math.sin(a),-y+r*1.5*(1-math.cos(a)),zc))
 pts.append((xo,-y+r*1.5,zc));pts.append((xo,y-r*1.5,zc))
 for k in range(1,6):
  a=math.pi/2*k/6
  pts.append((xo-s*r*1.5*(1-math.cos(a)),y-r*1.5+r*1.5*math.sin(a),zc))
 pts.append((xo-s*r*1.5,y,zc));pts.append((xe,y,zc))
 line(o,part,pts,4,mat)
 for yy in (-y,y):
  rose=cylinder(o,part+"_rose_%d"%(yy>0),.6,.3,(s*16.3,yy,zc),mat,24,.5)
  rose.rotation_euler[1]=math.pi/2


def stone(p):
 o=root("serving_board_stone")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 foot=.7;ts=h-foot+.05
 L=min(w,36.0)-3.6           # slab length; the brass handles fill the remaining ends
 cube(o,"stone_slab",(L,d,ts),(0,0,h-ts/2),_stone(b),4,1)
 hm="brass" if t!="metal_dark" else "metal_dark"
 for s in (-1,1):
  _handle(o,"end_handle_%d"%(s>0),s,4.5,h-ts/2,hm)
 fm="rubber_black"
 for sx in (-1,1):
  for sy in (-1,1):
   cylinder(o,"underside_foot_%d_%d"%(int(sx>0),int(sy>0)),1.5,foot+.05,(sx*(L/2-3.5),sy*(d/2-3.2),(foot+.05)/2),fm,32,1.5)
 return o


def _measured(register):
 def reg(family,form,fn,params,md,*a,**k):
  md=dict(md,bbox_cm={"min":[-18.0,-12.0,0.0],"max":[18.0,12.0,2.5],"size":[36.0,24.0,2.5]})
  return register(family,form,fn,params,md,*a,**k)
 return reg


def install(register):
 install_form(_measured(register),"serving_board","stone",stone,[36, 24, 2.5],'Solid stone serving slab with beveled edge and feet',role='decor')
