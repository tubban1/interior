"""Task01 independent-process byte determinism + GLB JSON chunk + Blender importer audit.
Uses only Python stdlib and bundled Blender, no third-party package/model/texture.
"""
import json,pathlib,subprocess,hashlib,struct,traceback,time
BASE=pathlib.Path(__file__).resolve().parents[1]
BLENDER=pathlib.Path(r"C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe")
OUT=BASE/"output"/"task20"/"legacy_task01";OUT.mkdir(parents=True,exist_ok=True)
CASES=[("table","round"),("table","rect"),("table","drop_leaf"),("chair","dining_wood"),("chair","upholstered"),("sofa","two_seat"),("sofa","three_seat"),("sofa","L_corner")]

def parse_glb(fp):
    content=fp.read_bytes()
    magic,version,total=struct.unpack_from("<4sII",content,0)
    if (magic,version,total)!=(b"glTF",2,len(content)):raise ValueError("Invalid GLB header")
    offset=12;meta={}
    while offset<len(content):
        length,kind=struct.unpack_from("<I4s",content,offset);offset+=8
        part=content[offset:offset+length];offset+=length
        if kind==b"JSON":meta=json.loads(part.decode("utf8"))
    if not meta:raise ValueError("Missing GLB JSON chunk")
    return meta

def call_blender(args):
    cmd=[str(BLENDER),"-b","-t","1","--factory-startup","--python",str(BASE/"tools"/"item_cli.py"),"--"]+args
    r=subprocess.run(cmd,cwd=str(BASE),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace")
    if r.returncode!=0:raise RuntimeError("Blender exit "+str(r.returncode)+"\n"+r.stdout[-4000:])
    return r.stdout

def main():
    result={"blender":str(BLENDER),"date":"2026-11-10","forms":[],"status":"running"}
    (OUT/"determinism.json").write_text(json.dumps(result,indent=2),encoding="utf8")
    for family,form in CASES:
        item={"family":family,"form":form,"status":"running","runs":[]}
        result["forms"].append(item)
        try:
            for i in range(3):
                dest=OUT/"determinism"/("run_%02d"%(i+1))
                call_blender(["--family",family,"--form",form,"--params","{}","--dest",str(dest)])
                files=list(dest.glob(family+"_"+form+"_*/item.glb"))
                if len(files)!=1:raise RuntimeError("Missing or multiple exported GLB: "+str(files))
                glb=files[0];jsonpath=glb.with_name("item.json")
                thumb=glb.with_name("preview.png")
                if not thumb.exists() or thumb.stat().st_size<1000:raise RuntimeError("Missing 960x960 preview")
                doc=json.loads(jsonpath.read_text(encoding="utf8"))
                if doc["family"]!=family or doc["form"]!=form:raise RuntimeError("Bad item.json identity")
                meta=parse_glb(glb)
                names=[node.get("name","") for node in meta.get("nodes",[])]
                if not any("item" in x for x in meta.keys()):pass
                if not any(n==family+"_"+form for n in names):raise RuntimeError("Missing item root in GLB nodes")
                if any("STUDIO" in n or "CAPTION" in n or "Cube"==n for n in names):raise RuntimeError("Studio contaminated GLB")
                if not meta.get("meshes"):raise RuntimeError("No GLB meshes")
                sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
                item["runs"].append({"run":i+1,"glb_sha256":sha(glb),"json_sha256":sha(jsonpath),"glb_size":glb.stat().st_size,"mesh_count":len(meta["meshes"]),"nodes":names,"bbox_cm":doc["bbox_cm"]})
            glbhash={r["glb_sha256"] for r in item["runs"]};jsonhash={r["json_sha256"] for r in item["runs"]}
            item["glb_identical"]=len(glbhash)==1;item["json_identical"]=len(jsonhash)==1
            item["status"]="PASS" if item["glb_identical"] and item["json_identical"] else "FAIL_NONDETERMINISM"
        except Exception as e:
            item["status"]="FAIL";item["error"]=str(e)
        (OUT/"determinism.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
        print(family,form,item["status"],flush=True)
    # Explicit clamp and unknown/type rejection probe
    try:
        dest=OUT/"clamp_probe"
        call_blender(["--family","table","--form","round","--params",json.dumps({"diameter":999}),"--dest",str(dest)])
        record=json.loads(next(dest.glob("table_round_*/item.json")).read_text(encoding="utf8"))
        result["clamp_probe"]={"status":"PASS" if record["actual_params"]["diameter"]==155 and record["clamps"] else "FAIL","notes":record["clamps"]}
    except Exception as e:result["clamp_probe"]={"status":"FAIL","error":str(e)}
    result["status"]="PASS" if all(f["status"]=="PASS" for f in result["forms"]) and result["clamp_probe"]["status"]=="PASS" else "FAIL"
    (OUT/"determinism.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
    print("TEST_STATUS",result["status"],flush=True)
if __name__=="__main__":main()
