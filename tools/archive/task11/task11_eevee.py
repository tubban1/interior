"""Task11 EEVEE-only independent PBR preview. Blender -b -t 1 --python tools/task11_eevee.py -- --family ... --form ..."""
import sys,pathlib,argparse
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import bpy
from interior_engine.catalog import registry
from interior_engine.render.studio import setup_item,lighting,render
a=argparse.ArgumentParser();a.add_argument("--family",required=True);a.add_argument("--form",required=True)
args=a.parse_args(sys.argv[sys.argv.index("--")+1:])
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
ob,rec=registry.generate(args.family,args.form,{})
sc=setup_item(rec["bbox_cm"],width=820,height=760)
lighting()
sc.render.image_settings.file_format="PNG"
sc.render.resolution_percentage=100
sc.render.film_transparent=False
if hasattr(sc,"eevee"): 
    try:sc.eevee.taa_render_samples=32
    except Exception:pass
out=ROOT/"output"/"task11"/"eevee"
out.mkdir(parents=True,exist_ok=True)
p=out/(args.family+"_"+args.form+".png")
bpy.context.view_layer.update()
render(p)
print("TASK11_EEVEE_RESULT",p,flush=True)
