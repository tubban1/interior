"""折叠划船机：侧出线座安装在实际阻尼轮壳左端面，后出线沿用已验证的安装点。"""
import bpy
from mathutils import Vector
from .forms301 import Shop, workstations


class RowingParts(Shop):
    def cable(self, z):
        if self.p.get('cable_management') != 'left_exit':
            super().cable(z)
            return
        housing = next(o for o in self.b.objects if o.name == 'resistance.housing')
        bpy.context.view_layer.update()
        evaluated = housing.evaluated_get(bpy.context.evaluated_depsgraph_get())
        bbox = [Vector(p) for p in evaluated.bound_box]
        low = Vector([min(v[i] for v in bbox) for i in range(3)])
        high = Vector([max(v[i] for v in bbox) for i in range(3)])
        span = high - low
        # Cast onto the flat side cap, away from the curved shoulder and axle.
        origin = low + Vector((-span.x, .34*span.y, .59*span.z))
        hit, local, normal, _ = evaluated.ray_cast(origin, Vector((1,0,0)))
        if not hit or normal.x > -.85:
            raise ValueError('阻尼轮壳左端面未找到可安装出线座的表面')
        point = (evaluated.matrix_world @ local)*100
        self.cyl('left.cable_gland',point.x-.17,point.y,point.z,.7,2.5,2.5,'black','X',16)


def build(n,b):
    if n != 339:
        raise ValueError(n)
    workstations(n,RowingParts(b))
