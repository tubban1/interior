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

# 2026-11-19 r15 (review: the granite read as speckled paint / hammered metal with no veining or
# depth; the handles were thin dark loops with little visible fixing): the slab is a polished
# veined marble built on a seamless torus-mapped 4D noise (period = the 0.60 m bake tile, so the
# baked texture wraps with no crossfade ghosting): a cloudy two-tone ground, fine crystal flecks,
# a soft halo along the veins, a network of fine veins and a few bold main veins. sage -> verde
# marble, cream -> white marble, metal_dark -> nero marble, oak -> warm beige marble. The handles
# are thicker bars on visible metal mounting plates with collars at both posts.
MARBLE={  # ground dark, ground light, dark flecks, light flecks, fine veins, main veins
 "lacquer_sage":("#1A3125","#456650","#0E1A13","#7C9C83","#93B096","#E2EBDD"),
 "lacquer_cream":("#CFCAC0","#F3F0EA","#A9A49C","#FFFFFF","#A8A39C","#77726B"),
 "metal_dark":("#141517","#2E3033","#08090A","#55575B","#8C8D8F","#E2E0DA"),
 "oak":("#B9A285","#DDCDB3","#9B8468","#F1E7D6","#A58D70","#F6EFE3")}
TILE_M=.60   # gltf_materials.tile_size_m caps every noise-driven tile at 0.60 m (first noise scale < 500)


def _stone(body):
 import bpy
 from interior_engine.materials.pbr import rgba
 key="serving_board_marble_%s_r15"%body
 if bpy.data.materials.get("Interior/"+key) is not None:
  return key
 g0,g1,fd,fl,fv,mv=MARBLE.get(body,MARBLE["lacquer_sage"])
 m=bpy.data.materials.new("Interior/"+key);m.use_nodes=True
 nt=m.node_tree;ns=nt.nodes;lk=nt.links
 p=next(n for n in ns if n.type=="BSDF_PRINCIPLED")
 p.inputs["Roughness"].default_value=.13;m.roughness=.13
 p.inputs["Coat Weight"].default_value=.35;p.inputs["Coat Roughness"].default_value=.06

 def op(kind,a,b=None):
  n=ns.new("ShaderNodeMath");n.operation=kind
  for i,v in enumerate((a,b)):
   if v is None:continue
   if isinstance(v,(int,float)):n.inputs[i].default_value=v
   else:lk.new(v,n.inputs[i])
  return n.outputs[0]
 sep=ns.new("ShaderNodeSeparateXYZ");lk.new(ns.new("ShaderNodeNewGeometry").outputs["Position"],sep.inputs[0])
 w=2*math.pi/TILE_M
 u=op("MULTIPLY",sep.outputs["X"],w);v=op("MULTIPLY",sep.outputs["Y"],w)
 cu,su,cv,sv=op("COSINE",u),op("SINE",u),op("COSINE",v),op("SINE",v)

 def noise(scale,detail,rough,distort,seed):
  # (cos u, sin u, cos v, sin v) lies on a torus in 4D: the noise is exactly periodic in x and y.
  c=ns.new("ShaderNodeCombineXYZ")
  lk.new(op("ADD",cu,seed*1.7),c.inputs[0]);lk.new(op("ADD",su,seed*2.3),c.inputs[1]);lk.new(op("ADD",cv,seed*3.1),c.inputs[2])
  n=ns.new("ShaderNodeTexNoise");n.noise_dimensions="4D"
  lk.new(c.outputs[0],n.inputs["Vector"]);lk.new(op("ADD",sv,seed*4.3),n.inputs["W"])
  n.inputs["Scale"].default_value=scale;n.inputs["Detail"].default_value=detail
  n.inputs["Roughness"].default_value=rough;n.inputs["Distortion"].default_value=distort
  return n.outputs["Fac"]

 def band(fac,width):
  # 1 on the 0.5 iso-line of the noise, falling to 0 at +-width: thin, wandering veins
  r=ns.new("ShaderNodeMapRange");r.clamp=True
  lk.new(op("ABSOLUTE",op("SUBTRACT",fac,.5)),r.inputs["Value"])
  r.inputs["From Min"].default_value=0;r.inputs["From Max"].default_value=width
  r.inputs["To Min"].default_value=1;r.inputs["To Max"].default_value=0
  return r.outputs["Result"]

 def ramp(fac,a,b,ca,cb):
  r=ns.new("ShaderNodeValToRGB");lk.new(fac,r.inputs["Fac"])
  e=r.color_ramp.elements;e[0].position=a;e[0].color=rgba(ca);e[1].position=b;e[1].color=rgba(cb)
  return r.outputs["Color"]

 def mix(col,fac,colour,amount):
  n=ns.new("ShaderNodeMix");n.data_type="RGBA";n.blend_type="MIX"
  lk.new(op("MULTIPLY",fac,amount),n.inputs[0]);lk.new(col,n.inputs[6]);n.inputs[7].default_value=rgba(colour)
  return n.outputs[2]

 cloud=noise(1.5,5,.62,.3,0)                    # ~6 cm clouds (first noise: scale < 500 -> 0.60 m tile)
 col=ramp(cloud,.30,.72,g0,g1)
 crystals=noise(38,2,.5,0,1)                    # ~2.5 mm crystal grain
 col=mix(col,op("MAXIMUM",op("SUBTRACT",crystals,.73),0),fl,4.0)
 col=mix(col,op("MAXIMUM",op("SUBTRACT",.30,crystals),0),fd,5.0)
 main=noise(1.05,6,.6,.55,2)
 fine=noise(2.8,6,.62,.45,3)
 col=mix(col,band(main,.07),fv,.28)            # soft lighter halo along the main veins (depth)
 col=mix(col,band(fine,.007),fv,.45)           # network of fine veins
 col=mix(col,band(main,.012),mv,1.0)           # bold main veins
 lk.new(col,p.inputs["Base Color"])
 bump=ns.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.03;bump.inputs["Distance"].default_value=.00002
 lk.new(crystals,bump.inputs["Height"]);lk.new(bump.outputs["Normal"],p.inputs["Normal"])
 m.diffuse_color=tuple((a+b)/2 for a,b in zip(rgba(g0)[:3],rgba(g1)[:3]))+(1.0,)
 return key


