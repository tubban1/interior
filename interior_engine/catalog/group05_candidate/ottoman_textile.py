"""A nonperiodic two-direction yarn texture baked from the product's own shader."""
def finish_cover(mat):
    graph=mat.node_tree
    shader=next(n for n in graph.nodes if n.type=='BSDF_PRINCIPLED')
    geometry=graph.nodes.new('ShaderNodeNewGeometry')
    values=[]
    for scales in [(82,1300,810),(980,110,630)]:
        vec=graph.nodes.new('ShaderNodeVectorMath')
        vec.operation='MULTIPLY';vec.inputs[1].default_value=scales
        graph.links.new(geometry.outputs['Position'],vec.inputs[0])
        grain=graph.nodes.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=1
        grain.inputs['Detail'].default_value=2;grain.inputs['Roughness'].default_value=.55
        graph.links.new(vec.outputs[0],grain.inputs['Vector']);values.append(grain.outputs['Fac'])
    blend=graph.nodes.new('ShaderNodeMixRGB');blend.inputs[0].default_value=.32
    for i,value in enumerate(values,1):graph.links.new(value,blend.inputs[i])
    ramp=graph.nodes.new('ShaderNodeValToRGB');lo,hi=ramp.color_ramp.elements
    base=tuple(mat.diffuse_color)[:3];lo.position=.25;hi.position=.75
    lo.color=tuple(x*.74 for x in base)+(1,);hi.color=tuple(min(1,x*1.24) for x in base)+(1,)
    graph.links.new(blend.outputs[0],ramp.inputs['Fac'])
    graph.links.new(ramp.outputs['Color'],shader.inputs['Base Color'])
    bump=graph.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.00018
    bump.inputs['Strength'].default_value=.25
    graph.links.new(blend.outputs[0],bump.inputs['Height']);graph.links.new(bump.outputs[0],shader.inputs['Normal'])
