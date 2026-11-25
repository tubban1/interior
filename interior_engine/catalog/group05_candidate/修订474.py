"""用候选主撑条宽制作扇形木板，不把扁木条表达成细圆杆。"""
import math
from .forms451 import prism,slab

def build(n,b):
    w,d,h=b.dims
    mat=b.layout['material']['proposed_default']
    strip_w=b.layout['detail']['default']
    for j in range(7):
        t=(j-3)/3
        start=(t*.105*w,0)
        end=(t*(w-strip_w)*.5,h*(1-.085*abs(t)))
        dx=end[0]-start[0];dz=end[1]-start[1];ln=math.hypot(dx,dz)
        px=dz/ln*strip_w*.5;pz=-dx/ln*strip_w*.5
        poly=[((start[0]-px)/w,(start[1]-pz)/h),((start[0]+px)/w,(start[1]+pz)/h),((end[0]+px)/w,(end[1]+pz)/h),((end[0]-px)/w,(end[1]-pz)/h)]
        prism(b,'fan timber lath',poly,'y',-.045,.385,mat)
    for z in (.28,.49,.71,.88):
        width=.21+(.997-.21)*z/.915
        slab(b,'front timber tie',0,-.265,z,width,.445,strip_w/h,mat)
        for x in (-1,0,1):
            centre_x=x*(width/2-.024)
            b.cyl('recessed fixing head',(centre_x,-.484,z),(.011,.016,.007),'brass','Y',12)
    for x in (-.092,.092):
        slab(b,'rear fixing pad',x,.44,.105,.060,.12,.16,'wood')
