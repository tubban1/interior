"""Task11: verify each default GLB is importable by Blender, separately within fresh scene."""
import sys,json,hashlib,pathlib,traceback,time
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/"output"/"task11";sys.path.insert(0,str(ROOT))
import bpy
specs=json.loads((OUT/"specs.json").read_text(encoding="utf8"))
results=[]
for s in specs:
    fam,form=s["family"],s["form"]
    params={k:v["default"] for k,v in s["params"].items()}
    blob=json.dumps({"family":fam,"form":form,"params":params},ensure_ascii=False,sort_keys=True,separators=(",",":"))
    tag=hashlib.sha256(blob.encode()).hexdigest()[:16]
    p=ROOT/"output"/"items"/(fam+"_"+form+"_"+tag)/"item.glb"
    record={"family":fam,"form":form,"path":str(p),"ok":False}
    try:
        bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
        bpy.ops.import_scene.gltf(filepath=str(p),import_shading="NORMALS")
        objs=list(bpy.context.scene.objects)
        record.update(ok=bool(objs) and any(o.type=="MESH" for o in objs),objects=len(objs),meshes=sum(o.type=="MESH" for o in objs),names=sorted(o.name for o in objs))
    except Exception as ex:record["error"]=repr(ex)
    results.append(record)
    if len(results)%10==0 or not record["ok"]:print("IMPORT",len(results),len(specs),fam,form,record["ok"],flush=True)
(OUT/"glb_import_results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
print("IMPORT_FINAL",sum(r["ok"] for r in results),len(results),flush=True)
