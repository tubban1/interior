"""柜背封板嵌在上下板之间。"""
def apply(b):
    h=b.dims[2]/100
    for ob in b.objects:
        if ob.name=='open nightstand back':
            for v in ob.data.vertices:
                if v.co.z>.6*h:v.co.z-=.057*h
                else:v.co.z+=.057*h
