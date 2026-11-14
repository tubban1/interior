"""Geometry helpers: inputs in cm; Blender vertices in metres. All constructors add children to one item root."""
import bpy, math
from mathutils import Vector
from interior_engine.materials.pbr import create

def root(name):
    ob=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(ob)
    ob.empty_display_type="PLAIN_AXES"
    return ob

def attach(ob, parent, part):
    ob.name=parent.name+"__"+part
    ob.parent=parent
    return ob

def cube(parent,part,size,center,material,bevel_mm=2.5,segments=3):
    bpy.ops.mesh.primitive_cube_add(size=1,location=tuple(v/100 for v in center))
    o=attach(bpy.context.object,parent,part)
    o.dimensions=tuple(v/100 for v in size);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel_mm:
        # A bevel >= half the thinnest side collapses the slab into zero-area/opposed faces
        # (QA180: thin fascia, display and plinth plates). Clamp below half the thinnest size.
        bevel_mm=min(bevel_mm,.4*min(size)*10)
        b=o.modifiers.new("real_edge_radius","BEVEL");b.width=bevel_mm/1000;b.segments=segments
        b.affect='EDGES'
        n=o.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
    o.data.materials.append(create(material))
    return o

def cylinder(parent,part,radius_cm,depth_cm,center,material,vertices=64,bevel_mm=2):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=radius_cm/100,depth=depth_cm/100,location=tuple(v/100 for v in center))
    o=attach(bpy.context.object,parent,part)
    if bevel_mm:
        b=o.modifiers.new("rounded_rim","BEVEL");b.width=bevel_mm/1000;b.segments=3
        n=o.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
    o.data.materials.append(create(material))
    for p in o.data.polygons:p.use_smooth=True
    return o

def tapered_leg(parent,part,top_cm,bottom_cm,height_cm,center,material,vertices=12):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices,radius1=bottom_cm/200,radius2=top_cm/200,depth=height_cm/100,location=tuple(v/100 for v in center))
    o=attach(bpy.context.object,parent,part)
    b=o.modifiers.new("leg_edge_round","BEVEL");b.width=.002;b.segments=2
    o.data.materials.append(create(material))
    for poly in o.data.polygons:poly.use_smooth=True
    return o

def soft(parent,part,size,center,material,round_cm=3.5):
    # Subdivision-safe soft cushion with a deep roundover and filled body.
    o=cube(parent,part,size,center,material,0)
    bev=o.modifiers.new("soft_corner_seams","BEVEL")
    bev.width=min(round_cm,min(size)/3)/100;bev.segments=5
    n=o.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
    return o

def line(parent,part,points,radius_mm,material):
    # 2026-11-12 task23 P2 (QA: ottoman piping / basket courses / pot rims had 20-600 open
    # boundary edges): a loop whose last point repeats the first is a real closed ring, so it is
    # emitted as a cyclic spline (welded, no seam ends); every other tube gets filled end caps.
    points=list(points)
    closed=len(points)>3 and max(abs(a-b) for a,b in zip(points[0],points[-1]))<1e-6
    if closed:points=points[:-1]
    cv=bpy.data.curves.new(part,"CURVE");cv.dimensions="3D";cv.bevel_depth=radius_mm/1000;cv.bevel_resolution=3
    cv.use_fill_caps=not closed
    spline=cv.splines.new("POLY");spline.points.add(len(points)-1);spline.use_cyclic_u=closed
    for item,p in zip(spline.points,points):item.co=tuple(v/100 for v in p)+(1,)
    ob=bpy.data.objects.new(part,cv);bpy.context.collection.objects.link(ob)
    attach(ob,parent,part);cv.materials.append(create(material))
    return ob

def bent_back(parent,part,points,thickness_cm,material):
    return line(parent,part,points,thickness_cm*5,material)

def bounds(parent):
    """Exact evaluated bounds (cm) of everything that is exported: meshes after modifiers
    (e.g. SUBSURF, whose control cage is larger than the final surface) and curves."""
    deps=bpy.context.evaluated_depsgraph_get()
    low=[math.inf]*3;high=[-math.inf]*3
    for ob in [parent]+list(parent.children_recursive):
        if ob.type not in ("MESH","CURVE","SURFACE","FONT","META"):continue
        ev=ob.evaluated_get(deps)
        try:me=ev.to_mesh()
        except RuntimeError:me=None
        if me is None:continue
        mat=ev.matrix_world
        for v in me.vertices:
            p=mat@v.co
            for i in range(3):
                if p[i]<low[i]:low[i]=p[i]
                if p[i]>high[i]:high[i]=p[i]
        ev.to_mesh_clear()
    if not math.isfinite(low[0]):raise ValueError("Item has no mesh")
    return {"min":[round(v*100,3) for v in low],"max":[round(v*100,3) for v in high],
            "size":[round((high[i]-low[i])*100,3) for i in range(3)]}

def select_only(parent):
    bpy.ops.object.select_all(action="DESELECT")
    for o in [parent]+list(parent.children_recursive):o.select_set(True)
    bpy.context.view_layer.objects.active=parent

def clear():
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    for m in list(bpy.data.meshes):
        if m.users==0:bpy.data.meshes.remove(m)
