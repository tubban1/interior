"""将两块坐板端面切到横向木帽内缘，贯通榫藏在接缝内。"""
def apply(b):
    for obj in b.objects:
        if obj.name.startswith('bench.seat.plank'):
            for point in obj.data.vertices:
                point.co.x *= .932
    seat=b.params['seat_height_cm']/b.dims[2]
    depth=b.params['seat_depth_cm']/b.dims[1]
    for sign in (-1,1):
        for y in (-depth/4,depth/4):
            b.box('concealed.end.tenon',(sign*.466,y,seat-.035),(.024,.16,.024),'oiled_ash',0)
