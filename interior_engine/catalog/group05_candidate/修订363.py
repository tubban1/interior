"""握手孔的两块侧颊只跨接孔的净高，端榫落在下槛和上方握梁内。"""
def apply(b):
    h=b.dims[2]/100
    for obj in b.objects:
        if obj.name.startswith('handle.cheek'):
            for point in obj.data.vertices:
                original_z=point.co.z/h
                point.co.z=(.41+(original_z-.30)*(.80-.41)/(.70))*h
        elif obj.name.startswith('long.rim'):
            for point in obj.data.vertices:
                point.co.x *= .892/.997
    for x in (-.473,.473):
        for y in (-.323,.323):
            for z in (.41,.80):
                b.box('handle.concealed.tenon',(x,y,z),(.032,.08,.035),'oiled_ash',0)
