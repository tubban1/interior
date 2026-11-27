from functools import lru_cache
from pathlib import Path
import importlib,json
import bpy
# numpy ships with Blender but not with the Blender-free test and cloud environments that
# import the item modules, so it is imported only where geometry is actually built.
from mathutils import Matrix
from .geometry import Builder,FORM_PBR
from .合同推算 import solve
from .展品台解析 import derive
from .展会解析 import calc
from interior_engine.catalog.modeling import root
SOURCE=Path(__file__).resolve().parent
AXES=('width_cm','depth_cm','height_cm')
@lru_cache(maxsize=200)
def definition(n):
    return json.loads((SOURCE/'contracts'/f'INT-B-{n}.json').read_bytes())
def bounds(meshes):
    import numpy as np
    low=np.full(3,np.inf); high=-low
    for ob in meshes:
        arr=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',arr)
        m=np.array(ob.matrix_world);v=arr.reshape(-1,3)@m[:3,:3].T+m[:3,3]
        assert np.isfinite(v).all() and v.size,ob.name
        low=np.minimum(low,v.min(0));high=np.maximum(high,v.max(0))
    return low,high
def inputs(n,item,edits):
    import numpy as np
    vals={k:s['default'] for k,s in item['params'].items()};vals.update(edits)
    if n==301:
        answer=derive(item['params'],edits)
        box=answer['bbox_cm']
    elif n<=310:
        answer=calc(n,item['params'],edits)
        w,d,h=[vals[k] for k in AXES]
        box=[[-w/2,-d/2,0],[w/2,d/2,h]]
        if n==307:
            feet=answer['foot_centres_cm']
            box=[[-w/2,min(p[1] for p in feet)-2,0],[w/2,max(p[1] for p in feet)+2,h]]
    else:
        answer=solve(item,edits)
        box=answer['bbox_cm']
        for idx,k in enumerate(AXES):
            vals[k]=round(box[1][idx]-box[0][idx],6)
        for alias,axis in item['layout_rules']['aliases'].items():
            vals[alias]=vals[axis]
    return vals,np.array(box,dtype=float),answer

def create_item(n,params):
    import numpy as np
    entry=definition(n); item=entry['contract']
    edits={k:v for k,v in params.items() if v!=item['params'][k]['default']}
    vals,box,answer=inputs(n,item,edits);dims=np.array([vals[k] for k in AXES]);FORM_PBR.clear()
    for s in item['params'].values():
        for key,pbr in s.get('appearance_proposals',{}).items():
            FORM_PBR[key]={'sRGB':pbr.get('base_color_srgb',''),'roughness':pbr.get('roughness',.5)}
    b=Builder(dims.tolist(),vals);b.layout=item['layout_rules'];b.resolved=answer
    if n in (336, 350, 351, 353, 354):
        from .finishes import finish_material
        original_material = b.material
        b.material = lambda key: finish_material(key, original_material)
    recipe=importlib.import_module(__package__+'.forms'+str(301+50*((n-301)//50)))
    fix=SOURCE/f'修订{n}.py'
    patch=importlib.import_module(__package__+f'.修订{n}') if fix.is_file() else None
    (getattr(patch,'build',None) or recipe.build)(n,b)
    if n in (350,351,353):
        from .finishes import refine_seat_weave
        refine_seat_weave(b.material(vals['upholstery_ref']))
    if n in (350,351):
        from .ottoman_textile import finish_cover
        finish_cover(b.material(vals['upholstery_ref']))
    if n in (336,351):
        timber=b.material(vals['surface_finish_ref'] if n==336 else vals['frame_finish_ref'])
        if timber.use_nodes:
            shader=next(node for node in timber.node_tree.nodes if node.type=='BSDF_PRINCIPLED')
            base=shader.inputs['Base Color']
            if base.is_linked:
                grain=base.links[0].from_socket
                mix=timber.node_tree.nodes.new('ShaderNodeMixRGB')
                mix.inputs[0].default_value=.28;mix.inputs[2].default_value=timber.diffuse_color
                timber.node_tree.links.new(grain,mix.inputs[1]);timber.node_tree.links.new(mix.outputs[0],base)
    if hasattr(patch,'apply'):patch.apply(b)
    assert len(b.objects)>=2 and len(set(o.name for o in b.objects))==len(b.objects),id
    bpy.context.view_layer.update()
    # Freeze authored bevels and local transforms before fitting so diagonal shafts retain their axes.
    dg=bpy.context.evaluated_depsgraph_get()
    for ob in b.objects:
        evaluated=ob.evaluated_get(dg);mesh=bpy.data.meshes.new_from_object(evaluated,depsgraph=dg,preserve_all_data_layers=True)
        mesh.transform(ob.matrix_world);ob.modifiers.clear();ob.matrix_world=Matrix.Identity(4);ob.data=mesh
        # Apply after bevel evaluation, when the final export polygons exist.
        if n in (336, 350, 351, 353, 354) and any(len(face.vertices) > 4 for face in mesh.polygons):
            ob.modifiers.new('Triangulate final export faces', 'TRIANGULATE')
        if n == 429 and ob.name.startswith('interlocking_base.'):
            # Bevel interpolation can vary in the last UV bit. Snap the evaluated
            # frame UVs onto an exactly representable binary grid before export.
            for loop_uv in mesh.uv_layers.active.data:
                u, v = loop_uv.uv
                loop_uv.uv = (round(u * 131072) / 131072, round(v * 131072) / 131072)
    bpy.context.view_layer.update()
    low,high=bounds(b.objects);assert np.all(high-low>1.e-8),id
    # Replacing only the recliner finishes preserves its current geometric fit.
    seating_finishes_only = n in (350,351) and edits.keys() <= {'upholstery_ref', 'frame_finish_ref'}
    if edits and n not in {329,347,353,354} and not seating_finishes_only:
        ref=entry['calibration'];scale=np.array(ref['fit_scale']);offset=np.array(ref['fit_offset_relative'])*dims/100
    else:
        scale=((box[1]-box[0])/100)/(high-low);offset=box[0]/100-low*scale
    transform=Matrix.Diagonal([*scale,1]);transform.translation=offset
    for ob in b.objects:ob.data.transform(transform)
    # Twisted quads and tight bends need normals based on the final export triangles.
    suspect={412:'front_pull',435:'handshower_hose',445:'gutter_hook',481:'twisted pierced sculpture'}
    if n in suspect:
        import bmesh
        for ob in b.objects:
            if ob.name != suspect[n]: continue
            mesh=ob.data
            bm=bmesh.new(); bm.from_mesh(mesh)
            bmesh.ops.triangulate(bm,faces=bm.faces[:])
            bm.to_mesh(mesh); bm.free(); mesh.update()
            normals=[corner.vector.copy() for corner in mesh.corner_normals]
            for face in mesh.polygons:
                for loop in face.loop_indices:
                    if normals[loop].dot(face.normal)<.02:
                        normals[loop]=face.normal.copy()
            mesh.normals_split_custom_set(normals)
    for light in b.lights:light.location=transform@light.location

    parent=root(item['family']+'_'+item['form'])
    for ob in [*b.objects,*b.lights]:
        ob.parent=parent
    parent['task_id']=f'INT-B-{n}'
    bpy.context.view_layer.update()
    return parent

def install_item(register,n,generate):
    from .descriptor_projection import descriptor
    entry=definition(n)
    metadata,rules=descriptor(entry)
    c=entry['contract']
    register(c['family'],c['form'],generate,entry['native_params'],metadata,rules)
