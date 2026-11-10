"""Interior task11 exhaustive default-form audit, using independent Blender subprocesses.
No reference/prototype changes; never git commit. JSON evidence for every run.
"""
from __future__ import annotations
import concurrent.futures, hashlib, json, os, pathlib, struct, subprocess, sys, time, traceback
from PIL import Image, ImageDraw, ImageFont
BASE=pathlib.Path(__file__).resolve().parents[1]
OUT=BASE/"output"/"task11"
OUT.mkdir(parents=True,exist_ok=True)
BLENDER=pathlib.Path(r"C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe")
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest() if f.is_file() else None
def write_json(name,val):
    p=OUT/name;p.write_text(json.dumps(val,ensure_ascii=False,indent=2,sort_keys=True,default=str)+"\n",encoding="utf-8")
def run(cmd,timeout=200):
    try:
        r=subprocess.run(cmd,cwd=BASE,capture_output=True,text=True,errors="replace",timeout=timeout,creationflags=subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0)
        return {"ok":r.returncode==0,"rc":r.returncode,"output":(r.stdout or "")[-1800:],"error":(r.stderr or "")[-2200:]}
    except Exception as ex:return {"ok":False,"rc":None,"error":repr(ex)}
def glb(f):
    raw=f.read_bytes()
    if len(raw)<20 or raw[:4]!=b"glTF":raise ValueError("GLB header invalid")
    magic,ver,total=struct.unpack("<4sII",raw[:12])
    if ver!=2 or len(raw)!=total:raise ValueError("GLB v2 size mismatch")
    length,kind=struct.unpack("<II",raw[12:20])
    if kind!=0x4e4f534a:raise ValueError("No GLB JSON chunk")
    j=json.loads(raw[20:20+length].decode("utf-8"))
    nodes=[x.get("name","<unnamed>") for x in j.get("nodes",[])]
    meshes=j.get("meshes",[])
    if not nodes or not meshes or not j.get("scenes"):raise ValueError("GLB lacks nodes/meshes/scenes")
    num_vertices=sum(j["accessors"][p["attributes"]["POSITION"]]["count"] for m in meshes for p in m.get("primitives",[]) if "POSITION" in p.get("attributes",{}))
    return {"nodes":nodes,"node_count":len(nodes),"mesh_count":len(meshes),"vertices":num_vertices,"byte_size":len(raw)}
def default_folder(spec,dest):
    p={k:v["default"] for k,v in spec["params"].items()}
    raw=json.dumps({"family":spec["family"],"form":spec["form"],"params":p},sort_keys=True,separators=(",",":"),ensure_ascii=False)
    tag=hashlib.sha256(raw.encode()).hexdigest()[:16]
    return dest/(spec["family"]+"_"+spec["form"]+"_"+tag)
def form_run(job):
    s,n=job; f,form=s["family"],s["form"]
    dest=BASE/"output"/"items" if n==1 else OUT/"determinism"/("run"+str(n))
    if n==1:
        cmd=[str(BLENDER),"-b","-t","1","-noaudio","--python",str(BASE/"tools"/"item_cli.py"),"--","--family",f,"--form",form,"--params","{}","--dest",str(dest)]
    else:
        cmd=[str(BLENDER),"-b","-t","1","-noaudio","--python",str(BASE/"tools"/"task11_one.py"),"--","--family",f,"--form",form,"--dest",str(dest)]
    result=run(cmd,240)
    folder=default_folder(s,dest);gl=folder/"item.glb";item=folder/"item.json"
    result.update({"family":f,"form":form,"run":n,"path":str(folder),"sha256_glb":digest(gl),"sha256_json":digest(item),"preview":(folder/"preview.png").exists() if n==1 else None})
    if result["ok"] and (not result["sha256_glb"] or not result["sha256_json"] or n==1 and not result["preview"]):
        result["ok"]=False;result["error"]="Missing expected file(s): glb/json/preview"
    if gl.is_file():
        try: result["glb"]=glb(gl)
        except Exception as ex:result["ok"]=False;result["glb_error"]=str(ex)
    if item.is_file():
        try:
            d=json.loads(item.read_text(encoding="utf-8"));result["metadata_mount"]=d["metadata"]["mount"];result["bbox_cm"]=d["bbox_cm"]
        except Exception as ex:result["ok"]=False;result["item_error"]=str(ex)
    return result
def caption_font(n):
    candidates=[r"C:\Windows\Fonts\segoeui.ttf",r"C:\Windows\Fonts\arial.ttf"]
    for p in candidates:
        try:return ImageFont.truetype(p,n)
        except OSError:pass
    return ImageFont.load_default()
