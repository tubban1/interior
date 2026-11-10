"""Task11 EEVEE batch, one Blender -b -t1 per representative item; never Cycles."""
import pathlib,subprocess,json,os,time
BASE=pathlib.Path(__file__).resolve().parents[1];OUT=BASE/"output"/"task11"
EXE=r"C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"
items=[("sofa","L_corner"),("bed","platform"),("lamp","pendant_globe"),("plant","floor_pot"),("tableware","glass"),("table","round"),("mirror","round_wall")]
results=[]
for fam,form in items:
    dest=OUT/"eevee"/(fam+"_"+form+".png")
    t=time.time()
    try:
        r=subprocess.run([EXE,"-b","-t","1","-noaudio","--python",str(BASE/"tools"/"task11_eevee.py"),"--","--family",fam,"--form",form],cwd=BASE,capture_output=True,text=True,errors="replace",timeout=240)
        result={"family":fam,"form":form,"ok":r.returncode==0 and dest.is_file(),"rc":r.returncode,"duration_seconds":round(time.time()-t,2),"path":str(dest),"bytes":dest.stat().st_size if dest.is_file() else 0,"stderr":r.stderr[-1800:],"stdout":r.stdout[-1500:]}
    except Exception as e:result={"family":fam,"form":form,"ok":False,"error":repr(e)}
    results.append(result)
    (OUT/"eevee_results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print("EEVEE",fam,form,"ok",result["ok"],"seconds",result.get("duration_seconds"),flush=True)
print("EEVEE_DONE",sum(x["ok"] for x in results),len(results),flush=True)