def _handle(o,part,s,y,zc,xs,mat):
 """Metal bar handle on a short end: a mounting plate screwed to the end face, two collars and
 a 10 mm grip bar bent round two corners. xs: x of the slab end face."""
 cube(o,part+"_plate",(.38,2*y+2.6,1.0),(s*(xs+.17),0,zc),mat,1.2,2)
 for yy in (-y-.95,y+.95):
  sc=cylinder(o,part+"_screw_%d"%(yy>0),.2,.12,(s*(xs+.38),yy,zc),mat,16,.3)
  sc.rotation_euler[1]=math.pi/2
 for yy in (-y,y):
  co=cylinder(o,part+"_collar_%d"%(yy>0),.62,.42,(s*(xs+.55),yy,zc),mat,32,.8)
  co.rotation_euler[1]=math.pi/2
 xo=17.5;rb=.9
 pts=[(s*(xs+.3),-y,zc),(s*(xo-rb),-y,zc)]
 for k in range(1,6):
  a=math.pi/2*k/6
  pts.append((s*(xo-rb+rb*math.sin(a)),-y+rb*(1-math.cos(a)),zc))
 pts.append((s*xo,-y+rb,zc));pts.append((s*xo,y-rb,zc))
 for k in range(1,6):
  a=math.pi/2*k/6
  pts.append((s*(xo-rb*(1-math.cos(a))),y-rb+rb*math.sin(a),zc))
 pts.append((s*(xo-rb),y,zc));pts.append((s*(xs+.3),y,zc))
 line(o,part,pts,5,mat)


def stone(p):
 o=root("serving_board_stone")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 foot=.7;ts=h-foot+.05
 L=min(w,36.0)-3.6           # slab length; the metal handles fill the remaining ends
 cube(o,"stone_slab",(L,d,ts),(0,0,h-ts/2),_stone(b),4,3)
 hm="brass" if t!="metal_dark" else "metal_dark"
 for s in (-1,1):
  _handle(o,"end_handle_%d"%(s>0),s,4.5,h-ts/2,L/2,hm)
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
