"""Woven rectangular placemat: close-packed twisted seagrass/paper-rope weft rods laid across a
thin woven base, finished all round with a contrasting sewn fabric binding.

2026-11-18 repair r11 (review: smooth flat sage plane, hairline grooves read as scratches, the
inset border was almost invisible): the field is now real relief (40 rounded weft rods side by
side) in a Form-local woven-fibre material (jute_rug graph, recoloured per body choice, with a
fine ~4 mm twist pitch); the edge is a raised, clearly contrasting fabric binding.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.tableware import material_variant

FIBRE={"lacquer_sage":("#7C886D","#A7B193"),"lacquer_cream":("#B9A47C","#DCCBA4"),
       "oak":("#9C7B4E","#C8A877"),"metal_dark":("#3F3E3B","#5D5B56")}
BINDING={"metal_dark":"woven_binding_ink","brass":"fabric_ochre","oak":"linen_oat"}


def _fibre(body):
 import bpy
 key="placemat_weave_%s_r11"%body
 fresh=bpy.data.materials.get("Interior/"+key) is None
 m=material_variant("jute_rug",key,ramp=FIBRE.get(body,FIBRE["lacquer_sage"]))
 if fresh:
  # finer twist along the rods (X) and tighter cross rows than a floor rug
  for n in m.node_tree.nodes:
   if n.type=="TEX_WAVE":
    n.inputs["Scale"].default_value=240.0 if n.bands_direction=="X" else 150.0
 return key


def rect(p):
 o=root("placemat_rect")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 fib=_fibre(b);bind=BINDING.get(t,"woven_binding_ink")
 bw=1.8;bh=.8*h
 # thin woven base under the rods
 cube(o,"woven_main_panel",(w-2.0,d-2.0,.3*h),(0,0,.2*h),fib,.6)
 # close-packed weft rods; ends tuck into the binding
 span=d-2*bw;n=max(8,int(span/.76));pitch=span/n;r=.3*h
 for j in range(n):
  y=-span/2+pitch*(j+.5)
  c=cylinder(o,"weft_rod_%02d"%j,r,w-2*bw+1.2,(0,y,.45*h),fib,16,.4)
  c.rotation_euler[1]=math.pi/2
 # sewn fabric binding: long sides full length, short sides tucked between them
 for s in (-1,1):
  cube(o,"binding_long_"+str(s),(w,bw,bh),(0,s*(d/2-bw/2),bh/2),bind,2.5)
  cube(o,"binding_short_"+str(s),(bw,d-2*bw+.2,bh-.04),(s*(w/2-bw/2),0,bh/2),bind,2.5)
 return o


def _measured(register):
 """install_form reports the nominal box; the bound edge stands 0.8 cm (0.8 x height) tall."""
 def reg(family,form,fn,params,md,*a,**k):
  md=dict(md,bbox_cm={"min":[-23.0,-17.0,0.0],"max":[23.0,17.0,0.8],"size":[46.0,34.0,0.8]})
  return register(family,form,fn,params,md,*a,**k)
 return reg


def install(register):
 install_form(_measured(register),"placemat","rect",rect,[46, 34, 1],'Woven rectangular dining placemat with sewn edging',role='decor')
