"""Factory upholstery and timber finishes for the reviewed commercial items."""
import math
from interior_engine.materials import pbr

FINISHES = {
    'oiled_ash': ('oak', '#C99B68', '#C79E71', .48),
    'smoked_oak': ('oak', '#C99B68', '#816749', .47),
    'sand_weave': ('sofa_fabric', '#89947B', '#C6B08A', .80),
    'graphite_weave': ('sofa_fabric', '#89947B', '#4E5350', .80),
}

def finish_material(key, fallback):
    if key not in FINISHES:
        return fallback(key)
    import bpy
    name = 'Interior/' + key
    cached = bpy.data.materials.get(name)
    if cached is not None:
        return cached
    template, original, desired, roughness = FINISHES[key]
    mat = pbr.create(template).copy()
    mat.name = name
    tint, original_tint = pbr.rgba(desired), pbr.rgba(original)
    shader = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    socket = shader.inputs['Base Color']
    old_color = socket.links[0].from_socket
    scale = mat.node_tree.nodes.new('ShaderNodeVectorMath')
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = tuple(a/b for a,b in zip(tint[:3],original_tint[:3]))
    mat.node_tree.links.new(old_color, scale.inputs[0])
    mat.node_tree.links.new(scale.outputs['Vector'], socket)
    if template == 'sofa_fabric':
        shader.inputs['Sheen Tint'].default_value = tint
    shader.inputs['Roughness'].default_value = roughness
    mat.diffuse_color, mat.roughness = tint, roughness
    return mat

def upholstered_seat(builder, name, center, size, material):
    """Closed cushion, with a supported base, a continuous seam and a crowned face."""
    cx, cy, cz = builder.pos(center)
    width, depth, height = builder.pos(size)
    radius = min(.065 * min(width, depth), .65 * height)
    # (height fraction, planar inset in metres). Two narrow rings form the sewn edge.
    piping = min(.0015, .025 * height)
    profile = [(0, radius*.65), (.05, radius*.27), (.14, piping),
               (.48, piping), (.57, piping*.9), (.60, 0),
               (.63, piping*.9), (.74, piping), (.90, radius*.25),
               (.965, radius*.75), (.993, min(width, depth)*.13)]
    verts, faces = [], []
    steps = 8
    for z, inset in profile:
        hw, hd = width/2-inset, depth/2-inset
        r = min(radius, hw*.5, hd*.5)
        for corner,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for k in range(steps+1):
                angle = (corner+k/steps)*math.pi/2
                verts.append((cx+sx*(hw-r)+r*math.cos(angle),
                              cy+sy*(hd-r)+r*math.sin(angle), cz+(z-.5)*height))
    count = 4*(steps+1)
    faces.append(tuple(reversed(range(count))))
    for level in range(len(profile)-1):
        for j in range(count):
            a=level*count+j
            nxt=level*count+(j+1)%count
            faces.append((a,nxt,nxt+count,a+count))
    top=len(verts)
    verts.append((cx,cy,cz+height/2))
    start=top-count
    faces.extend((start+j,start+(j+1)%count,top) for j in range(count))
    ob=builder.create(name,verts,faces,material,smooth=True)
    ob.data.polygons[0].use_smooth=False
    return ob


def refine_seat_weave(material):
    # Soften the crossovers and vary warp and weft pitch separately.
    graph = material.node_tree
    for crossing in list(graph.nodes):
        if crossing.type != 'MATH' or crossing.operation != 'MULTIPLY':
            continue
        inputs = [socket.links[0].from_socket for socket in crossing.inputs[:2] if socket.is_linked]
        if len(inputs) != 2 or any(socket.node.type != 'TEX_WAVE' for socket in inputs):
            continue
        # Both yarn directions should remain visible between their crossings.
        weave = graph.nodes.new('ShaderNodeMixRGB')
        weave.inputs[0].default_value = .29
        for i, socket in enumerate(inputs, 1):
            graph.links.new(socket, weave.inputs[i])
        for link in list(crossing.outputs[0].links):
            graph.links.new(weave.outputs[0], link.to_socket)
    for node in material.node_tree.nodes:
        if node.type == 'TEX_WAVE':
            direction = node.bands_direction
            node.inputs['Scale'].default_value *= {'X':2.25,'Y':1.55,'Z':1.75}[direction]
        elif node.type == 'VALTORGB':
            ramp = node.color_ramp
            first, last = ramp.elements[0], ramp.elements[-1]
            low, high = tuple(first.color), tuple(last.color)
            first.color = tuple(.65*a+.35*b for a,b in zip(low,high))
            last.color = tuple(.32*a+.68*b for a,b in zip(low,high))
            first.position, last.position = .05,.84
        elif node.type == 'BUMP':
            node.inputs['Strength'].default_value *= .38
