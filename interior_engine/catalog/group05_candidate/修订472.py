"""球形常绿修剪冠，密实内层上覆盖沿球面生长的小叶。"""
import bpy,math,random
from .geometry import make_material
from .forms451 import foliage

def apply(b):
    previous=('pruned crown scaffold','compact foliage cluster','crown surface leaves','crown surface highlights')
    for ob in list(b.objects):
        if ob.name.startswith(previous):
            b.objects.remove(ob)
            bpy.data.objects.remove(ob,do_unlink=True)
    rng=random.Random(472)
    rx=b.params['canopy_cm']/b.dims[0]*.48
    ry=b.params['canopy_cm']/b.dims[1]*.48
    rz=b.params['canopy_cm']/b.dims[2]*.485
    cz=1-rz-.012
    rings,segs=19,44
    vertices=[(0,0,cz-rz)]
    for j in range(1,rings):
        lat=math.pi*j/rings
        for k in range(segs):
            ang=2*math.pi*(k+.32*(j%2))/segs
            variation=.977+.044*rng.random()
            vertices.append((rx*math.sin(lat)*math.cos(ang)*variation,ry*math.sin(lat)*math.sin(ang)*variation,cz-rz*math.cos(lat)*variation))
    vertices.append((0,0,cz+rz))
    faces=[]
    for k in range(segs):faces.append((0,1+(k+1)%segs,1+k))
    for j in range(rings-2):
        for k in range(segs):
            a=1+j*segs+k;c=1+j*segs+(k+1)%segs
            faces.extend([(a,c,c+segs),(a,c+segs,a+segs)])
    for k in range(segs):faces.append((len(vertices)-1,1+(rings-2)*segs+k,1+(rings-2)*segs+(k+1)%segs))
    ob=b.mesh('clipped evergreen crown',vertices,faces,'leaf_dark')
    for name in ('forest','deep_green','olive'):
        ob.data.materials.append(make_material(name))
    for f in ob.data.polygons:
        f.material_index=rng.choices(range(4),weights=(6,5,4,1))[0]
        f.use_smooth=True
    blades=[[],[],[]];count=b.params['leaf_count']
    for j in range(count):
        v=-1+2*(j+.5)/count;a=j*2.399963
        c=math.sqrt(1-v*v);cx,cy=math.cos(a),math.sin(a)
        x=rx*c*cx*.978;y=ry*c*cy*.978;z=cz+rz*v*.978
        blades[j%3].append((x,y,z,-.047*cy+.018*c*cx,.047*cx+.018*c*cy,.017+.010*v,.018))
    for leaves,m in zip(blades,('leaf','deep_green','olive')):foliage(b,'clipped outer leaves',leaves,m)
