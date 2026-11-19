"""Single spring/foam mattress: upholstered border, quilted heightfield pillow top with tufting, edge piping and side handles."""
import math
import bmesh
from interior_engine.catalog.modeling import root,soft,cube,line,cylinder
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items.tableware import material_variant,use_material
def _woven(base,key,ramp=None,pitch=.5,bump=.9,rough=None):
 """Form-local woven ticking: a variant of a woven pbr fabric whose thread bands are coarser
 (wave scale x pitch) and whose bump is stronger, so the weave reads at catalog distance."""
 import bpy
 done=bpy.data.materials.get("Interior/"+key) is not None
 m=material_variant(base,key,ramp=ramp,bump_strength=bump,rough=rough)
 if not done:
  for n in m.node_tree.nodes:
   if n.type=="TEX_WAVE":n.inputs["Scale"].default_value*=pitch
 return m
def _quilt_panel(o,part,w,l,zb,ze,amp,mat,cell=15.0):
 """Closed quilted top panel: flat underside at zb, top heightfield = ze at every quilt seam and
 at the border, rising by `amp` to a rounded puff in the middle of each ~15 cm quilt cell."""
 nx=max(3,int(round(w/cell)));ny=max(5,int(round(l/cell)));sp=8
 NX,NY=nx*sp,ny*sp
 V=[];F=[]
 for j in range(NY+1):
  v=j/NY;fv=(j%sp)/sp
  for i in range(NX+1):
   u=i/NX;fu=(i%sp)/sp
   puff=(math.sin(math.pi*fu)*math.sin(math.pi*fv))**.8
   V.append((-w/2+w*u,-l/2+l*v,ze+amp*puff))
 top=len(V)
 for j in range(NY+1):
  for i in range(NX+1):
   x,y,_=V[j*(NX+1)+i];V.append((x,y,zb))
 for j in range(NY):
  for i in range(NX):
   a=j*(NX+1)+i
   F.append((a,a+1,a+NX+2,a+NX+1))
   F.append((top+a,top+a+NX+1,top+a+NX+2,top+a+1))
 ring=[i for i in range(NX)]+[NX+j*(NX+1) for j in range(NY)]+[NY*(NX+1)+NX-i for i in range(NX)]+[(NY-j)*(NX+1) for j in range(NY)]
 for k in range(len(ring)):
  a,b=ring[k],ring[(k+1)%len(ring)]
  F.append((top+a,top+b,b,a))
 ob=mesh_object(o,part,V,F,[mat],smooth=True)
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(ob.data);bm.free();ob.data.update()
 return ob,nx,ny
