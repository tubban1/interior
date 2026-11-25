"""Single watertight rectangular flange merging into the skimmer throat."""
from .forms401 import Detail
from .geometry import make_material


def build(n, b):
    q=Detail(b)
    q.lathe('skimmer_chamber',0,.154,.456,.72,.60,.85,[(0,0),(.56,0),(.85,.12),(.99,.83),(1,1),(.91,1),(.83,.19),(.55,.10),(0,.10)],q.mat)
    q.socket('bottom_pipe_tail',0,.15,.082,7.0,7.2,'graphite_polymer')
    opening=min(.78,q.detail/q.w)
    half=opening/2
    # One closed circuit from the flared face to the back of the wall sleeve.
    section=[
        (.494,-.5,.466,.873),(.500,-.495,.461,.878),
        (.500,-.457,.461,.878),(half+.044,-.457,.497,.834),
        (half+.044,.048,.497,.834),(half,.048,.538,.796),
        (half,-.496,.538,.796),(half+.005,-.5,.533,.801),
    ]
    vertices=[]
    faces=[]
    for x,y,z0,z1 in section:
        vertices.extend([(-x,y,z0),(x,y,z0),(x,y,z1),(-x,y,z1)])
    for row in range(len(section)):
        other=(row+1)%len(section)
        for i in range(4):
            j=(i+1)%4
            faces.append((4*row+i,4*row+j,4*other+j,4*other+i))
    frame=q.mesh('integral_mouth_frame_and_wall_sleeve',vertices,faces,q.mat)
    frame.data.materials.append(make_material('ivory_polymer'))
    for poly in frame.data.polygons:
        if poly.center.y/(q.d/100) < -.456:
            poly.material_index=1
    q.prism('floating_weir',[(-.439,.535),(-.414,.536),(-.299,.733),(-.316,.744)],'X',-half+.002,half-.002,'warm_white_polymer')
    q.hoop('service_access_rim',0,.153,.901,.79,.651,.055,'ivory_polymer')
    q.cyl('liftout_lid',0,.15,.93,.755,.627,.052,q.mat)
    q.box('lift_recess',0,.15,.957,.158,.039,.009,'charcoal')
    for j in range(3):
        q.box('lid_grip_ridge',0,.018+j*.038,.96,.31,.009,.014,'polymer')
