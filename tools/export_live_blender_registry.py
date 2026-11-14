"""Run via Blender -b -t 1 --python tools/export_live_blender_registry.py -- --out file."""
from pathlib import Path
import sys,json,subprocess,argparse
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from interior_engine.catalog import registry
import bpy
params=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
cli=argparse.ArgumentParser()
cli.add_argument("--out",type=Path,required=True)
args=cli.parse_args(params)
forms=registry.list_items()
if not forms:raise ValueError("Blender registered no models")
data={
 "schema_version":1,"source":"live Blender registry.list_items() on project checkout",
 "source_git_commit":subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
 "blender_version":bpy.app.version_string,
 "source_regime":"authored_native_form_bounds_not_browser_geometry",
 "count":len(forms),"native_param_count":sum(len(x["params"]) for x in forms),
 "forms":[{"family":x["family"],"form":x["form"],"generator":x["generator"],
           "params":x["params"]} for x in forms],
}
args.out.parent.mkdir(parents=True,exist_ok=True)
args.out.write_text(json.dumps(data,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
print("INTERIOR_BLENDER_REGISTRY_EXPORT_OK",len(forms),flush=True)
