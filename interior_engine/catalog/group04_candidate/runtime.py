"""Group 04 (INT-B-101..300) candidate runtime: runs the ported V3 recipes inside the shared registry.

Mirrors group05_candidate/runtime.py. The lossless source contract stays in contracts/; only fields the
item.v1 schema can represent are registered. Candidate scope: nothing here is reviewed or published.
"""
from functools import lru_cache
from pathlib import Path
import importlib, json, math
import bpy
import numpy as np
from mathutils import Matrix
from .geometry import Builder, FORM_PBR
from . import geometry as _geometry
from .resolve_design import resolve as hotel_solve
from .trolley_contract import resolve as trolley_solve
from interior_engine.catalog.modeling import root

SOURCE = Path(__file__).resolve().parent
AXES = ('width_cm', 'depth_cm', 'height_cm')
CONNECTORS = {147: '连接147', 171: '连接171', 224: '连接224', 240: '连接224'}
FIRST, LAST = 101, 300
FIT_DRIFT = 0.05
SMOOTH_ANGLE = math.radians(32)
POSE_KEYS = ('door_opening_deg',)


@lru_cache(maxsize=200)
def definition(n):
    return json.loads((SOURCE / 'contracts' / f'INT-B-{n}.json').read_text(encoding='utf-8'))


def bounds(meshes):
    low = np.full(3, np.inf); high = -low
    for ob in meshes:
        arr = np.empty(len(ob.data.vertices) * 3, np.float32); ob.data.vertices.foreach_get('co', arr)
        m = np.array(ob.matrix_world); v = arr.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        assert np.isfinite(v).all() and v.size, ob.name
        low = np.minimum(low, v.min(0)); high = np.maximum(high, v.max(0))
    return low, high


def inputs(n, entry, edits):
    item = entry['contract']
    vals = {k: s['default'] for k, s in item['params'].items()}; vals.update(edits)
    if n == 101:
        answer = trolley_solve(item['params'], edits)
    elif n <= 110:
        answer = hotel_solve(n, item['params'], edits)
    else:
        later_solve = importlib.import_module(__package__ + '.后续合同解析').resolve
        answer = later_solve(entry['design_input'], edits)
    zkey = 'work_surface_height_cm'
    if zkey in vals and item['params'][zkey]['default'] == item['params']['height_cm']['default']:
        vals['height_cm'] = vals[zkey] = edits.get(zkey, vals['height_cm'])
    return vals, np.array(answer['bbox_cm'], dtype=float), answer


def create_item(n, params):
    entry = definition(n); item = entry['contract']
    edits = {k: v for k, v in params.items() if v != item['params'][k]['default']}
    vals, box, answer = inputs(n, entry, edits); dims = np.array([vals[k] for k in AXES]); FORM_PBR.clear(); _geometry.SHEETS.clear()
    for s in item['params'].values():
        for key, pbr in s.get('appearance_proposals', {}).items():
            FORM_PBR[key] = {'sRGB': pbr.get('base_color_srgb', ''), 'roughness': pbr.get('roughness', .5)}
    _geometry.LEGACY_SURFACE = n in _geometry.LEGACY_SURFACE_ITEMS
    _geometry.PHOTO_SURFACE = n in _geometry.PHOTO_ITEMS
    _geometry.FINE_VENEER = n in _geometry.FINE_VENEER_ITEMS
    _geometry.CRISP_WOOD = n in _geometry.CRISP_WOOD_ITEMS
    _geometry.BRUSH_LINES = n in _geometry.BRUSH_LINE_ITEMS
    _geometry.EVEN_FELT = n in _geometry.EVEN_FELT_ITEMS
    _geometry.RICH_VINYL = n in _geometry.RICH_VINYL_ITEMS
    b = Builder(dims.tolist(), vals); b.layout = item['layout_rules']; b.resolved = answer
    recipe = importlib.import_module(__package__ + '.forms' + str(101 + 50 * ((n - 101) // 50)))
    recipe.build(n, b)
    if n in CONNECTORS:
        importlib.import_module(__package__ + '.' + CONNECTORS[n]).apply(n, b)
    assert len(b.objects) >= 2 and len(set(o.name for o in b.objects)) == len(b.objects), n
    bpy.context.view_layer.update()
    # Freeze authored bevels and local transforms before fitting so diagonal shafts retain their axes.
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in b.objects:
        evaluated = ob.evaluated_get(dg)
        mesh = bpy.data.meshes.new_from_object(evaluated, depsgraph=dg, preserve_all_data_layers=True)
        if ob.name.startswith(_geometry.STABLE_UV_PARTS.get(n, ('\0',))): b.reproject(ob.name, mesh)
        mesh.transform(ob.matrix_world); ob.modifiers.clear(); ob.matrix_world = Matrix.Identity(4); ob.data = mesh
        if ob.name in _geometry.SHEETS: _geometry.sheet(ob, *_geometry.SHEETS[ob.name])
        # Curved parts built from segments shade smooth; creases above SMOOTH_ANGLE stay sharp. Bevelled
        # boxes keep their authored (hardened) custom normals.
        if not mesh.has_custom_normals:
            mesh.shade_smooth(); mesh.set_sharp_from_angle(angle=SMOOTH_ANGLE)
    bpy.context.view_layer.update()
    low, high = bounds(b.objects); assert np.all(high - low > 1.e-8), n
    # Fit the built mesh to the resolved envelope. The envelope is the closed/reference pose, so a pose
    # edit (opened door or lid) keeps the default calibration and may swing outside it. For every other
    # edit the fit may differ from the calibration by at most FIT_DRIFT per axis: a recipe that ignores
    # a size parameter, or an option that outgrows the envelope, fails closed instead of being stretched.
    ref = entry['calibration']
    if any(k in edits for k in POSE_KEYS):
        scale = np.array(ref['fit_scale']); offset = np.array(ref['fit_offset_relative']) * dims / 100
    else:
        scale = ((box[1] - box[0]) / 100) / (high - low); offset = box[0] / 100 - low * scale
        drift = np.abs(scale / np.array(ref['fit_scale']) - 1)
        if edits and np.any(drift > FIT_DRIFT):
            raise AssertionError('INT-B-%d recipe does not follow requested size; fit drift %s' % (n, np.round(drift, 4).tolist()))
    transform = Matrix.Diagonal([*scale, 1]); transform.translation = offset
    for ob in b.objects: ob.data.transform(transform)
    for light in b.lights: light.location = transform @ light.location
    parent = root(item['family'] + '_' + item['form'])
    for ob in [*b.objects, *b.lights]:
        ob.parent = parent
    parent['task_id'] = f'INT-B-{n}'
    # Placement parameters (approach/door-side reservations) act on layout metadata, not on the mesh.
    clear = {k: round(min(300.0, max(0.0, float(v))), 3) for k, v in (answer.get('clearance_cm') or {}).items()
             if isinstance(v, (int, float)) and not isinstance(v, bool) and np.isfinite(v)}
    if clear:
        parent['interior_dynamic_metadata'] = json.dumps({'clearance_cm': clear}, ensure_ascii=False, sort_keys=True)
    bpy.context.view_layer.update()
    return parent


def install_item(register, n, generate):
    entry = definition(n); c = entry['contract']
    register(c['family'], c['form'], generate, entry['native_params'], entry['metadata'], entry['layout_rules'])
