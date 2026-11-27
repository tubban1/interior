"""保留透明罩的内外薄壁，使玻璃粗糙度与透明度适合观察罩内植株。"""
def apply(b):
    for ob in b.objects:
        if ob.name.startswith('open bottom cloche'):
            material=ob.data.materials[0]
            bs=material.node_tree.nodes.get('Principled BSDF')
            bs.inputs['Roughness'].default_value=.025
            bs.inputs['Transmission Weight'].default_value=.94
            bs.inputs['IOR'].default_value=1.46
            bs.inputs['Alpha'].default_value=.245
            bs.inputs['Base Color'].default_value=(.92,.975,.955,1)
            material.diffuse_color=(.92,.975,.955,.245)
