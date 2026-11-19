"""True integrated picnic table: five table planks, two fixed benches, A-frame support and braces."""
import bpy,bmesh
from interior_engine.catalog.modeling import root,cube,attach
from interior_engine.materials.pbr import create,rgba
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

# r18: per-plank tone variants (plank-to-plank variation, crisper latewood) and a
# brown stained-timber frame instead of the olive-grey generic dark_wood tone.
_TONE=((.86,.66),(.98,.60),(1.08,.64))
_FRAME_STAIN={"dark_wood":("#2F2219","#5E4532")}

def _wood(name,variant=None,stain=None):
 key="Interior/%s_picnic_r18_%s"%(name,("v%d"%variant) if variant is not None else "frame")
 m=bpy.data.materials.get(key)
 if m is not None:return m
 m=create(name).copy();m.name=key
 for n in m.node_tree.nodes:
  if n.type!="VALTORGB":continue
  els=n.color_ramp.elements
  if abs(els[0].position-.32)<1e-3 and abs(els[1].position-.70)<1e-3:
   if stain:
    els[0].color=rgba(stain[0]);els[1].color=rgba(stain[1])
   elif variant is not None:
    f=_TONE[variant][0]
    for e in els:e.color=tuple(min(1.0,c*f*w) for c,w in zip(e.color[:3],(1.0,.95,.84)))+(1.0,)
   els[0].position=.24;els[1].position=.78
  elif n.color_ramp.interpolation=="EASE":
   k=_TONE[variant][1] if variant is not None else .72
   c=els[0].color;els[0].color=tuple(v*k/.85 if v*k/.85<1 else 1.0 for v in c[:3])+(1.0,)
 return m

def _cube(o,part,size,center,mat,bevel_mm):
 ob=cube(o,part,size,center,"oak",bevel_mm);ob.data.materials[0]=mat
 return ob

def _prism(o,part,p0,p1,u,hw,t,mat,bevel_mm=2.5):
 """Timber member from bottom centre p0 to top centre p1 (cm) with horizontal end cuts.
 u: horizontal unit direction of the slope (section width hw measured along u), t: thickness."""
 v=(-u[1],u[0],0.0)
 def ring(p):
  return [tuple((p[i]+a*hw/2*u[i]+b*t/2*v[i])/100 for i in range(3)) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
 verts=ring(p0)+ring(p1)
 faces=[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]
 me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,o,part)
 b=ob.modifiers.new("real_edge_radius","BEVEL");b.width=bevel_mm/1000;b.segments=2
 ob.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
 me.materials.append(mat)
 return ob

def integrated_bench(p):
 o=root("picnic_table_integrated_bench");w=p["length"];d=p["span"];h=p["height"];wood=p["wood"];frame=p["frame"]
 tw=d*.49;bench_w=d*.19;bench_y=d/2-bench_w/2;bench_h=h*.56;run=w/2-13
 tt=3.8;bt=3.8;ct=4.5  # top plank, bench plank and timber thickness
 planks=[_wood(wood,k) for k in range(3)]
 fm=_wood(frame,stain=_FRAME_STAIN.get(frame))
 pw=tw/5
 for i in range(5):
  y=(i-2)*pw
  _cube(o,"table_plank_%02d"%i,(w,pw-.7,tt),(0,y,h-tt/2),planks[(i*2)%3],1.8)
 top_us=h-tt;seat_us=bench_h-bt
 for side,s in (("left",-1),("right",1)):
  for j in range(2):
   off=(j-.5)*(bench_w/2)
   _cube(o,"bench_"+side+"_plank_%d"%j,(w-16,bench_w/2-.6,bt),(0,s*bench_y+off,bench_h-bt/2),planks[(j+(s>0))%3],2.0)
 # End A-frames: two splayed 2x6 legs cut level at floor and tabletop, a seat cleat
 # spanning both benches and a top cleat under the table, bolted on the inner leg face.
 lhw=12.0;foot_y=d/2-16.5;head_y=tw/2-15.5
 for i,x in enumerate((-run,run)):
  sx=-1 if x<0 else 1;xc=x-sx*(ct-.2)
  for s,side in ((-1,"left"),(1,"right")):
   _prism(o,"a_leg_%d_"%i+side,(x,s*foot_y,0),(x,s*head_y,top_us+.2),(0.0,1.0,0.0),lhw,ct,fm)
  _cube(o,"leg_crossbeam_%d"%i,(ct,d-2,9.5),(xc,0,seat_us-4.75+.2),fm,2.0)
  _cube(o,"table_foot_rail_%d"%i,(ct,tw-4,8),(xc,0,top_us-4+.2),fm,2.0)
 # Centre cleats: one under the top, one carrying both bench planks mid-span.
 _cube(o,"table_center_cleat",(ct,tw-4,8),(0,0,top_us-4+.2),fm,2.0)
 _cube(o,"seat_center_cleat",(ct,d-2,9.5),(0,0,seat_us-4.75+.2),fm,2.0)
 # Lengthwise stretcher hung under all three seat cleats.
 sz0=seat_us-9.5+.2
 _cube(o,"lengthwise_spine",(2*run-2*ct,ct,9.5),(0,0,sz0-4.75+.2),fm,2.0)
 # Diagonal braces from the stretcher up to the tabletop centre cleat.
 for k,sx in ((0,-1),(1,1)):
  _prism(o,"diagonal_brace_%d"%k,(sx*(run-15),0,sz0),(sx*(ct/2+5-.3),0,top_us+.2),(1.0,0.0,0.0),10.0,ct-.6,fm)
 set_dynamic(o,support_surfaces=[{"name":"table","kind":"table","surface_height_cm":h,"size_cm":[w-9,tw-2],"center_cm":[0,0,h],"max_load_kg":50},{"name":"bench_left","kind":"seat","surface_height_cm":bench_h,"size_cm":[w-20,bench_w],"center_cm":[0,-bench_y,bench_h],"max_load_kg":150},{"name":"bench_right","kind":"seat","surface_height_cm":bench_h,"size_cm":[w-20,bench_w],"center_cm":[0,bench_y,bench_h],"max_load_kg":150}],component_rules={"fixed_parts":["a_leg_0_left","a_leg_0_right","a_leg_1_left","a_leg_1_right"],"repeat_modules":["table_plank_%02d"%i for i in range(5)],"stretch_zone":["table_plank_%02d"%i for i in range(5)],"material_slots":{"slats":"wood","A_frames":"wood"}})
 return o
def install(register):
 p={"length":number("length",180,150,225,"Picnic group overall length"),"span":number("span",145,130,160,"Outside fixed-bench seating span"),"height":number("height",76,73,79,"Tabletop height"),"wood":choice("oak",("oak","walnut","dark_wood"),"Plank wood"),"frame":choice("dark_wood",("dark_wood","oak","walnut"),"A-frame finish")}
 md={"bbox_cm":{"min":[-90,-72.5,0],"max":[90,72.5,76],"size":[180,145,76]},"mount":"floor","role":"dining","clearance_cm":{"front":90,"side":90,"behind":90},"support_surfaces":[],"description":"Outdoor fixed-bench picnic table with two attached benches and structural A frames; not weather or load certified."}
 register("picnic_table","integrated_bench",integrated_bench,p,md,[{"relation":"floor","description":"Provide approach and walk-round clearance around integrated seats."}],catalog_label_params=["length","span","wood"])
