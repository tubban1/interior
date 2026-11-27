"""箱体外部模压加强带在转角处相接。"""
def apply(b):
    d=b.dims[1]/100
    for ob in b.objects:
        if ob.name.startswith('strengthening moulding side'):
            for v in ob.data.vertices:v.co.y*=(.94-2*.031)/.94
