"""Continuous basin and overhanging coping share an edge at each junction."""
from .forms401 import Detail
from .geometry import make_material


def build(n, b):
    q = Detail(b)
    inner = min(.90, q.p['basin_width_cm'] / q.w)
    # Trace the exterior bottom, wall, coping profile and inner floor.
    rings = [
        (.494, 0), (.494, .817), (.500, .817), (.500, .875),
        (.497, .882), (inner/2-.013, .882), (inner/2-.016, .877),
        (inner/2-.016, .817), (inner/2, .817), (inner/2, .070),
    ]
    vertices = []
    faces = []
    for half, z in rings:
        vertices.extend((sx*half, sy*half, z) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1)))
    for r in range(len(rings)-1):
        for j in range(4):
            k=(j+1)%4
            faces.append((4*r+j,4*r+k,4*r+4+k,4*r+4+j))
    faces.extend([(3,2,1,0), tuple(range(len(vertices)-4,len(vertices)))])
    basin=q.mesh('integral_tiled_shell_and_stone_coping',vertices,faces,q.mat)
    basin.data.materials.append(make_material('gray_stone'))
    for poly in basin.data.polygons:
        # The ledge, chamfers and top surfaces are unique faces of the stone coping.
        z=poly.center.z/(q.h/100)
        if z>=.816:
            poly.material_index=1
    for j in range(3):
        z=.62-j*.18
        q.box('entry_step',-.19,.30-.115*j,(.065+z)/2,.39,.14,z-.065,'gray_glaze')
    level=min(.94,.070+q.p['water_depth_cm']/q.h)
    q.box('pool_water_surface',0,0,level,inner-.005,inner-.005,.005,'pool_water_glass',0)
    for x in [-.30,-.12]:
        q.tube('pool_entry_handrail',[(x,.474,.868),(x,.468,.965),(x,.438,.985),(x,.386,.96),(x,.25,.59)],1.8,'stainless')