def single(p):
 # 2026-11-18 repair r11: upholstered border box + quilted heightfield top, buttons, piping, handles.
 # 2026-11-19 repair r13 (weave unreadable: top a blown-out white slab, side flat beige; tufting
 # tiny and sparse; handles barely visible slits):
 # - Form-local woven ticking: the default cotton_white top renders as a coarse off-white woven
 #   ticking (linen_sheer graph, darker thread ramp, stronger bump); the border fabric gets a
 #   coarser, higher-contrast weave. Non-default choices keep their own colour, woven coarser.
 # - quilt: 15 cm cells, puffs 3.3 cm deep (seams sit 2 mm above the border top, the crown stays at
 #   the declared thickness), rounder puff profile, bigger tuft buttons set into each seam crossing.
 # - real webbing carry handles: stitched patch on the border, two end tabs and a strap that
 #   stands 1 cm off the side (bbox x grows to +/-(w/2+1.45)), in a darker binding tone.
 o=root("mattress_single");w=p["width"];l=p["length"];h=p["thickness"];c=p["fabric"]
 hb=h-3.5                                   # border (side fabric) height
 core=soft(o,"upholstered_core",(w,l,hb),(0,0,hb/2),c,round_cm=2.5)
 if c=="linen_oat":
  use_material(core,_woven("linen_oat","mattress_border_weave_r13",ramp=("#93805F","#D2C0A0"),pitch=.55,bump=.85))
 else:
  use_material(core,_woven(c,"mattress_border_weave_r13_"+c,pitch=.55,bump=.8))
 inset=.8
 ze=hb+.2                                   # seam level just above the border top (never hidden by it)
 top,nx,ny=_quilt_panel(o,"quilted_pillow_top",w-2*inset,l-2*inset,hb-1.5,ze,h-ze,p["quilt"])
 if p["quilt"]=="cotton_white":
  use_material(top,_woven("linen_sheer","mattress_ticking_r13",ramp=("#C9BFAD","#EFEAE0"),pitch=.42,bump=1.0,rough=.9))
 else:
  use_material(top,_woven(p["quilt"],"mattress_quilt_weave_r13_"+p["quilt"],pitch=.5,bump=.85))
 tw,tl=w-2*inset,l-2*inset
 k=0
 for i in range(1,nx):
  for j in range(1,ny):
   x=-tw/2+tw*i/nx;y=-tl/2+tl*j/ny
   cylinder(o,"tuft_button_%03d"%k,1.1,.7,(x,y,ze+.15),p["binding"],16,2);k+=1
 # top cord covers the panel / border join; bottom cord sits on the lower rounded shoulder
 for z,e,name in ((hb+.1,inset,"top"),(1.0,1.0,"bottom")):
  ex,ey=w/2-e,l/2-e
  pts=[(-ex,-ey,z),(ex,-ey,z),(ex,ey,z),(-ex,ey,z),(-ex,-ey,z)]
  line(o,"stitched_edge_"+name,pts,7,p["binding"])
 strap=material_variant("linen_oat","mattress_handle_webbing_r13",ramp=("#5E5143","#8A7A64"),rough=.86) if p["binding"]=="linen_oat" else None
 for side,s in (("left",-1),("right",1)):
  for j,y in enumerate((-l/4,l/4)):
   tag=side+str(j)
   parts=[cube(o,"carry_handle_patch_"+tag,(.4,21,5.2),(s*w/2,y,hb*.5),p["binding"],.8),
          cube(o,"carry_handle_"+tag,(.5,16,3.2),(s*(w/2+1.2),y,hb*.5),p["binding"],1.2)]
   for k2,dy in enumerate((-7,7)):
    parts.append(cube(o,"carry_handle_tab_%s_%d"%(tag,k2),(1.75,3,3.6),(s*(w/2+.575),y+dy,hb*.5),p["binding"],.8))
   if strap is not None:
    for ob in parts:use_material(ob,strap)
 set_dynamic(o,component_rules={"fixed_parts":["upholstered_core","quilted_pillow_top"],"repeat_modules":["tuft_button_%03d"%i for i in range(k)],"stretch_zone":["upholstered_core","quilted_pillow_top"],"material_slots":{"cover":"fabric","quilt":"fabric","binding":"fabric"}})
 return o
def install(register):
 p={"width":number("width",90,80,120,"Single mattress outside width"),"length":number("length",200,185,210,"Single mattress outside length"),"thickness":number("thickness",23,18,30,"Actual mattress overall thickness"),"fabric":choice("linen_oat",("linen_oat","sofa_fabric","fabric_clay"),"Side fabric"),"quilt":choice("cotton_white",("cotton_white","linen_oat","sofa_fabric"),"Quilted top fabric"),"binding":choice("linen_oat",("linen_oat","fabric_clay","fabric_ink"),"Sewn edge piping")}
 md={"bbox_cm":{"min":[-46.45,-100,0],"max":[46.45,100,23],"size":[92.9,200,23]},"mount":"floor","role":"sleeping","clearance_cm":{"perimeter":0},"support_surfaces":[],"description":"Single upholstered mattress with real quilted pillow top with tufting buttons, perimeter piping and fabric carrying handles; foam/spring type not certified."}
 register("mattress","single",single,p,md,[{"relation":"on","description":"Must lie on a suitable bed base with level support; load rating not certified."}],catalog_label_params=["width","length","thickness"])
