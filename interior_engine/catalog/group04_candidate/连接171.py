"""B171. Fit a folded label sleeve to each drawer; the top stays open for insertion."""
from .forms151 import Parts


def apply(n, b):
    if n != 171:
        return
    g = Parts(b)
    drawers = sorted((o for o in b.objects if o.name.startswith('parts.drawer')), key=lambda o: o.name)
    cards = sorted((o for o in b.objects if o.name.startswith('identification.card')), key=lambda o: o.name)
    if len(drawers) != 30 or len(cards) != 30:
        raise ValueError('B171 requires thirty drawer fronts and thirty matching labels')
    for index, (drawer, card) in enumerate(zip(drawers, cards), 1):
        # These recipes create vertices in metre world coordinates with identity transforms.
        face_y = min(v.co.y for v in drawer.data.vertices) * 100
        coords = [tuple(c * 100 for c in v.co) for v in card.data.vertices]
        left, right = min(v[0] for v in coords), max(v[0] for v in coords)
        bottom, top = min(v[2] for v in coords), max(v[2] for v in coords)
        front = min(v[1] for v in coords) - .12
        back = face_y + .18
        depth = back - front
        if depth <= 0:
            raise ValueError('Label sleeve has no depth at '+card.name)
        name = f'label.sleeve.{index:02d}'
        # Bottom lip catches the card. Two side returns run past the paper edges
        # and overlap the front 1.5 mm, leaving the printed area unobstructed.
        y = (front + back) / 2
        # The sill runs under both side returns and the returns reach down over the sill, so the
        # corners close without a notch.
        g.box(name+'.sill', (left + right)/2, y, bottom, right-left+.5, depth, .34,
              'brushed_steel', .05)
        for suffix, x in (('left', left-.05), ('right', right+.05)):
            g.box(name+'.'+suffix, x, y, (bottom-.17+top)/2, .4, depth, top-bottom+.17,
                  'brushed_steel', .05)
