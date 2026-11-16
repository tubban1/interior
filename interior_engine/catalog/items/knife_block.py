"""Repaired geometry for the existing Mac80 archived Form."""
import math
import bpy
from interior_engine.catalog.modeling import root,cube,cylinder,soft,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._night14_contract import install_form

def magnetic(p):
 o=root("knife_block_magnetic")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 board_depth=min(3.2,.24*d)
 board_y=d*.17
 board_front=board_y-board_depth/2
 cube(o,"weighted_wood_base",(w,d,3),(0,0,1.5),b,1.2)
 cube(o,"upright_magnetic_face",(w*.90,board_depth,h-2.7),(0,board_y,(h+2.7)/2),b,1.2)
 for side in (-1,1):
  cube(o,"board_joinery_"+str(side),(w*.11,min(.46*d,6),3.7),(side*w*.34,board_y,3.8),t,.6)
 blade_y=board_front-.085
 for i in range(4):
  x=w*(-.315+.21*i)
  heel=h*(.58+i*.025)
  tip=max(3.8,heel-h*(.43-.04*i))
  blade_w=w*(.125-.011*i)
  outline=[(-.49,heel),(.46,heel),(.45,tip+h*.10),(.11,tip+h*.035),(-.23,tip),(-.43,tip+h*.06)]
  verts=[((x+u*blade_w)/100,(blade_y+thickness)/100,z/100) for thickness in (-.12,.12) for u,z in outline]
  n=len(outline)
  # The x/z polygon is clockwise; its +Y face follows the outline.
  faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
  faces.extend((j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n))
  mesh=bpy.data.meshes.new("tapered_knife_blade")
  mesh.from_pydata(verts,[],faces);mesh.update()
  ob=bpy.data.objects.new("tapered_knife_blade",mesh);bpy.context.collection.objects.link(ob)
  attach(ob,o,"steel_blade_"+str(i));mesh.materials.append(create("stainless"))
  grip_h=h*.21
  soft(o,"wood_knife_grip_"+str(i),(max(1.7,blade_w*.57),1.65,grip_h),
       (x,blade_y-.58,heel+grip_h/2-.45),"dark_wood",.42)
  for f in (.24,.69):
   rivet=cylinder(o,"handle_rivet_%d_%s"%(i,f),.235,.28,(x,blade_y-1.40,heel+grip_h*f),t,16,.25)
   rivet.rotation_euler[0]=math.pi/2
 return o

def install(register):
 install_form(register,"knife_block","magnetic",magnetic,[35, 13, 30],"ChatGPT-authored distinct topology for knife_block/magnetic; geometry is a visual reference, not a safety-certified product",role="equipment")
