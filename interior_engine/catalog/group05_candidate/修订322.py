"""Cut the ATM face flange cross rails to the clear span between full-height stiles."""
def apply(b):
    half = .44*b.dims[0]/100
    for ob in b.objects:
        if ob.name.startswith('flange.cross'):
            for v in ob.data.vertices:
                v.co.x=half if v.co.x>0 else -half
