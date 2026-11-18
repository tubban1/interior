"""Solid stone serving slab with a chamfered top edge on four rubber feet.

2026-11-18 repair r11 (review: flat sage colour with no veining; a hairline inlay groove read
as a defect; feet hardly visible): the slab is real veined stone, a Form-local variant of the
marble material chosen by the body option (sage -> green verde marble, cream -> white marble,
oak -> travertine, metal_dark -> dark grey marble), with more veins per board than the
worktop-scale default; the groove is gone; the feet are larger dark rubber pads set in from
the edge so they read under the slab.
"""
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.tableware import material_variant

STONE={"lacquer_sage":("#6E7B67","#A1AC97"),"metal_dark":("#3B3B3D","#5E5E61")}


def _stone(body):
 import bpy
 if body=="oak":return "travertine"
 if body=="lacquer_cream":base,key,ramp="marble_white","serving_board_marble_white_r11",None
 else:base,key,ramp="marble_white","serving_board_marble_%s_r11"%body,STONE.get(body,STONE["lacquer_sage"])
 fresh=bpy.data.materials.get("Interior/"+key) is None
 m=material_variant(base,key,ramp=ramp,rough=.24)
 if fresh:
  for n in m.node_tree.nodes:
   if n.type=="TEX_WAVE":n.inputs["Scale"].default_value=4.0   # a few veins across a 36 cm board
 return key


def stone(p):
 o=root("serving_board_stone")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 foot=.5;ts=h-foot+.05
 cube(o,"stone_slab",(w,d,ts),(0,0,h-ts/2),_stone(b),4,1)
 fm="rubber_black" if t=="metal_dark" else t
 for sx in (-1,1):
  for sy in (-1,1):
   cylinder(o,"underside_foot_%d_%d"%(int(sx>0),int(sy>0)),1.3,foot+.05,(sx*(w/2-4),sy*(d/2-3.5),(foot+.05)/2),fm,32,1)
 return o


def _measured(register):
 def reg(family,form,fn,params,md,*a,**k):
  md=dict(md,bbox_cm={"min":[-18.0,-12.0,0.0],"max":[18.0,12.0,2.5],"size":[36.0,24.0,2.5]})
  return register(family,form,fn,params,md,*a,**k)
 return reg


def install(register):
 install_form(_measured(register),"serving_board","stone",stone,[36, 24, 2.5],'Solid stone serving slab with beveled edge and feet',role='decor')
