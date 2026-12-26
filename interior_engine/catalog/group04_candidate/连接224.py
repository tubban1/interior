"""Local-preview attachment details for the curing lamp and the air rower."""
from mathutils import Matrix, Vector


def apply(n, b):
    if n == 224:
        # Put both versions of the cable retainer on the rear edge of the base,
        # below the hand opening. Preserve the relationship between its jaws.
        clips = [part for part in b.objects if part.name.startswith('wiring.')]
        if not clips:
            raise ValueError('The cable attachment is missing from the curing lamp.')
        body = next(part for part in clips if part.name.startswith(('wiring.open_retainer', 'wiring.covered_channel')))
        corners = [v.co for v in body.data.vertices]
        centre = Vector([(min(v[i] for v in corners)+max(v[i] for v in corners))/2 for i in range(3)])
        target = Vector(b.pos((0, .477, .081)))
        shift = Matrix.Translation(target-centre)
        for part in clips:
            part.data.transform(shift)
        b.box('wiring.tray_mounting_boss', (0, .455, .081), (.128, .056, .057), 'graphite', .065)
    elif n == 240:
        # Two transverse load bars pass through the central slide-rail carrier.
        # Two rails bear each foot plate and leave the seat slide unobstructed.
        for label, y in [('heel', -.165), ('toe', -.094)]:
            b.box('footframe.'+label+'_crossmember', (0,y,.275), (.724,.028,.030), 'brushed_steel', .045)
