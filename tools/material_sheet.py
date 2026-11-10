"""Eight procedural PBR swatches, with the five visual-standard gate materials."""
import bpy,sys,pathlib
BASE=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE))
from interior_engine.catalog.modeling import root,cylinder,cube
from interior_engine.materials.pbr import create
from interior_engine.render.studio import lighting,aim,render
def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    out=BASE/"output"/"task01";out.mkdir(parents=True,exist_ok=True)
    names=["oak","linen","ceramic","glass","brass","walnut","sofa_fabric","wall_paint"]
    for i,name in enumerate(names):
        x=(i%4-1.5)*1.9;y=(.5-i//4)*3.0
        rootobj=root("SWATCH_"+name)
        cylinder(rootobj,"pedestal",65,8,(x*100,y*100,4),"wall_paint",64,3)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.55,location=(x,y,.70))
        ob=bpy.context.object;ob.name="BALL_"+name;ob.data.materials.append(create(name))
        for face in ob.data.polygons:face.use_smooth=True
        cube(rootobj,"flat_sample",(112,43,3),(x*100,y*100-82,4),name,2)
        if name=='glass':cube(rootobj,'glass_contrast_backer',(122,48,2),(x*100,y*100-82,1),'walnut',1)
        t=bpy.data.curves.new("caption","FONT");t.body=name.upper().replace("_"," ");t.align_x="CENTER";t.size=.23
        o=bpy.data.objects.new("CAPTION_"+name,t);bpy.context.collection.objects.link(o);o.location=(x,y-1.29,.11)
    cube(root("STAGE"),"base",(900,900,3),(0,0,-2),"wall_paint",0)
    bpy.ops.object.camera_add(location=(0,-6,11));cam=bpy.context.object;cam.data.type="ORTHO";cam.data.ortho_scale=9.9
    aim(cam,(0,-.4,.25));bpy.context.scene.camera=cam
    lighting()
    sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=True
    sc.render.resolution_x=960;sc.render.resolution_y=650;sc.render.resolution_percentage=100
    render(out/"materials_cycles.png")
    print("MATERIALS",out/"materials.png")
if __name__=="__main__":main()
