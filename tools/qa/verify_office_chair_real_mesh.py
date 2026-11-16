"""Independent geometric regression of visible office-chair failures (actual Blender meshes)."""
from pathlib import Path
import sys,json,math,bmesh
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
import bpy
from mathutils.bvhtree import BVHTree
from interior_engine.catalog import registry

def clean():
 for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)

def geom(ob):
 dg=bpy.context.evaluated_depsgraph_get()
 ev=ob.evaluated_get(dg)
 mesh=ev.to_mesh()
 assert mesh and len(mesh.vertices)>0,(ob.name,ob.type)
 verts=[ev.matrix_world@v.co for v in mesh.vertices]
 poly=[tuple(int(i) for i in f.vertices) for f in mesh.polygons]
 ev.to_mesh_clear()
 xs=[[v[i]*100 for v in verts] for i in range(3)]
 aabb=[[min(z),max(z)] for z in xs]
 tree=BVHTree.FromPolygons(verts,poly) if poly else None
 return aabb,tree,verts

def aabb_contact(a,b):
 return [round(min(a[i][1],b[i][1])-max(a[i][0],b[i][0]),4) for i in range(3)]

def verify(params):
 clean()
 root,rec=registry.generate("office_chair","ergonomic",params)
 obs={o.name.split("__",1)[-1]:o for o in root.children_recursive}
 checknames=["ergonomic_seat_pad","seat_to_back_spine","back_brace_left","back_brace_right",
             "spine_underseat_bridge","seat_tilt_mount_plate","rear_back_bracket_left",
             "rear_back_bracket_right","spine_back_mount_boss","back_brace_mount_boss_left",
             "back_brace_mount_boss_right","curved_thoracic_back"]
 missing=[n for n in checknames if n not in obs]
 assert not missing,missing
 g={n:geom(obs[n]) for n in checknames}
 padbox,padtree,_=g["ergonomic_seat_pad"]
 violations={}
 for n in ["seat_to_back_spine","back_brace_left","back_brace_right"]:
  bb,tree,verts=g[n]
  # Real triangles: no steel tube should intersect seat-pad upholstery.
  pairs=padtree.overlap(tree)
  if pairs:violations[n]=len(pairs)
  assert not pairs,("ACTUAL_MESH_PIERCES_SOFT_PAD",params,n,len(pairs))
  # Extra independent test at pad z-band, metal tubes remain behind rear face.
  padrear=padbox[1][1]
  intruding=sum(1 for v in verts if padbox[2][0]-.1<v.z*100<padbox[2][1]+.1 and v.y*100<padrear+1)
  assert intruding==0,("TUBE_IN_PAD_VERTICAL_BAND",n,intruding,padrear)
 pairs=[
  ("spine_underseat_bridge","seat_tilt_mount_plate"),
  ("spine_underseat_bridge","seat_to_back_spine"),
  ("rear_back_bracket_left","seat_tilt_mount_plate"),
  ("rear_back_bracket_right","seat_tilt_mount_plate"),
  ("rear_back_bracket_left","back_brace_left"),
  ("rear_back_bracket_right","back_brace_right"),
  ("spine_back_mount_boss","seat_to_back_spine"),
  ("spine_back_mount_boss","curved_thoracic_back"),
  ("back_brace_mount_boss_left","back_brace_left"),
  ("back_brace_mount_boss_right","back_brace_right"),
  ("back_brace_mount_boss_left","curved_thoracic_back"),
  ("back_brace_mount_boss_right","curved_thoracic_back"),
 ]
 overlaps=[]
 for x,y in pairs:
  ov=aabb_contact(g[x][0],g[y][0])
  assert all(t>0.05 for t in ov),("STRUCTURAL_MISSING_CONTACT",params,x,y,ov)
  overlaps.append([x,y,ov])
 shell=obs["curved_thoracic_back"].data
 cols=16;rows=14
 def idx(j,i):return (j*(cols+1)+i)*2
 def cm(i):return shell.vertices[i].co.y*100
 at=rows//2
 centre=cm(idx(at,cols//2)); left=cm(idx(at,0));right=cm(idx(at,cols))
 assert min(centre-left,centre-right)>=1.6,("BACK_WINGS_NOT_FORWARD",centre,left,right)
 assert len(shell.materials)>=2 and sum(p.material_index==1 for p in shell.polygons)>0
 assert "lumbar_support_separate" not in obs
 bm=bmesh.new();bm.from_mesh(shell); nm=sum(not e.is_manifold for e in bm.edges);bm.free()
 assert nm==0,("BACK_OPEN_SHELL",nm)
 return {"params":params,"mesh_surface_collisions":violations,"structural_contacts":len(overlaps),
         "measured_bbox_cm":rec["bbox_cm"],"back_center_front_y_cm":centre,
         "back_wing_front_y_cm":[left,right],
         "integrated_lumbar_faces":sum(p.material_index==1 for p in shell.polygons),
         "back_nonmanifold_edges":nm}
output={"blender":bpy.app.version_string,"checks":[]}
for p in [{},{"width":53,"seat_height":42,"back_height":60},
          {"width":70,"seat_height":58,"back_height":87}]:
 output["checks"].append(verify(p))
dest=ROOT/"output/chair_r3_actual_mesh_contact.json"
dest.write_text(json.dumps(output,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("OFFICE_CHAIR_3_REAL_MESH_SCENES_ZERO_CUSHION_PENETRATIONS_36_MOUNT_CONTACTS",flush=True)
