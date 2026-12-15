"""Underside splice hardware for the three sections of the curved lobby booth."""
from math import cos, sin

from .forms101 import Parts, nook_arc


def apply(n, b):
    if n != 147:
        return

    s = Parts(b)
    outer_radius, half_sweep, centre_y = nook_arc(s.w, s.d, b.params['seat_depth_cm'])
    inner_radius = outer_radius - b.params['seat_depth_cm']
    # The apron starts at 8 cm and the plinth (band inner+4 .. outer-5 cm) ends exactly there. Two tie
    # plates per seam are housed in the top of the plinth under the aprons: fully concealed (nothing pale
    # shows through the 2 mm section joints), dark finish in case of a glancing view.
    for seam_index, angle in enumerate((-half_sweep/3, half_sweep/3), 1):
        tangent_x, tangent_y = cos(angle), sin(angle)
        radial_x, radial_y = sin(angle), -cos(angle)
        for edge, radius in [('inside', inner_radius + 5.6), ('outside', outer_radius - 6.6)]:
            cx, cy = radius * radial_x, centre_y + radius * radial_y
            name = f'module.splice.{seam_index}.{edge}'
            def point(u, v, z):
                return (cx + tangent_x*u + radial_x*v, cy + tangent_y*u + radial_y*v, z)

            corners = [(-5.5, -1.35), (5.5, -1.35), (5.5, 1.35), (-5.5, 1.35)]
            verts = [point(u, v, z) for z in (6.9, 7.9) for u,v in corners]
            faces = [(0,3,2,1), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)]
            s.mesh(name+'.plate', verts, faces, 'graphite')
            for side in (-1,1):
                x,y,z = point(side*3.7, 0, 6.79)
                s.cyl(name+'.bolt_head', x,y,z,1.45,1.45,.62,'graphite',seg=6)
