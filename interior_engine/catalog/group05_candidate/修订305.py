"""Fit four real anti-slip nosings between each riser and the rear tread panel."""
def apply(b):
    for ob in b.objects:
        verts=ob.data.vertices
        if ob.name.startswith('tread.deck'):
            front=min(v.co.y for v in verts)
            for v in verts:
                if v.co.y<front+.00001:v.co.y+=.022
        elif ob.name.startswith('tread.nosing'):
            bottom=min(v.co.z for v in verts)
            for v in verts:
                if v.co.z<bottom+.00001:v.co.z-=.020
        elif ob.name.startswith('riser.face'):
            top=max(v.co.z for v in verts)
            for v in verts:
                if v.co.z>top-.00001:v.co.z-=.025
        elif ob.name.startswith('stringer.step_support') or ob.name.startswith('stringer.sole'):
            front=min(v.co.y for v in verts)
            for v in verts:
                if v.co.y<front+.00001:v.co.y+=.013
