"""Task20 Blender: first default form per 31 families, five independent 3x GLB checks."""
import bpy,hashlib,json,pathlib,sys,time
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from interior_engine.catalog import registry
from interior_engine.catalog.modeling import select_only

OUT=ROOT/"output"/"task20"/"catalog_regression"
OUT.mkdir(parents=True,exist_ok=True)
all_specs=registry.list_items()
first={}
for spec in all_specs:first.setdefault(spec["family"],spec)
probe=[("sofa","L_corner"),("chair","dining_wood"),("table","round"),("banquette","straight"),("flowers","bouquet_in_vase")]
def build(family,form,index):
    # Rebuild from a clean Blender datablock registry for every independent
    # invocation: deleting objects alone leaves auto-numbered materials/meshes.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root,record=registry.generate(family,form,{})
    dest=OUT/"glb"/(family+"_"+form+f"_{index}.glb")
    dest.parent.mkdir(parents=True,exist_ok=True)
    select_only(root)
    bpy.ops.export_scene.gltf(filepath=str(dest),export_format="GLB",use_selection=True,
            export_extras=True,export_apply=True,export_texcoords=False)
    digest=hashlib.sha256(dest.read_bytes()).hexdigest()
    return {"family":family,"form":form,"glb":str(dest),"sha256":digest,"bbox_cm":record["bbox_cm"]["size"]}
result={"family_regression":[],"deterministic_5":[],"family_count":len(first),"form_count":len(all_specs),"status":"running"}
def save():
    (OUT/"results.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
start=time.monotonic()
for i,(family,spec) in enumerate(sorted(first.items()),1):
    row=build(family,spec["form"],"baseline")
    result["family_regression"].append(row)
    print(f"FAMILY {i}/{len(first)} {family}/{spec['form']} {row['sha256'][:12]} elapsed={time.monotonic()-start:.1f}s",flush=True)
    save()
for i,(family,form) in enumerate(probe,1):
    hashes=[]
    for j in range(3):
        row=build(family,form,j+1)
        hashes.append(row["sha256"])
    entry={"family":family,"form":form,"hashes":hashes,"pass":len(set(hashes))==1}
    result["deterministic_5"].append(entry)
    print(f"CHECK {i}/5 {family}/{form} pass={entry['pass']} elapsed={time.monotonic()-start:.1f}s",flush=True)
    save()
result["status"]="passed" if len(first)==31 and len(result["family_regression"])==31 and all(x["pass"] for x in result["deterministic_5"]) else "failed"
result["elapsed_s"]=round(time.monotonic()-start,2)
save()
print("CATALOG_SUMMARY",json.dumps({"status":result["status"],"families":len(first),"forms":len(all_specs),"five_pass":sum(x["pass"] for x in result["deterministic_5"]),"elapsed_s":result["elapsed_s"]}),flush=True)
if result["status"]!="passed":raise SystemExit(1)
