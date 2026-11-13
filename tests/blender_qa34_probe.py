"""Run with Blender -b -t 1 under the shared factory locks; emits measured QA34 evidence."""
import json
from pathlib import Path
import sys
import bpy
import bmesh
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from interior_engine.catalog.registry import generate, get, normalize
from interior_engine.catalog.modeling import bounds

out = Path(sys.argv[sys.argv.index('--') + 1])
results = []
for width, depth, height in [(90,33,40),(129.9,40,45),(130,40,45),(160,49,50)]:
    for material in get('bench','entry')['params']['seat_material']['enum']:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        root, record = generate('bench','entry',dict(width=width,depth=depth,height=height,seat_material=material))
        names = {o.name.split('__')[-1] for o in root.children_recursive}
        rules = record['metadata']['component_rules']
        missing = {n for k in ('fixed_parts','stretch_zone','reposition_supports') for n in rules[k]} - names
        expected = 'seat_panel' if material in ('oak','walnut') else 'seat_cushion'
        legs = [o for o in root.children_recursive if '__leg_' in o.name]
        bpy.context.view_layer.update()
        sections = [[round(v*100,4) for v in o.dimensions[:2]] for o in legs]
        ok = not missing and expected in names and len(names & {'seat_panel','seat_cushion'}) == 1
        ok = ok and all(abs(a-b)<.05 for a,b in zip(record['bbox_cm']['size'],(width,depth,height)))
        ok = ok and (sum('center_support_' in n for n in names)==(2 if width>=130 else 0))
        results.append(dict(params=record['actual_params'],bbox_cm=record['bbox_cm'],leg_sections_cm=sections,missing=sorted(missing),ok=ok))
assert all(r['ok'] for r in results), results
reference=results[0]['leg_sections_cm']
# Evaluated bevel bounds vary slightly with taper angle as leg height changes.
assert all(abs(v-reference[i][j]) < .01 for r in results for i,section in enumerate(r['leg_sections_cm']) for j,v in enumerate(section)), 'Fixed leg sections changed by >= 0.1 mm'
invalid=[]
for params in [{'width':True},{'width':float('nan')},{'seat_material':'invalid'},{'unknown':3}]:
    try: normalize(get('bench','entry'),params)
    except (ValueError,TypeError): invalid.append(True)
    else: invalid.append(False)
assert all(invalid)
a,notes=normalize(get('bench','entry'),{'width':0});assert a['width']==90 and notes
out.mkdir(parents=True,exist_ok=True)
(out/'parameter_tests.json').write_text(json.dumps(dict(bench_cases=results,invalid_rejected=invalid,out_of_range_policy='clamped',passed=True),indent=2))
# Independently locate normal advisories in immutable original GLBs.
baseline=json.loads((out/'baseline.json').read_text())
reports=[]
for row in baseline:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=row['path'])
    objects=[]
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH':continue
        me=ob.data; bad=[]
        for poly in me.polygons:
            for li in poly.loop_indices:
                dot=me.corner_normals[li].vector.dot(poly.normal)
                if dot<0:bad.append(dict(face=poly.index,dot=dot,center_cm=[v*100 for v in (ob.matrix_world@poly.center)],normal=list(poly.normal)))
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-7);bm.normal_update()
        objects.append(dict(name=ob.name,signed_volume_m3=bm.calc_volume(signed=True),opposed=bad,inconsistent_edges=sum(not e.is_contiguous for e in bm.edges if e.is_manifold),boundary_edges=sum(e.is_boundary for e in bm.edges)))
        bm.free()
    reports.append(dict(family=row['family'],sha256=row['sha256'],objects=objects))
(out/'normal_probe.json').write_text(json.dumps(reports,indent=2))
print('QA34_PROBE_OK',flush=True)
