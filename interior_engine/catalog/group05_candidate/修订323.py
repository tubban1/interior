"""使柜体的顶板位于书写面板之下，消除上表面共面。"""
def apply(b):
    top=b.params['work_surface_height_cm']/100
    for obj in b.objects:
        if not obj.name.startswith('drop.counter.'):
            continue
        if '.deck' in obj.name:
            if min(v.co.z for v in obj.data.vertices)>top*.7:
                for v in obj.data.vertices:v.co.z-=.02
        else:
            for v in obj.data.vertices:
                if v.co.z>top*.7:v.co.z-=.02