def overview(specs):
    families=sorted({x["family"] for x in specs})
    cols=6;cell_w=330;cell_h=380;rows=(len(families)+cols-1)//cols
    img=Image.new("RGB",(cols*cell_w,rows*cell_h),(238,235,227));d=ImageDraw.Draw(img)
    ft=caption_font(23);small=caption_font(17)
    for i,f in enumerate(families):
        s=next(x for x in specs if x["family"]==f)
        x=(i%cols)*cell_w;y=(i//cols)*cell_h
        folder=default_folder(s,BASE/"output"/"items");src=folder/"preview.png"
        if src.exists():
            with Image.open(src) as v:
                v=v.convert("RGB");v.thumbnail((306,310));img.paste(v,(x+(cell_w-v.width)//2,y+8))
        else:d.text((x+40,y+120),"PREVIEW MISSING",font=ft,fill=(180,55,45))
        d.text((x+13,y+321),f,font=ft,fill=(40,44,41))
        d.text((x+13,y+348),s["form"],font=small,fill=(100,104,100))
    p=OUT/"catalog_overview.png";img.save(p)
    print("OVERVIEW",p,flush=True)
def contacts(families):
    names=sorted(families);ft=caption_font(24)
    for page in range(0,len(names),5):
        group=names[page:page+5];w=480;h=660
        img=Image.new("RGB",(w*5,h),(244,241,236));d=ImageDraw.Draw(img)
        for i,name in enumerate(group):
            p=BASE/"output"/"catalog"/(name+".png")
            if p.exists():
                with Image.open(p) as im:
                    im=im.convert("RGB");im.thumbnail((w-12,h-48));img.paste(im,(i*w+(w-im.width)//2,42+(h-48-im.height)//2))
            else:d.text((i*w+20,120),"MISSING",font=ft,fill=(170,35,35))
            d.text((i*w+12,9),name,font=ft,fill=(30,40,35))
        img.save(OUT/("contact_%02d.png"%(page//5+1)))
def main():
    started=time.time()
    print("TASK11 AUDIT START",time.strftime("%Y-%m-%d %H:%M:%S"),flush=True)
    s=run([str(BLENDER),"-b","-t","1","-noaudio","--python",str(BASE/"tools"/"task11_export_specs.py")],120)
    if not s["ok"]:raise RuntimeError("registry specs export failed "+str(s))
    specs=json.loads((OUT/"specs.json").read_text(encoding="utf-8"))
    families=sorted({x["family"] for x in specs})
    print("INVENTORY",len(families),"families",len(specs),"forms",flush=True)
    baseline={}
    for spec in specs:
        key=spec["family"]+"/"+spec["form"];folder=default_folder(spec,BASE/"output"/"items")
        a={"glb":digest(folder/"item.glb"),"json":digest(folder/"item.json")}
        if (folder/"item.glb").exists():
            try:
                m=glb(folder/"item.glb")
                a.update({"vertices":m["vertices"],"node_count":m["node_count"]})
            except Exception as ex:a["error"]=str(ex)
        baseline[key]=a
    write_json("baseline_before_export_fix.json",baseline)
    jobs=[(x,i) for x in specs for i in (1,2,3)]
    results=[];total=len(jobs)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures={pool.submit(form_run,j):j for j in jobs}
        for fut in concurrent.futures.as_completed(futures):
            a=fut.result();results.append(a)
            if len(results)%10==0 or not a["ok"]:
                print("GENERATED",len(results),"/",total,"last",a["family"],a["form"],a["run"],"ok",a["ok"],"elapsed",round(time.time()-started),flush=True)
                write_json("runs_partial.json",results)
    results.sort(key=lambda v:(v["family"],v["form"],v["run"]))
    write_json("runs.json",results)
    form_results=[]
    for spec in specs:
        f,fo=spec["family"],spec["form"]
        rr=[a for a in results if a["family"]==f and a["form"]==fo]
        ok=all(a["ok"] for a in rr) and len(rr)==3
        deterministic=ok and len({a["sha256_glb"] for a in rr})==1 and len({a["sha256_json"] for a in rr})==1
        v=rr[0] if rr else {}
        form_results.append({"family":f,"form":fo,"params_count":len(spec["params"]),"mount":spec["metadata"]["mount"],"generated":ok,"deterministic":deterministic,
            "glb_nodes":v.get("glb",{}).get("nodes",[]),"node_count":v.get("glb",{}).get("node_count",0),
            "glb_vertices":v.get("glb",{}).get("vertices",0),
            "glb_sha256":v.get("sha256_glb"),"item_json_sha256":v.get("sha256_json"),
            "before_vertices":baseline.get(f+"/"+fo,{}).get("vertices"),"failure":"; ".join(a.get("error","") or a.get("glb_error","") or "" for a in rr if not a["ok"])})
    write_json("form_results.json",form_results)
    print("FORMS",sum(x["generated"] for x in form_results),"/",len(specs),"deterministic",sum(x["deterministic"] for x in form_results),flush=True)
    sheet_results=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        jobs={pool.submit(run,[str(BLENDER),"-b","-t","1","-noaudio","--python",str(BASE/"tools"/"catalog_sheet.py"),"--","--family",family],420):family for family in families}
        for future in concurrent.futures.as_completed(jobs):
            family=jobs[future];r=future.result();p=BASE/"output"/"catalog"/(family+".png")
            sheet_results.append({"family":family,**r,"exists":p.exists(),"sha256":digest(p)})
            print("CATALOG",len(sheet_results),"/",len(families),family,"ok",r["ok"] and p.exists(),flush=True)
    write_json("catalog_results.json",sheet_results)
    overview(specs);contacts(families)
    (OUT/"audit_finished.txt").write_text(time.strftime("%Y-%m-%d %H:%M:%S")+"\n",encoding="utf-8")
    print("TASK11 AUDIT END",round(time.time()-started),"s",flush=True)
if __name__=="__main__":
    try:main()
    except Exception:traceback.print_exc();sys.exit(1)
