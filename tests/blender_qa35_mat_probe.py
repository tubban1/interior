"""Blender-only regression for QA35 textile door mat material contract."""
import json
import pathlib
import sys
import bpy
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from interior_engine.catalog.items.floor_mat import EDGES,door
from interior_engine.materials.pbr import create

assert EDGES == ("rubber_black","vinyl_charcoal","woven_binding_ink")
results = []
for edge in EDGES:
    params = dict(width=75,depth=45,border_width=3.5,ridge_pitch=3.4,pile="fabric_ink",edge=edge)
    item = door(params)
    parts = {o.name.split("__")[-1]:o for o in item.children_recursive if o.type == "MESH"}
    assert len(parts) >= 8,(edge,parts.keys())
    assert parts["non_slip_backing"].data.materials[0].name == "Interior/rubber_black"
    assert all(parts["bound_edge_"+side].data.materials[0].name == "Interior/"+edge
               for side in ("left","right","front","rear"))
    assert parts["fiber_field"].data.materials[0].name == "Interior/fabric_ink"
    assert all(ob.data.materials[0].name == "Interior/fabric_ink"
               for name,ob in parts.items() if name.startswith("scraper_ridge_"))
    for name in ("rubber_black","vinyl_charcoal","woven_binding_ink"):
        mat = create(name)
        bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        assert bsdf.inputs["Metallic"].default_value == 0
        assert bsdf.inputs["Roughness"].default_value >= 0.65
    results.append({"edge":edge,"part_count":len(parts),"backing":"rubber_black","passed":True})
    for obj in list(item.children_recursive): bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.objects.remove(item,do_unlink=True)
out=ROOT/"output"/"qa35"/"mat_probe.json"
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps({"blender_version":bpy.app.version_string,"results":results},indent=2))
print("QA35_MAT_PROBE_PASS",len(results),flush=True)
