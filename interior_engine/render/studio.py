import bpy
from mathutils import Vector
from interior_engine.catalog.modeling import root,cube

def aim(o,p):
    o.rotation_euler=(Vector(p)-o.location).to_track_quat("-Z","Y").to_euler()

def setup_item(b,width=960,height=960,color_type="MATERIAL"):
    sc=bpy.context.scene
    # Ceiling-mounted items hang below their origin (min z < 0): put the studio floor under them.
    fz=min(0.0,b["min"][2])
    ground=root("STUDIO_NOT_EXPORTED");cube(ground,"floor",(650,650,2),(0,0,fz-2),"wall_paint",0)
    size=b["size"];mid=[(b["min"][i]+b["max"][i])*.005 for i in range(3)]
    extent=max(size[0],size[1],size[2]*1.2)/100
    bpy.ops.object.camera_add(location=(extent*1.55,-extent*1.8,extent*1.3+mid[2]))
    camera=bpy.context.object;camera.name="STUDIO_CAMERA";camera.data.type="ORTHO";camera.data.ortho_scale=max(.3,extent*1.9)  # small decor (books, vases) stays legible; >=0.63 m items unchanged
    aim(camera,mid);sc.camera=camera
    sc.render.resolution_x=width;sc.render.resolution_y=height;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format="PNG";sc.render.engine="BLENDER_WORKBENCH"
    sc.display.shading.light="STUDIO";sc.display.shading.color_type=color_type
    sc.display.shading.show_shadows=False;sc.display.shading.show_cavity=True
    sc.display.shading.cavity_type="BOTH";sc.display.shading.background_type="WORLD"
    sc.world.color=(.68,.66,.63);sc.view_settings.view_transform="Standard"
    return sc

def lighting():
    sc=bpy.context.scene
    sc.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    sc.view_settings.view_transform="AgX"
    world=sc.world;world.use_nodes=True
    world.node_tree.nodes.get("Background").inputs["Strength"].default_value=.7
    for name,pos,watts,size in [("Key",(-4,-5,8),1700,6),("Fill",(5,-1,5),1000,5),("Rim",(1,5,6),1000,4)]:
        bpy.ops.object.light_add(type="AREA",location=pos);o=bpy.context.object
        o.name=name;o.data.energy=watts;o.data.shape="DISK";o.data.size=size;aim(o,(0,0,.3))

def render(path):
    bpy.context.scene.render.filepath=str(path);bpy.ops.render.render(write_still=True)
