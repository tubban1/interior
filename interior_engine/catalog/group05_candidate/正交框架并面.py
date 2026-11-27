"""Extract the boundary of a union of axis-aligned rectangular structural members."""
from itertools import product
import bpy

def replace_members(builder, prefixes, name):
    selected = [o for o in builder.objects if o.name.split('.')[0] in prefixes]
    assert selected and all(len(o.data.vertices)==8 for o in selected)
    material=selected[0].data.materials[0].name
    assert all(o.data.materials[0].name==material for o in selected)
    boxes = []
    planes = [set(),set(),set()]
    for obj in selected:
        bounds=[]
        for axis in range(3):
            coords=[v.co[axis] for v in obj.data.vertices]
            # Precision is far below glTF float error or machining tolerance.
            ends=tuple(round(k,7) for k in (min(coords),max(coords)))
            planes[axis].update(ends)
            bounds.append(ends)
        boxes.append(bounds)
    axes=[sorted(p) for p in planes]
    samples=[{value:j for j,value in enumerate(a)} for a in axes]
    occupied=set()
    for box in boxes:
        occupied.update(product(*(range(samples[i][lo], samples[i][hi]) for i,(lo,hi) in enumerate(box))))
    vertices=[]; faces=[]; lookup={}
    def vertex(idx):
        if idx not in lookup:
            lookup[idx]=len(vertices)
            vertices.append(tuple(a[i] for a,i in zip(axes,idx)))
        return lookup[idx]
    for cell in sorted(occupied):
        for axis in range(3):
            for sign in (-1,1):
                neighbor=list(cell)
                neighbor[axis]+=sign
                if tuple(neighbor) in occupied:
                    continue
                a=(axis+1)%3;b=(axis+2)%3
                corners=[]
                for u,v in ((0,0),(1,0),(1,1),(0,1)):
                    idx=list(cell)
                    idx[axis]+=int(sign>0);idx[a]+=u;idx[b]+=v
                    corners.append(vertex(tuple(idx)))
                faces.append(tuple(corners if sign>0 else reversed(corners)))
    for obj in selected:
        builder.objects.remove(obj)
        bpy.data.objects.remove(obj, do_unlink=True)
    builder.create(name,vertices,faces,material)
