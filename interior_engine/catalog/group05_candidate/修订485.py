"""门楣/窗楣和墙板分别占据相邻行，消除相交木面的共面覆盖。"""
from .forms451 import slab,legs,prism,strip

def build(n,b):
    panel=b.params['primary_material_ref']
    opening=b.layout['detail']['default']/b.dims[0]
    slab(b,'raised plank deck',0,0,.045,.96,.96,.09,'wood')
    # The posts are inside the cladding. Front/back planks run across the ends of the side planks.
    legs(b,'inner frame post',.766,.739,.085,.746,.055,.062,'wood')
    for x in (-.429,.429):
        for z,hh in ((.2625,.355),(.685,.12)):
            slab(b,'horizontal cladding under and over side window',x,0,z,.052,.80,hh,panel)
        for y in (-.301,.301):
            slab(b,'side window jamb',x,y,.5325,.052,.198,.185,panel)
        slab(b,'window ledge',x+(.008 if x>0 else -.008),0,.437,.084,.427,.028,'wood')
    pier=(.91-opening)/2
    for x in (-(opening+pier)/2,(opening+pier)/2):
        slab(b,'front entry jamb',x,-.424,.363,pier,.048,.556,panel)
    slab(b,'full front lintel',0,-.424,.693,.91,.048,.104,panel)
    slab(b,'rear boarded wall',0,.424,.415,.91,.048,.66,panel)
    for y in (-.424,.424):
        prism(b,'triangular gable',[(-.456,.745),(0,.972),(.456,.745)],'y',y-.024,y+.024,panel)
    for side in (-1,1):
        strip(b,'sloping roof panel',[((0,-.50,.996),(0,.50,.996)),((side*.50,-.50,.75),(side*.50,.50,.75))],.026,'cedar')
    for y in (-.426,.426):
        for side in (-1,1):
            q0=(0,y,.964);q1=(side*.451,y,.744)
            b.rod('gable fascia',q0,q1,.015,'cedar')
